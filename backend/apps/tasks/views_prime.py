from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import datetime, timedelta
from .models import Tache


@login_required
def voir_ma_prime(request):
    """
    Vue pour afficher la prime du professeur connecté
    """
    # Vérifier que l'utilisateur est un professeur
    if not request.user.est_professeur:
        messages.error(request, "Cette page est réservée aux professeurs.")
        return redirect('tableau_de_bord')

    # Récupérer l'année sélectionnée
    annee = request.GET.get('annee')
    if annee:
        annee = int(annee)
    else:
        annee = timezone.now().year

    # Définir la période de calcul
    date_debut = datetime(annee, 1, 1)
    date_fin = datetime(annee, 12, 31, 23, 59, 59)
    date_debut = timezone.make_aware(date_debut)
    date_fin = timezone.make_aware(date_fin)

    # Récupérer toutes les tâches du professeur pour l'année
    taches = Tache.objects.filter(
        assignee_a=request.user,
        date_creation__gte=date_debut,
        date_creation__lte=date_fin
    ).order_by('-date_limite')

    # Calcul des statistiques
    total_taches = taches.count()
    taches_terminees = taches.filter(statut='TERMINE')
    nb_terminees = taches_terminees.count()

    # Calcul des tâches terminées dans les délais
    nb_dans_delais = 0
    taches_en_retard = []

    for tache in taches_terminees:
        if tache.date_fin and tache.date_limite:
            if tache.date_fin <= tache.date_limite:
                nb_dans_delais += 1
            else:
                taches_en_retard.append(tache)

    # Calcul du taux de respect des délais
    taux_delais = (nb_dans_delais / nb_terminees * 100) if nb_terminees > 0 else 0

    # Calcul de la prime selon les règles
    prime = 0
    niveau = "Non éligible"
    message = ""

    if taux_delais >= 100:
        prime = 100000
        niveau = "🏆 PLATINE - 100%"
        message = "Félicitations ! Vous avez atteint 100% de tâches dans les délais."
    elif taux_delais >= 90:
        prime = 30000
        niveau = "🥇 OR - ≥90%"
        message = "Excellent travail ! Vous êtes éligible à la prime OR."
    elif taux_delais >= 75:
        niveau = "🥈 ARGENT - ≥75%"
        message = f"Bonne performance ! Il vous manque {90 - taux_delais:.1f}% pour atteindre la prime OR."
    elif taux_delais >= 50:
        niveau = "🥉 BRONZE - ≥50%"
        message = f"Continuez vos efforts ! Il vous manque {90 - taux_delais:.1f}% pour atteindre la prime."
    else:
        niveau = "⚪ En développement"
        message = f"Persévérez ! Votre taux actuel est de {taux_delais:.1f}%. Objectif : 90%."

    # Statistiques par mois
    stats_mensuelles = []
    for mois in range(1, 13):
        debut_mois = datetime(annee, mois, 1)
        if mois == 12:
            fin_mois = datetime(annee, 12, 31, 23, 59, 59)
        else:
            fin_mois = datetime(annee, mois + 1, 1) - timedelta(seconds=1)

        debut_mois = timezone.make_aware(debut_mois)
        fin_mois = timezone.make_aware(fin_mois)

        taches_mois = taches.filter(
            date_creation__gte=debut_mois,
            date_creation__lte=fin_mois
        )

        if taches_mois.exists():
            stats_mensuelles.append({
                'mois': debut_mois.strftime('%B %Y'),
                'total': taches_mois.count(),
                'terminees': taches_mois.filter(statut='TERMINE').count(),
            })

    # Contexte pour le template
    context = {
        'professeur': request.user,
        'annee': annee,
        'annees': [2024, 2025, 2026, 2027, 2028],
        'statistiques': {
            'total_taches': total_taches,
            'taches_terminees': nb_terminees,
            'taches_dans_delais': nb_dans_delais,
            'taches_en_retard': len(taches_en_retard),
            'taux_delais': round(taux_delais, 2),
        },
        'prime': {
            'montant': prime,
            'niveau': niveau,
            'message': message,
            'eligible': prime > 0
        },
        'taches_retard': taches_en_retard[:5],  # 5 dernières tâches en retard
        'stats_mensuelles': stats_mensuelles,
    }

    return render(request, 'tasks/ma_prime.html', context)


@login_required
def api_ma_prime(request):
    """
    API pour récupérer les données de prime au format JSON
    """
    from django.http import JsonResponse

    if not request.user.est_professeur:
        return JsonResponse({'error': 'Non autorisé'}, status=403)

    annee = request.GET.get('annee')
    if annee:
        annee = int(annee)
    else:
        annee = timezone.now().year

    date_debut = datetime(annee, 1, 1)
    date_fin = datetime(annee, 12, 31, 23, 59, 59)
    date_debut = timezone.make_aware(date_debut)
    date_fin = timezone.make_aware(date_fin)

    taches = Tache.objects.filter(
        assignee_a=request.user,
        date_creation__gte=date_debut,
        date_creation__lte=date_fin
    )

    total = taches.count()
    terminees = taches.filter(statut='TERMINE').count()

    dans_delais = 0
    for tache in taches.filter(statut='TERMINE'):
        if tache.date_fin and tache.date_limite and tache.date_fin <= tache.date_limite:
            dans_delais += 1

    taux = (dans_delais / terminees * 100) if terminees > 0 else 0

    prime = 0
    if taux >= 100:
        prime = 100000
    elif taux >= 90:
        prime = 30000

    return JsonResponse({
        'professeur': request.user.get_full_name(),
        'annee': annee,
        'statistiques': {
            'total': total,
            'terminees': terminees,
            'dans_delais': dans_delais,
            'taux': round(taux, 2)
        },
        'prime': prime
    })