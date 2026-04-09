"""
Busca cotações imediatamente para todas as ações nas watchlists (ignora horário de mercado).
Uso: python manage.py fetch_quotes_now
"""
from django.core.management.base import BaseCommand
from apps.stocks.models import Stock, Quote
from services.stock_service import get_quote


class Command(BaseCommand):
    help = 'Busca cotações agora para todas as ações monitoradas (ignora horário de mercado)'

    def handle(self, *args, **options):
        stocks = Stock.objects.filter(watchlists__isnull=False).distinct()

        if not stocks.exists():
            self.stdout.write(self.style.WARNING('Nenhuma ação em watchlists.'))
            return

        ok, fail = 0, 0
        for stock in stocks:
            data = get_quote(stock.symbol)
            if data:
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
                self.stdout.write(f'  OK {stock.display_symbol}: R$ {data["price"]} ({data["change_pct"]:+}%)')
                ok += 1
            else:
                self.stdout.write(self.style.WARNING(f'  FALHA {stock.display_symbol}: sem dados'))
                fail += 1

        self.stdout.write(self.style.SUCCESS(f'\n{ok} cotações salvas. {fail} falhas.'))
