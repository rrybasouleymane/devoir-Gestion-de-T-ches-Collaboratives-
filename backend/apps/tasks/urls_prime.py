from django.urls import path
from . import views_prime

urlpatterns = [
    path('', views_prime.voir_ma_prime, name='ma_prime'),
]