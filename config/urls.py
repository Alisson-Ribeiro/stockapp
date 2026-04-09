from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.stocks.urls')),
    path('watchlist/', include('apps.watchlist.urls')),
    path('accounts/', include('apps.accounts.urls')),
]
