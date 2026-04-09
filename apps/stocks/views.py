import json
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_GET
from django.http import HttpResponse, Http404

from .models import Stock, Quote
from services.stock_service import get_ohlcv, get_quote
from apps.watchlist.models import Watchlist


def _fetch_and_save_quote(stock):
    """Busca cotação via yfinance e salva no banco. Retorna o Quote criado ou None."""
    data = get_quote(stock.symbol)
    if not data:
        return None
    return Quote.objects.create(
        stock=stock,
        price=data['price'],
        change_pct=data['change_pct'],
        change_abs=data['change_abs'],
        volume=data['volume'],
        high=data['high'],
        low=data['low'],
        timestamp=data['timestamp'],
    )


def _get_stock_by_display(symbol: str):
    """
    Busca Stock pelo display_symbol.
    Tenta: exact → .SA suffix (B3) → -USD suffix (crypto).
    Retorna None se não encontrar.
    """
    s = symbol.upper()
    return (
        Stock.objects.filter(symbol=s).first() or
        Stock.objects.filter(symbol=s + '.SA').first() or
        Stock.objects.filter(symbol=s + '-USD').first()
    )


FOREX_PAIRS = [
    ('USDBRL=X', 'USD/BRL'),
    ('EURBRL=X', 'EUR/BRL'),
    ('GBPBRL=X', 'GBP/BRL'),
    ('EURUSD=X', 'EUR/USD'),
    ('GBPUSD=X', 'GBP/USD'),
    ('JPYBRL=X', 'JPY/BRL'),
]

MARKET_LABELS = {
    'BR':     'Ações BR',
    'USA':    'Stocks USA',
    'CRYPTO': 'Criptos',
}


@login_required
def dashboard(request):
    """Página principal: watchlist do usuário filtrada por mercado."""
    active_market = request.GET.get('market', 'BR')
    if active_market not in MARKET_LABELS:
        active_market = 'BR'

    watchlist, _ = Watchlist.objects.get_or_create(user=request.user)
    stocks = list(watchlist.stocks.filter(market=active_market))

    quotes = {}
    for stock in stocks:
        try:
            quotes[stock.symbol] = stock.quotes.latest()
        except Quote.DoesNotExist:
            quotes[stock.symbol] = _fetch_and_save_quote(stock)

    return render(request, 'stocks/dashboard.html', {
        'stocks':        stocks,
        'quotes':        quotes,
        'active_market': active_market,
        'market_labels': MARKET_LABELS,
    })


@login_required
def stock_detail(request, symbol):
    """Página de detalhe: gráfico candlestick + métricas."""
    stock = _get_stock_by_display(symbol)
    if not stock:
        raise Http404

    period    = request.GET.get('period', '1M')
    ohlcv_data = get_ohlcv(stock.symbol, period)

    watchlist, _ = Watchlist.objects.get_or_create(user=request.user)
    in_watchlist = watchlist.stocks.filter(pk=stock.pk).exists()

    try:
        latest_quote = stock.quotes.latest()
    except Quote.DoesNotExist:
        latest_quote = _fetch_and_save_quote(stock)

    return render(request, 'stocks/detail.html', {
        'stock':       stock,
        'ohlcv_json':  json.dumps(ohlcv_data),
        'period':      period,
        'periods':     ['1D', '1S', '1M', '6M', '1A'],
        'in_watchlist': in_watchlist,
        'latest_quote': latest_quote,
    })


@login_required
@require_GET
def forex_widget_view(request):
    """HTMX: retorna o widget de câmbio com cotações atuais dos pares Forex.
    BTC/BRL é calculado como BTC-USD × USD/BRL pois o Yahoo não oferece o par direto.
    """
    from decimal import Decimal

    rates = []

    # Busca USD/BRL primeiro (necessário para calcular BTC/BRL)
    usdbrl_data = get_quote('USDBRL=X')
    usdbrl_rate = usdbrl_data['price'] if usdbrl_data else None

    for symbol, label in FOREX_PAIRS:
        data = get_quote(symbol)
        if data:
            rates.append({
                'label':      label,
                'price':      data['price'],
                'change_pct': data['change_pct'],
            })
        else:
            rates.append({'label': label, 'price': None, 'change_pct': None})

    # BTC/BRL calculado: BTC-USD × USD/BRL
    btc_data = get_quote('BTC-USD')
    if btc_data and usdbrl_rate:
        btc_brl = btc_data['price'] * usdbrl_rate
        rates.append({
            'label':      'BTC/BRL',
            'price':      btc_brl.quantize(Decimal('1')),
            'change_pct': btc_data['change_pct'],  # variação em USD ≈ variação em BRL
        })
    else:
        rates.append({'label': 'BTC/BRL', 'price': None, 'change_pct': None})

    return render(request, 'stocks/partials/forex_widget.html', {'rates': rates})


@login_required
@require_GET
def search_view(request):
    """HTMX: autocomplete de busca de ações — pesquisa o banco de dados."""
    query  = request.GET.get('q', '').strip()
    market = request.GET.get('market', '')   # opcional: filtra por mercado

    if not query:
        return HttpResponse('')

    from django.db.models import Q
    qs = Stock.objects.filter(
        Q(symbol__icontains=query) | Q(name__icontains=query)
    )
    if market and market in MARKET_LABELS:
        qs = qs.filter(market=market)

    results = list(qs[:10])
    return render(request, 'stocks/partials/search_results.html', {
        'results': results,
        'query':   query,
    })
