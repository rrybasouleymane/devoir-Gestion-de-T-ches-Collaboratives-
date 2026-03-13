from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model
from .models import Projet
from .serializers import ProjetSerializer, ProjetDetailSerializer
from .permissions import EstCreateurProjet, PeutModifierProjet

Utilisateur = get_user_model()


class ProjetViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour les opérations CRUD sur les projets
    """
    serializer_class = ProjetSerializer
    permission_classes = [permissions.IsAuthenticated, PeutModifierProjet]

    def get_queryset(self):
        """Filtre les projets pour ne montrer que ceux dont l'utilisateur est membre"""
        return Projet.objects.filter(membres=self.request.user)

    def get_serializer_class(self):
        """Utilise le serializer détaillé pour les requêtes individuelles"""
        if self.action == 'retrieve':
            return ProjetDetailSerializer
        return ProjetSerializer

    def perform_create(self, serializer):
        """Crée un projet et ajoute le créateur comme membre"""
        projet = serializer.save(cree_par=self.request.user)
        projet.membres.add(self.request.user)

    @action(detail=True, methods=['post'])
    def ajouter_membre(self, request, pk=None):
        """
        Action personnalisée pour ajouter un membre au projet
        """
        projet = self.get_object()

        # Vérifier que l'utilisateur est le créateur
        if projet.cree_par != request.user:
            return Response(
                {'erreur': 'Seul le créateur du projet peut ajouter des membres'},
                status=status.HTTP_403_FORBIDDEN
            )

        utilisateur_id = request.data.get('utilisateur_id')
        if not utilisateur_id:
            return Response(
                {'erreur': 'ID utilisateur requis'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            utilisateur = Utilisateur.objects.get(id=utilisateur_id)
            projet.membres.add(utilisateur)
            return Response({'message': f'{utilisateur.username} ajouté au projet'})
        except Utilisateur.DoesNotExist:
            return Response(
                {'erreur': 'Utilisateur non trouvé'},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=True, methods=['delete'])
    def retirer_membre(self, request, pk=None):
        """
        Action personnalisée pour retirer un membre du projet
        """
        projet = self.get_object()

        if projet.cree_par != request.user:
            return Response(
                {'erreur': 'Seul le créateur du projet peut retirer des membres'},
                status=status.HTTP_403_FORBIDDEN
            )

        utilisateur_id = request.data.get('utilisateur_id')
        if not utilisateur_id:
            return Response(
                {'erreur': 'ID utilisateur requis'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            utilisateur = Utilisateur.objects.get(id=utilisateur_id)
            if utilisateur == projet.cree_par:
                return Response(
                    {'erreur': 'Impossible de retirer le créateur du projet'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            projet.membres.remove(utilisateur)
            return Response({'message': f'{utilisateur.username} retiré du projet'})
        except Utilisateur.DoesNotExist:
            return Response(
                {'erreur': 'Utilisateur non trouvé'},
                status=status.HTTP_404_NOT_FOUND
            )