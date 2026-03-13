from rest_framework import permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from .models import StatistiquesTaches

Utilisateur = get_user_model()


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def statistiques_utilisateur(request, utilisateur_id=None):
    """
    API pour obtenir les statistiques d'un utilisateur
    """
    try:
        if utilisateur_id and request.user.is_staff:
            utilisateur = Utilisateur.objects.get(id=utilisateur_id)
        else:
            utilisateur = request.user

        periode = request.query_params.get('periode', 'annee')

        if periode not in ['trimestre', 'annee']:
            return Response(
                {'erreur': 'Période invalide. Utilisez "trimestre" ou "annee"'},
                status=status.HTTP_400_BAD_REQUEST
            )

        stats = StatistiquesTaches.get_statistiques_utilisateur(utilisateur, periode)

        # Ajouter le calcul de la prime si c'est un professeur
        if utilisateur.est_professeur:
            stats['prime'] = StatistiquesTaches.calculer_prime(utilisateur)

        return Response({
            'utilisateur': {
                'id': utilisateur.id,
                'nom': utilisateur.get_full_name(),
                'type': utilisateur.get_type_utilisateur_display()
            },
            'periode': periode,
            'statistiques': stats
        })

    except Utilisateur.DoesNotExist:
        return Response(
            {'erreur': 'Utilisateur non trouvé'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
@permission_classes([permissions.IsAdminUser])
def primes_professeurs(request):
    """
    API pour obtenir la liste des primes de tous les professeurs (admin seulement)
    """
    professeurs = Utilisateur.objects.filter(
        type_utilisateur='PROFESSEUR',
        is_active=True
    )

    resultats = []
    for professeur in professeurs:
        stats = StatistiquesTaches.get_statistiques_utilisateur(professeur, 'annee')
        prime = StatistiquesTaches.calculer_prime(professeur)

        if prime > 0:  # Ne montrer que les professeurs éligibles
            resultats.append({
                'professeur': {
                    'id': professeur.id,
                    'nom': professeur.get_full_name(),
                    'email': professeur.email,
                },
                'taux_achevement': stats['taux_achevement'],
                'taux_delais': stats['taux_delais_respectes'],
                'prime': prime
            })

    # Trier par prime décroissante
    resultats.sort(key=lambda x: x['prime'], reverse=True)

    return Response({
        'total_primes': sum(r['prime'] for r in resultats),
        'professeurs': resultats
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def statistiques_projet(request, projet_id):
    """
    API pour obtenir les statistiques d'un projet spécifique
    """
    from apps.projects.models import Projet

    try:
        projet = Projet.objects.get(id=projet_id, membres=request.user)
    except Projet.DoesNotExist:
        return Response(
            {'erreur': 'Projet non trouvé'},
            status=status.HTTP_404_NOT_FOUND
        )

    taches = projet.taches.all()
    total = taches.count()
    terminees = taches.filter(statut='TERMINE').count()

    # Statistiques par membre
    stats_membres = []
    for membre in projet.membres.all():
        taches_membre = taches.filter(assignee_a=membre)
        stats_membres.append({
            'membre': {
                'id': membre.id,
                'nom': membre.get_full_name()
            },
            'total': taches_membre.count(),
            'terminees': taches_membre.filter(statut='TERMINE').count(),
            'en_cours': taches_membre.filter(statut='EN_COURS').count()
        })

    return Response({
        'projet': {
            'id': projet.id,
            'titre': projet.titre
        },
        'statistiques': {
            'total_taches': total,
            'taches_terminees': terminees,
            'progression': (terminees / total * 100) if total > 0 else 0,
            'par_statut': {
                'a_faire': taches.filter(statut='A_FAIRE').count(),
                'en_cours': taches.filter(statut='EN_COURS').count(),
                'termine': terminees
            }
        },
        'statistiques_membres': stats_membres
    })