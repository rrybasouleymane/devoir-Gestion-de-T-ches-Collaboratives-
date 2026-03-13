from django.urls import path
from . import views_templates

urlpatterns = [
    path('', views_templates.liste_taches, name='liste_taches'),
    path('creer/<int:projet_id>/', views_templates.creer_tache, name='creer_tache'),
    path('<int:tache_id>/', views_templates.detail_tache, name='detail_tache'),
    path('<int:tache_id>/modifier/', views_templates.modifier_tache, name='modifier_tache'),
    path('<int:tache_id>/supprimer/', views_templates.supprimer_tache, name='supprimer_tache'),
    path('<int:tache_id>/changer-statut/', views_templates.changer_statut, name='changer_statut'),
]