import os
from dotenv import load_dotenv
load_dotenv()
APP_ENV=os.getenv('APP_ENV','development')
APP_CURRENCY=os.getenv('APP_CURRENCY','BRL').upper()
DATABASE_URL=os.getenv('DATABASE_URL','sqlite:///./data/flight_hunter.db')
IGNAV_API_KEY=os.getenv('IGNAV_API_KEY','')
APP_MARKET=os.getenv('APP_MARKET','BR').upper()
CORS_ORIGINS=[x.strip() for x in os.getenv('CORS_ORIGINS','http://localhost:8000,http://127.0.0.1:8000').split(',') if x.strip()]
API_KEY=os.getenv('API_KEY','')
MAX_DESTINATIONS_PER_SEARCH=max(1,min(40,int(os.getenv('MAX_DESTINATIONS_PER_SEARCH','10'))))
MAX_DATE_CANDIDATES=max(1,min(12,int(os.getenv('MAX_DATE_CANDIDATES','3'))))
