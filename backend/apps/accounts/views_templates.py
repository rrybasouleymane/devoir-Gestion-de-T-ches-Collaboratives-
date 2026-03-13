from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import FormulaireInscriptionUtilisateur, FormulaireProfilUtilisateur
from apps.projects.models import Projet
from apps.tasks.models import Tache

from django.contrib.auth import logout
from django.shortcuts import redirect

from django.contrib.auth import logout

from django.shortcuts import redirect
from django.contrib.auth import logout

def deconnexion(request):
    logout(request)
    return redirect('connexion')
def inscription(request):
    """
    Vue d'inscription pour les templates
    """
    if request.user.is_authenticated:
        return redirect('tableau_de_bord')

    if request.method == 'POST':
        formulaire = FormulaireInscriptionUtilisateur(request.POST, request.FILES)
        if formulaire.is_valid():
            utilisateur = formulaire.save()
            messages.success(request, 'Inscription réussie ! Bienvenue sur ESMT Tasks.')
            return redirect('connexion')
    else:
        formulaire = FormulaireInscriptionUtilisateur()

    return render(request, 'accounts/inscription.html', {
        'formulaire': formulaire,
        'titre': 'Inscription'
    })


@login_required
def profil(request):
    """
    Vue du profil utilisateur pour les templates
    """
    if request.method == 'POST':
        formulaire = FormulaireProfilUtilisateur(request.POST, request.FILES, instance=request.user)
        if formulaire.is_valid():
            formulaire.save()
            messages.success(request, 'Profil mis à jour avec succès !')
            return redirect('profil')
    else:
        formulaire = FormulaireProfilUtilisateur(instance=request.user)

    return render(request, 'accounts/profil.html', {
        'formulaire': formulaire,
        'titre': 'Mon Profil'
    })


@login_required
def tableau_de_bord(request):
    """
    Tableau de bord principal
    """
    # Projets de l'utilisateur
    projets = Projet.objects.filter(membres=request.user)

    # Statistiques des tâches
    taches_total = Tache.objects.filter(projet__membres=request.user)
    taches_a_faire = taches_total.filter(statut='A_FAIRE').count()
    taches_en_cours = taches_total.filter(statut='EN_COURS').count()
    taches_terminees = taches_total.filter(statut='TERMINE').count()

    # Tâches assignées à l'utilisateur
    mes_taches = Tache.objects.filter(assignee_a=request.user).order_by('date_limite')[:5]

    context = {
        'projets': projets,
        'stats': {
            'total': taches_total.count(),
            'a_faire': taches_a_faire,
            'en_cours': taches_en_cours,
            'terminees': taches_terminees,
        },
        'mes_taches': mes_taches,
        'titre': 'Tableau de bord'
    }

    return render(request, 'accounts/tableau_de_bord.html', context)