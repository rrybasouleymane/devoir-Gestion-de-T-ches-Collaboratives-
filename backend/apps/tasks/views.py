from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from .models import Tache, StatistiquesTaches
from .serializers import TacheSerializer, TacheListSerializer
from .permissions import PeutModifierTache, EtudiantNePeutPasAssignerProfesseur

from django.http import HttpResponse
from .utils import notifier_taches_proches


def test_email(request):

    notifier_taches_proches()

    return HttpResponse("Email envoyé aux étudiants !")


class TacheViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour les opérations CRUD sur les tâches
    """
    serializer_class = TacheSerializer
    permission_classes = [
        permissions.IsAuthenticated,
        PeutModifierTache,
        EtudiantNePeutPasAssignerProfesseur
    ]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['projet', 'statut', 'assignee_a']

    def get_queryset(self):
        """
        Filtre les tâches pour ne montrer que celles des projets
        dont l'utilisateur est membre
        """
        return Tache.objects.filter(projet__membres=self.request.user)

    def get_serializer_class(self):
        """
        Utilise le serializer simplifié pour la liste
        """
        if self.action == 'list':
            return TacheListSerializer
        return TacheSerializer

    def perform_create(self, serializer):
        """
        Crée une tâche avec l'utilisateur actuel comme créateur
        """
        serializer.save(cree_par=self.request.user)

    @action(detail=True, methods=['post'])
    def changer_statut(self, request, pk=None):
        """
        Action personnalisée pour changer le statut d'une tâche
        """
        tache = self.get_object()
        nouveau_statut = request.data.get('statut')

        if not nouveau_statut:
            return Response(
                {'erreur': 'Statut requis'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if nouveau_statut not in dict(Tache.Statut.choices):
            return Response(
                {'erreur': 'Statut invalide'},
                status=status.HTTP_400_BAD_REQUEST
            )

        tache.statut = nouveau_statut
        tache.save()

        return Response({
            'message': f'Statut mis à jour: {nouveau_statut}',
            'tache': TacheSerializer(tache).data
        })

    @action(detail=False, methods=['get'])
    def mes_taches(self, request):
        """
        Action pour récupérer les tâches assignées à l'utilisateur connecté
        """
        taches = self.get_queryset().filter(assignee_a=request.user)
        serializer = TacheListSerializer(taches, many=True)
        return Response(serializer.data)


from rest_framework.decorators import action
from rest_framework.response import Response


class TacheViewSet(viewsets.ModelViewSet):
    # ... ton code existant ...

    @action(detail=False, methods=['get'])
    def prime_professeur(self, request):
        """
        Retourne la prime annuelle du professeur connecté
        """
        prime = StatistiquesTaches.calculer_prime(request.user)
        return Response({
            "utilisateur": request.user.username,
            "prime": prime
        })