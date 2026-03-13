from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import datetime
from .models import Tache
from .forms import FormulaireTache
from apps.projects.models import Projet
from django.contrib.auth import get_user_model

Utilisateur = get_user_model()


@login_required
def liste_taches(request):
    """
    Vue pour lister toutes les tâches accessibles par l'utilisateur
    """
    print("=" * 50)
    print("Fonction: liste_taches")
    print("Utilisateur:", request.user)

    # Récupérer tous les projets dont l'utilisateur est membre
    projets_user = request.user.projets.all()
    taches = Tache.objects.filter(projet__in=projets_user)

    # Filtres
    projet_id = request.GET.get('projet')
    statut = request.GET.get('statut')

    if projet_id:
        taches = taches.filter(projet_id=projet_id)
    if statut:
        taches = taches.filter(statut=statut)

    print("Nombre de tâches trouvées:", taches.count())

    return render(request, 'tasks/tache_liste.html', {
        'taches': taches,
        'titre': 'Toutes les tâches'
    })


@login_required
def detail_tache(request, tache_id):
    """
    Vue pour afficher les détails d'une tâche
    """
    print("=" * 50)
    print("Fonction: detail_tache")
    print("Tâche ID:", tache_id)

    tache = get_object_or_404(Tache, id=tache_id, projet__membres=request.user)

    # Vérifier les permissions de modification
    peut_modifier = (tache.projet.cree_par == request.user or tache.assignee_a == request.user)

    print("Tâche:", tache.titre)
    print("Peut modifier:", peut_modifier)

    context = {
        'tache': tache,
        'peut_modifier': peut_modifier,
        'titre': tache.titre
    }

    return render(request, 'tasks/tache_detail.html', context)


@login_required
def creer_tache(request, projet_id):
    """
    Vue pour créer une nouvelle tâche dans un projet
    """
    print("=" * 50)
    print("Fonction: creer_tache")
    print("Projet ID:", projet_id)
    print("Méthode:", request.method)
    print("Utilisateur:", request.user)

    # Récupérer le projet
    projet = get_object_or_404(Projet, id=projet_id, membres=request.user)

    print("Projet trouvé:", projet.titre)
    print("Créateur du projet:", projet.cree_par.username)
    print("Est-ce que l'utilisateur est le créateur?", projet.cree_par == request.user)

    # VÉRIFICATION IMPORTANTE: Seul le créateur peut ajouter des tâches
    if projet.cree_par != request.user:
        messages.error(request, " Seul le créateur du projet peut ajouter des tâches.")
        print(" Accès refusé: l'utilisateur n'est pas le créateur")
        return redirect('detail_projet', projet_id=projet.id)

    print("Accès autorisé: l'utilisateur est le créateur")

    if request.method == 'POST':
        print("\n--- Données POST reçues ---")
        print("Données brutes:", request.POST)

        # Récupérer les données du formulaire
        titre = request.POST.get('titre')
        description = request.POST.get('description')
        assignee_a_id = request.POST.get('assignee_a')
        date_limite = request.POST.get('date_limite')

        print("\nDonnées extraites:")
        print("- Titre:", titre)
        print("- Description:", description)
        print("- Assigné à ID:", assignee_a_id)
        print("- Date limite:", date_limite)

        # Validation des champs requis
        if not titre or not description or not date_limite:
            print(" Champs manquants!")
            messages.error(request, 'Tous les champs sont requis.')
            return render(request, 'tasks/tache_form.html', {
                'projet': projet,
                'membres': projet.membres.all(),
                'action': 'Créer',
                'erreur': 'Champs manquants'
            })

        try:
            # Créer la tâche
            print("\n--- Création de la tâche ---")
            tache = Tache.objects.create(
                titre=titre,
                description=description,
                projet=projet,
                cree_par=request.user,
                date_limite=date_limite
            )
            print("Tâche créée avec ID:", tache.id)

            # Vérification pour les étudiants (ne peuvent pas assigner à des professeurs)
            if assignee_a_id:
                try:
                    assignee = Utilisateur.objects.get(id=assignee_a_id)

                    # Règle: Les étudiants ne peuvent pas assigner à des professeurs
                    if request.user.est_etudiant and assignee.est_professeur:
                        messages.warning(request,
                                         ' Les étudiants ne peuvent pas assigner des tâches aux professeurs. La tâche a été créée sans assignation.')
                        print(" Étudiant tentant d'assigner à un professeur - assignation ignorée")
                    else:
                        tache.assignee_a = assignee
                        tache.save()
                        print("Tâche assignée à:", assignee.username)
                        messages.success(request, f' Tâche "{titre}" créée et assignée à {assignee.get_full_name()}!')

                except Utilisateur.DoesNotExist:
                    print(" Utilisateur non trouvé avec ID:", assignee_a_id)
                    messages.success(request, f' Tâche "{titre}" créée avec succès!')
            else:
                messages.success(request, f' Tâche "{titre}" créée avec succès!')

            return redirect('detail_projet', projet_id=projet.id)

        except Exception as e:
            print("ERREUR lors de la création:", str(e))
            messages.error(request, f'Erreur lors de la création: {str(e)}')

    # Pour GET, afficher le formulaire
    membres = projet.membres.all()
    print("\nMembres du projet disponibles pour assignation:")
    for m in membres:
        print(f"  - {m.username} ({m.get_type_utilisateur_display()})")

    return render(request, 'tasks/tache_form.html', {
        'projet': projet,
        'membres': membres,
        'action': 'Créer'
    })


