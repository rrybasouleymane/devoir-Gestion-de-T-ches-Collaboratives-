from django.urls import path
from . import views
from . import views_templates

urlpatterns = [
    path('inscription/', views.InscriptionUtilisateurView.as_view(), name='api_inscription'),
    path('profil/', views.ProfilUtilisateurView.as_view(), name='api_profil'),
    path('utilisateurs/', views.ListeUtilisateursView.as_view(), name='api_utilisateurs'),

    path('deconnexion/', views.deconnexion, name='deconnexion'),
]