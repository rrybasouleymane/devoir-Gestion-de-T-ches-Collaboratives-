from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from rest_framework import permissions

from apps.projects.views import ProjetViewSet
from apps.tasks.views import TacheViewSet
from apps.tasks.views_stats import statistiques_utilisateur, primes_professeurs
from apps.accounts.views import InscriptionUtilisateurView, ProfilUtilisateurView
from apps.tasks import views_prime

from django.contrib.auth import views as auth_views

# Configuration Swagger
schema_view = get_schema_view(
    openapi.Info(
        title="API Gestion de Tâches ESMT",
        default_version='v1',
        description="API pour la gestion de tâches collaboratives",
        contact=openapi.Contact(email="contact@esmt.sn"),
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)

# Router API
routeur = DefaultRouter()
routeur.register(r'projets', ProjetViewSet, basename='projet')
routeur.register(r'taches', TacheViewSet, basename='tache')

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # Documentation API
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    
    # Authentification API
    path('api/token/', TokenObtainPairView.as_view(), name='obtention_token'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='rafraichissement_token'),
    
    # API Comptes
    path('api/inscription/', InscriptionUtilisateurView.as_view(), name='inscription_utilisateur'),
    path('api/profil/', ProfilUtilisateurView.as_view(), name='profil_utilisateur'),
    
    # API Statistiques
    path('api/stats/utilisateur/', statistiques_utilisateur, name='stats_utilisateur'),
    path('api/stats/utilisateur/<int:utilisateur_id>/', statistiques_utilisateur, name='stats_utilisateur_detail'),
    path('api/stats/primes/', primes_professeurs, name='primes_professeurs'),
    
    # API Router
    path('api/', include(routeur.urls)),
    
    # Vues Templates (Objectif 1)
    path('', include('apps.accounts.urls_templates')),
    path('projets/', include('apps.projects.urls_templates')),
    path('taches/', include('apps.tasks.urls_templates')),

    path('ma-prime/', include('apps.tasks.urls_prime')),
]

# Servir les fichiers médias en développement
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)