@login_required
def modifier_tache(request, tache_id):
    """
    Vue pour modifier une tâche existante
    """
    print("=" * 50)
    print("Fonction: modifier_tache")
    print("Tâche ID:", tache_id)

    tache = get_object_or_404(Tache, id=tache_id)
    projet = tache.projet

    print("Tâche:", tache.titre)
    print("Projet:", projet.titre)
    print("Créateur du projet:", projet.cree_par.username)
    print("Assigné à:", tache.assignee_a.username if tache.assignee_a else "Personne")
    print("Utilisateur actuel:", request.user.username)

    # Règle de permission: Le créateur du projet OU l'utilisateur assigné peut modifier
    peut_modifier = (projet.cree_par == request.user or tache.assignee_a == request.user)
    print("Peut modifier?", peut_modifier)

    if not peut_modifier:
        messages.error(request, " Vous n'avez pas la permission de modifier cette tâche.")
        print("Accès refusé")
        return redirect('detail_tache', tache_id=tache.id)

    print(" Accès autorisé")

    if request.method == 'POST':
        print("\n--- Données POST reçues ---")
        print(request.POST)

        titre = request.POST.get('titre')
        description = request.POST.get('description')
        assignee_a_id = request.POST.get('assignee_a')
        statut = request.POST.get('statut')
        date_limite = request.POST.get('date_limite')

        if titre and description and date_limite:
            try:
                tache.titre = titre
                tache.description = description
                tache.date_limite = date_limite

                if statut:
                    tache.statut = statut

                # Gestion de l'assignation
                if assignee_a_id:
                    try:
                        assignee = Utilisateur.objects.get(id=assignee_a_id)

                        # Règle: Les étudiants ne peuvent pas assigner à des professeurs
                        if request.user.est_etudiant and assignee.est_professeur:
                            messages.warning(request,
                                             ' Les étudiants ne peuvent pas assigner des tâches aux professeurs.')
                            print(" Étudiant tentant d'assigner à un professeur - modification ignorée")
                        else:
                            tache.assignee_a = assignee
                            print("Assignation modifiée vers:", assignee.username)
                    except Utilisateur.DoesNotExist:
                        pass
                else:
                    tache.assignee_a = None

                tache.save()
                messages.success(request, 'Tâche modifiée avec succès!')
                return redirect('detail_tache', tache_id=tache.id)

            except Exception as e:
                print(" Erreur:", str(e))
                messages.error(request, f'Erreur: {str(e)}')
        else:
            messages.error(request, 'Tous les champs sont requis.')

    return render(request, 'tasks/tache_form.html', {
        'tache': tache,
        'projet': projet,
        'membres': projet.membres.all(),
        'action': 'Modifier'
    })


@login_required
def supprimer_tache(request, tache_id):
    """
    Vue pour supprimer une tâche
    """
    print("=" * 50)
    print("Fonction: supprimer_tache")
    print("Tâche ID:", tache_id)

    tache = get_object_or_404(Tache, id=tache_id)
    projet = tache.projet

    print("Tâche:", tache.titre)
    print("Projet:", projet.titre)
    print("Créateur du projet:", projet.cree_par.username)
    print("Utilisateur actuel:", request.user.username)

    # VÉRIFICATION: Seul le créateur du projet peut supprimer des tâches
    if projet.cree_par != request.user:
        messages.error(request, "❌ Seul le créateur du projet peut supprimer des tâches.")
        print("❌ Accès refusé")
        return redirect('detail_tache', tache_id=tache.id)

    print(" Accès autorisé")

    if request.method == 'POST':
        titre = tache.titre
        projet_id = projet.id
        tache.delete()
        messages.success(request, f' Tâche "{titre}" supprimée avec succès!')
        print("Tâche supprimée")
        return redirect('detail_projet', projet_id=projet_id)

    return render(request, 'tasks/tache_confirm_delete.html', {
        'tache': tache,
        'titre': f'Supprimer {tache.titre}'
    })


@login_required
def changer_statut(request, tache_id):
    """
    Vue pour changer rapidement le statut d'une tâche
    """
    print("=" * 50)
    print("Fonction: changer_statut")
    print("Tâche ID:", tache_id)

    tache = get_object_or_404(Tache, id=tache_id, projet__membres=request.user)

    print("Tâche:", tache.titre)
    print("Statut actuel:", tache.statut)
    print("Utilisateur:", request.user)

    if request.method == 'POST':
        nouveau_statut = request.POST.get('statut')
        print("Nouveau statut demandé:", nouveau_statut)

        if nouveau_statut in dict(Tache.Statut.choices):
            tache.statut = nouveau_statut
            tache.save()
            messages.success(request, f'Statut mis à jour: {tache.get_statut_display()}')
            print(" Statut changé avec succès")
        else:
            print(" Statut invalide")
            messages.error(request, 'Statut invalide.')

    return redirect(request.META.get('HTTP_REFERER', 'liste_taches'))