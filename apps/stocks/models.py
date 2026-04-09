from django.db import models


class Stock(models.Model):
    MARKET_BR     = 'BR'
    MARKET_USA    = 'USA'
    MARKET_CRYPTO = 'CRYPTO'
    MARKET_CHOICES = [
        ('BR',     'Ações BR'),
        ('USA',    'Stocks USA'),
        ('CRYPTO', 'Criptos'),
    ]

    symbol = models.CharField(max_length=15, unique=True)  # ex: PETR4.SA / AAPL / BTC-USD
    name   = models.CharField(max_length=100)
    sector = models.CharField(max_length=100, blank=True)
    market = models.CharField(max_length=10, choices=MARKET_CHOICES, default='BR')

    class Meta:
        ordering = ['symbol']

    def __str__(self):
        return f'{self.symbol} - {self.name}'

    @property
    def display_symbol(self):
        """Remove sufixo de mercado para exibição: PETR4.SA→PETR4, BTC-USD→BTC."""
        if self.market == self.MARKET_BR:
            return self.symbol.replace('.SA', '')
        if self.market == self.MARKET_CRYPTO:
            return self.symbol.replace('-USD', '')
        return self.symbol  # USA: AAPL stays AAPL

    @property
    def currency(self):
        return 'R$' if self.market == self.MARKET_BR else '$'


class Quote(models.Model):
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='quotes')
    price = models.DecimalField(max_digits=12, decimal_places=2)
    change_pct = models.DecimalField(max_digits=8, decimal_places=2)  # variação %
    change_abs = models.DecimalField(max_digits=12, decimal_places=2)  # variação R$
    volume = models.BigIntegerField(default=0)
    high = models.DecimalField(max_digits=12, decimal_places=2, null=True)
    low = models.DecimalField(max_digits=12, decimal_places=2, null=True)
    timestamp = models.DateTimeField(db_index=True)

    class Meta:
        get_latest_by = 'timestamp'
        ordering = ['-timestamp']

    def __str__(self):
        return f'{self.stock.display_symbol} {self.stock.currency}{self.price} ({self.change_pct:+.2f}%)'


class OHLCVBar(models.Model):
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='bars')
    timestamp = models.DateTimeField()
    open = models.DecimalField(max_digits=12, decimal_places=2)
    high = models.DecimalField(max_digits=12, decimal_places=2)
    low = models.DecimalField(max_digits=12, decimal_places=2)
    close = models.DecimalField(max_digits=12, decimal_places=2)
    volume = models.BigIntegerField(default=0)

    class Meta:
        unique_together = ('stock', 'timestamp')
        ordering = ['timestamp']
        indexes = [
            models.Index(fields=['stock', 'timestamp']),
        ]

    def __str__(self):
        return f'{self.stock.display_symbol} {self.timestamp:%Y-%m-%d %H:%M}'
