from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('stock/<str:symbol>/', views.stock_detail, name='stock_detail'),
    path('search/', views.search_view, name='stock_search'),
    path('forex/', views.forex_widget_view, name='forex_widget'),
]
