from django.db import models
from django.contrib.auth.models import User
from apps.stocks.models import Stock


class Watchlist(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='watchlist')
    stocks = models.ManyToManyField(Stock, blank=True, related_name='watchlists')

    def __str__(self):
        return f'Watchlist de {self.user.username}'
