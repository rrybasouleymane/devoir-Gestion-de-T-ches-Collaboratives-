from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model
from .models import Projet
from apps.tasks.models import Tache
from apps.tasks.forms import FormulaireTache

Utilisateur = get_user_model()


@login_required
def liste_projets(request):
    """
    Vue pour lister tous les projets de l'utilisateur
    """
    projets = Projet.objects.filter(membres=request.user)
    # CHANGÉ: 'projects/' -> 'projets/'
    return render(request, 'projets/liste_projets.html', {
        'projets': projets,
        'titre': 'Mes Projets'
    })


@login_required
def detail_projet(request, projet_id):
    """
    Vue pour afficher les détails d'un projet
    """
    projet = get_object_or_404(Projet, id=projet_id, membres=request.user)
    taches = Tache.objects.filter(projet=projet)

    # Statistiques du projet
    stats = {
        'total': taches.count(),
        'a_faire': taches.filter(statut='A_FAIRE').count(),
        'en_cours': taches.filter(statut='EN_COURS').count(),
        'terminees': taches.filter(statut='TERMINE').count(),
    }

    context = {
        'projet': projet,
        'taches': taches,
        'stats': stats,
        'est_createur': projet.cree_par == request.user,
        'titre': projet.titre
    }

    # CHANGÉ: 'projects/' -> 'projets/'
    return render(request, 'projets/detail_projet.html', context)


@login_required
def creer_projet(request):
    """
    Vue pour créer un nouveau projet
    """
    if request.method == 'POST':
        titre = request.POST.get('titre')
        description = request.POST.get('description')

        if titre and description:
            projet = Projet.objects.create(
                titre=titre,
                description=description,
                cree_par=request.user
            )
            projet.membres.add(request.user)
            messages.success(request, f'Projet "{titre}" créé avec succès!')
            return redirect('detail_projet', projet_id=projet.id)
        else:
            messages.error(request, 'Tous les champs sont requis.')

    # CHANGÉ: 'projects/' -> 'projets/'
    return render(request, 'projets/projet_form.html', {
        'titre': 'Créer un projet',
        'action': 'Créer'
    })


@login_required
def modifier_projet(request, projet_id):
    """
    Vue pour modifier un projet existant
    """
    projet = get_object_or_404(Projet, id=projet_id, cree_par=request.user)

    if request.method == 'POST':
        titre = request.POST.get('titre')
        description = request.POST.get('description')

        if titre and description:
            projet.titre = titre
            projet.description = description
            projet.save()
            messages.success(request, 'Projet mis à jour avec succès!')
            return redirect('detail_projet', projet_id=projet.id)
        else:
            messages.error(request, 'Tous les champs sont requis.')

    # CHANGÉ: 'projects/' -> 'projets/'
    return render(request, 'projets/projet_form.html', {
        'projet': projet,
        'titre': f'Modifier {projet.titre}',
        'action': 'Modifier'
    })


@login_required
def supprimer_projet(request, projet_id):
    """
    Vue pour supprimer un projet
    """
    projet = get_object_or_404(Projet, id=projet_id, cree_par=request.user)

    if request.method == 'POST':
        titre = projet.titre
        projet.delete()
        messages.success(request, f'Projet "{titre}" supprimé avec succès!')
        return redirect('liste_projets')

    # CHANGÉ: 'projects/' -> 'projets/'
    return render(request, 'projets/projet_confirm_delete.html', {
        'projet': projet,
        'titre': f'Supprimer {projet.titre}'
    })


@login_required
def ajouter_membre(request, projet_id):
    """
    Vue pour ajouter un membre au projet
    """
    projet = get_object_or_404(Projet, id=projet_id, cree_par=request.user)

    if request.method == 'POST':
        email = request.POST.get('email')
        try:
            utilisateur = Utilisateur.objects.get(email=email)
            projet.membres.add(utilisateur)
            messages.success(request, f'{utilisateur.username} ajouté au projet!')
        except Utilisateur.DoesNotExist:
            messages.error(request, 'Aucun utilisateur trouvé avec cet email.')

        return redirect('detail_projet', projet_id=projet.id)

    return redirect('detail_projet', projet_id=projet.id)