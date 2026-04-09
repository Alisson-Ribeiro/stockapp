"""
Tarefa Celery: busca cotações de todas as ações nas watchlists ativas.
Suporta B3, stocks americanos e criptomoedas.
"""
import json
import logging

from celery import shared_task
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

logger = logging.getLogger(__name__)


@shared_task(name='tasks.fetch_all_quotes')
def fetch_all_quotes():
    """
    Busca cotação de cada ativo presente em pelo menos uma watchlist
    e faz broadcast via WebSocket para os clientes conectados.
    Criptomoedas: 24/7. Stocks B3/USA: retornam último preço fora do horário.
    """

    # Import tardio para evitar problemas de inicialização do Django
    from apps.stocks.models import Stock, Quote
    from apps.watchlist.models import Watchlist
    from services.stock_service import get_quote

    # Ações que estão em pelo menos uma watchlist
    watched_stocks = Stock.objects.filter(watchlists__isnull=False).distinct()

    if not watched_stocks.exists():
        return {'status': 'no_stocks'}

    channel_layer = get_channel_layer()
    updated = 0

    for stock in watched_stocks:
        data = get_quote(stock.symbol)
        if not data:
            continue

        # Salva no banco
        Quote.objects.create(
            stock=stock,
            price=data['price'],
            change_pct=data['change_pct'],
            change_abs=data['change_abs'],
            volume=data['volume'],
            high=data['high'],
            low=data['low'],
            timestamp=data['timestamp'],
        )

        # Broadcast para todos no grupo "quotes"
        message = {
            'type': 'quote_update',
            'symbol': stock.symbol,
            'display_symbol': data['display_symbol'],
            'price': str(data['price']),
            'change_pct': str(data['change_pct']),
            'change_abs': str(data['change_abs']),
            'volume': data['volume'],
            'high': str(data['high']),
            'low': str(data['low']),
        }

        async_to_sync(channel_layer.group_send)('quotes', message)
        updated += 1

    logger.info(f'Cotações atualizadas: {updated} ações.')
    return {'status': 'ok', 'updated': updated}
