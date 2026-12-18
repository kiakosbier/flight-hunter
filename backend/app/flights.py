import httpx
from . import config

BASE_URL = 'https://ignav.com/api'

async def search_offers(origin, destination, departure, return_date, adults=1):
    if not config.IGNAV_API_KEY:
        raise RuntimeError('Chave da API Ignav não configurada no servidor. Configure IGNAV_API_KEY.')

    payload = {
        'origin': origin,
        'destination': destination,
        'departure_date': departure.isoformat(),
        'return_date': return_date.isoformat(),
        'adults': adults,
        'market': config.APP_MARKET,
    }
    headers = {'X-Api-Key': config.IGNAV_API_KEY, 'Content-Type': 'application/json'}

    async with httpx.AsyncClient(timeout=45) as client:
        response = await client.post(f'{BASE_URL}/fares/round-trip', headers=headers, json=payload)
        if response.status_code >= 400:
            detail = response.text[:500]
            raise RuntimeError(f'Ignav respondeu HTTP {response.status_code}: {detail}')
        payload = response.json()

    results = []
    for item in payload.get('itineraries', []):
        price = item.get('price') or {}
        amount = price.get('amount')
        if amount is None:
            continue
        outbound = item.get('outbound') or {}
        inbound = item.get('inbound') or {}
        segments = (outbound.get('segments') or []) + (inbound.get('segments') or [])
        stops = sum(max(0, len((leg or {}).get('segments') or []) - 1) for leg in (outbound, inbound))
        carriers = [x for x in [outbound.get('carrier'), inbound.get('carrier')] if x]
        results.append({
            'origin': origin,
            'destination': destination,
            'departure': departure.isoformat(),
            'return': return_date.isoformat(),
            'price': float(amount),
            'currency': price.get('currency') or config.APP_CURRENCY,
            'provider': 'Ignav',
            'airline': ' / '.join(dict.fromkeys(carriers)) or 'Companhia não informada',
            'stops': stops,
            'booking_url': None,
            'ignav_id': item.get('ignav_id'),
            'observed_at': payload.get('observed_at'),
            'price_status': price.get('status'),
            'source_note': 'Preço de pesquisa; confirme valor, bagagem e disponibilidade no link de compra. Dados podem ser reutilizados por até 30 minutos.',
        })
    return results
