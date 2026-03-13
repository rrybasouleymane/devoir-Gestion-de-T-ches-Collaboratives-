from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TacheViewSet
from . import views_prime

from .views import test_email

router = DefaultRouter()
router.register(r'', TacheViewSet, basename='tache')

urlpatterns = [
    # URLs API
    path('api/', include(router.urls)),

    # URLs pour les primes
    path('ma-prime/', views_prime.voir_ma_prime, name='ma_prime'),
    path('api/ma-prime/', views_prime.api_ma_prime, name='api_ma_prime'),

path("test-email/", test_email, name="test_email"),
]
