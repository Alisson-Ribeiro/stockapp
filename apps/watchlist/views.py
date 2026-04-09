import json
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.views.decorators.http import require_POST
from django.template.loader import render_to_string

from apps.stocks.models import Stock
from .models import Watchlist


@login_required
@require_POST
def toggle_stock(request, symbol):
    """
    HTMX: adiciona ou remove ação da watchlist.
    Retorna HTML parcial com o botão atualizado + HX-Trigger para toast.
    """
    s = symbol.upper()
    stock = (
        Stock.objects.filter(symbol=s).first() or
        Stock.objects.filter(symbol=s + '.SA').first() or
        Stock.objects.filter(symbol=s + '-USD').first()
    )
    if not stock:
        return HttpResponse(status=404)

    watchlist, _ = Watchlist.objects.get_or_create(user=request.user)

    if watchlist.stocks.filter(pk=stock.pk).exists():
        watchlist.stocks.remove(stock)
        in_watchlist = False
        toast_msg = f'{stock.display_symbol} removido da watchlist.'
        toast_type = 'info'
    else:
        watchlist.stocks.add(stock)
        in_watchlist = True
        toast_msg = f'{stock.display_symbol} adicionado à watchlist!'
        toast_type = 'success'

    source = request.POST.get('source', 'dashboard')
    template = (
        'watchlist/partials/toggle_button_detail.html'
        if source == 'detail'
        else 'watchlist/partials/toggle_button.html'
    )

    html = render_to_string(template, {
        'stock': stock,
        'in_watchlist': in_watchlist,
    }, request=request)

    response = HttpResponse(html)
    response['HX-Trigger'] = json.dumps({
        'showToast': {'message': toast_msg, 'type': toast_type}
    })
    return response
