from django.contrib import admin
from .models import Stock, Quote, OHLCVBar


@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = ('symbol', 'name', 'sector')
    search_fields = ('symbol', 'name')


@admin.register(Quote)
class QuoteAdmin(admin.ModelAdmin):
    list_display = ('stock', 'price', 'change_pct', 'volume', 'timestamp')
    list_filter = ('stock',)
    ordering = ('-timestamp',)


@admin.register(OHLCVBar)
class OHLCVBarAdmin(admin.ModelAdmin):
    list_display = ('stock', 'timestamp', 'open', 'high', 'low', 'close', 'volume')
    list_filter = ('stock',)
    ordering = ('-timestamp',)
