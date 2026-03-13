from django.urls import path
from django.contrib.auth import views as auth_views
from . import views_templates

urlpatterns = [
    path('', views_templates.tableau_de_bord, name='tableau_de_bord'),
    path('inscription/', views_templates.inscription, name='inscription'),
    path('connexion/', auth_views.LoginView.as_view(
        template_name='accounts/connexion.html',
        redirect_authenticated_user=True
    ), name='connexion'),
    path('deconnexion/', auth_views.LogoutView.as_view(), name='deconnexion'),
    path('profil/', views_templates.profil, name='profil'),
]