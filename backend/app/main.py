from contextlib import asynccontextmanager
from datetime import date, timedelta
from typing import Optional
from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import select, func
from .database import Base, engine, SessionLocal
from .models import Alert, Price
from .airports import REGIONS
from .flights import search_offers
from . import config

@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(bind=engine)
    yield
app=FastAPI(title='Flight Hunter API',version='1.0.0',lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=config.CORS_ORIGINS,allow_credentials=False,allow_methods=['GET','POST','DELETE'],allow_headers=['Content-Type','X-API-Key'])

def auth(x_api_key:Optional[str]=Header(default=None)):
    if config.API_KEY and x_api_key != config.API_KEY:
        raise HTTPException(401,'Chave de API inválida.')

class SearchRequest(BaseModel):
    origin:str=Field(default='GRU',min_length=3,max_length=3)
    destination:str=Field(default='ANY',max_length=100)
    region:str=Field(default='WORLD')
    departure_start:date
    departure_end:date
    min_days:int=Field(default=7,ge=1,le=60)
    max_days:int=Field(default=15,ge=1,le=60)
    max_price:float=Field(default=3000,gt=0)
    adults:int=Field(default=1,ge=1,le=9)
    @field_validator('origin')
    @classmethod
    def origin_code(cls,v):
        v=v.strip().upper()
        if not v.isalpha(): raise ValueError('Use o código IATA de 3 letras, por exemplo GRU.')
        return v
    @field_validator('region')
    @classmethod
    def region_name(cls,v):
        v=v.strip().upper()
        if v not in REGIONS: raise ValueError('Região inválida.')
        return v

@app.get('/health')
def health():
    return {'status':'ok','app':'Flight Hunter','version':'1.0.0','provider':'Ignav','credentials_configured':bool(config.IGNAV_API_KEY)}

@app.get('/api/regions')
def regions(): return {'regions':REGIONS}

def date_pairs(start,end,min_days,max_days,limit):
    if end < start: raise HTTPException(400,'A data final deve ser posterior à inicial.')
    span=(end-start).days
    if span>180: raise HTTPException(400,'Pesquise um intervalo de até 180 dias por vez.')
    if min_days>max_days: raise HTTPException(400,'Duração mínima maior que a máxima.')
    if span==0: departures=[start]
    else:
        count=min(limit,span+1)
        departures=sorted({start+timedelta(days=round(i*span/max(1,count-1))) for i in range(count)})
    duration=(min_days+max_days)//2
    return [(d,d+timedelta(days=duration)) for d in departures]

@app.post('/api/search',dependencies=[Depends(auth)])
async def search(req:SearchRequest):
    if req.departure_start < date.today(): raise HTTPException(400,'A data inicial não pode estar no passado.')
    dest=req.destination.strip().upper()
    if dest not in ('','ANY','ANYWHERE','QUALQUER'):
        destinations=[dest]
        if len(dest)!=3 or not dest.isalpha(): raise HTTPException(400,'Para destino específico, use código IATA de 3 letras, por exemplo LIS.')
    else: destinations=REGIONS[req.region][:config.MAX_DESTINATIONS_PER_SEARCH]
    pairs=date_pairs(req.departure_start,req.departure_end,req.min_days,req.max_days,config.MAX_DATE_CANDIDATES)
    results=[]; errors=[]
    for dep,ret in pairs:
        for dest_code in destinations:
            try:
                offers=await search_offers(req.origin,dest_code,dep,ret,req.adults)
                results.extend(offers)
            except httpx_error_types() as e:
                errors.append({'destination':dest_code,'departure':dep.isoformat(),'error':str(e)[:240]})
            except Exception as e:
                errors.append({'destination':dest_code,'departure':dep.isoformat(),'error':str(e)[:240]})
    results.sort(key=lambda x:x['price'])
    db=SessionLocal()
    try:
        for item in results:
            db.add(Price(alert_id=None,origin=item['origin'],destination=item['destination'],departure_date=date.fromisoformat(item['departure']),return_date=date.fromisoformat(item['return']),price=item['price'],currency=item['currency'],provider=item['provider']))
        db.commit()
    finally: db.close()
    return {'mode':'live','provider':'Ignav','currency':config.APP_CURRENCY,'searches_attempted':len(pairs)*len(destinations),'results_count':len(results),'results':[x for x in results if x['price']<=req.max_price], 'all_results_count':len(results),'errors':errors[:20], 'note':'Resultados dependem da cobertura da Ignav. Preço e disponibilidade devem ser reconfirmados antes da compra.'}

def httpx_error_types():
    import httpx
    return (httpx.HTTPError,)

class AlertRequest(SearchRequest): pass
@app.post('/api/alerts',dependencies=[Depends(auth)])
def create_alert(req:AlertRequest):
    if req.departure_start < date.today() or req.departure_end<req.departure_start: raise HTTPException(400,'Intervalo de datas inválido.')
    db=SessionLocal()
    try:
        a=Alert(origin=req.origin,destination_name=req.destination,destination_codes='' if req.destination.upper() in ('ANY','ANYWHERE','') else req.destination.upper(),region=req.region,departure_start=req.departure_start,departure_end=req.departure_end,min_days=req.min_days,max_days=req.max_days,max_price=req.max_price)
        db.add(a);db.commit();db.refresh(a);return {'id':a.id,'active':a.active}
    finally: db.close()

@app.get('/api/alerts',dependencies=[Depends(auth)])
def list_alerts():
    db=SessionLocal()
    try:return [{'id':a.id,'origin':a.origin,'destination':a.destination_name,'region':a.region,'departure_start':a.departure_start.isoformat(),'departure_end':a.departure_end.isoformat(),'max_price':a.max_price,'active':a.active} for a in db.scalars(select(Alert).order_by(Alert.id.desc())).all()]
    finally:db.close()

@app.delete('/api/alerts/{alert_id}',dependencies=[Depends(auth)])
def delete_alert(alert_id:int):
    db=SessionLocal()
    try:
        a=db.get(Alert,alert_id)
        if not a: raise HTTPException(404,'Alerta não encontrado.')
        a.active=False;db.commit();return {'id':alert_id,'active':False}
    finally:db.close()

@app.get('/api/history',dependencies=[Depends(auth)])
def history(limit:int=50):
    db=SessionLocal()
    try:
        rows=db.scalars(select(Price).order_by(Price.recorded_at.desc()).limit(max(1,min(limit,200)))).all()
        return [{'origin':x.origin,'destination':x.destination,'departure':x.departure_date.isoformat(),'return':x.return_date.isoformat(),'price':x.price,'currency':x.currency,'provider':x.provider,'recorded_at':x.recorded_at.isoformat()+'Z'} for x in rows]
    finally:db.close()

@app.get('/api/stats',dependencies=[Depends(auth)])
def stats():
    db=SessionLocal()
    try:return {'alerts':db.scalar(select(func.count(Alert.id))) or 0,'price_records':db.scalar(select(func.count(Price.id))) or 0}
    finally:db.close()
