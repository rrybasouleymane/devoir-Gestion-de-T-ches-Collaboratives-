from django.urls import path
from . import views_templates

urlpatterns = [
    path('', views_templates.liste_projets, name='liste_projets'),
    path('creer/', views_templates.creer_projet, name='creer_projet'),
    path('<int:projet_id>/', views_templates.detail_projet, name='detail_projet'),
    path('<int:projet_id>/modifier/', views_templates.modifier_projet, name='modifier_projet'),
    path('<int:projet_id>/supprimer/', views_templates.supprimer_projet, name='supprimer_projet'),
    path('<int:projet_id>/ajouter_membre/', views_templates.ajouter_membre, name='ajouter_membre'),
]