from django.urls import path
from . import views

urlpatterns = [
    path('toggle/<str:symbol>/', views.toggle_stock, name='watchlist_toggle'),
]
