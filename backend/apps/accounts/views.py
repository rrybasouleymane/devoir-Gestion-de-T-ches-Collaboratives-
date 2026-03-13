from rest_framework import generics, permissions, status
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from .serializers import (
    InscriptionUtilisateurSerializer,
    ProfilUtilisateurSerializer,
    UtilisateurListSerializer
)
from .permissions import EstProprietaireOuLectureSeule

Utilisateur = get_user_model()


class InscriptionUtilisateurView(generics.CreateAPIView):
    """
    Vue d'inscription pour les nouveaux utilisateurs
    """
    queryset = Utilisateur.objects.all()
    serializer_class = InscriptionUtilisateurSerializer
    permission_classes = [permissions.AllowAny]


class ProfilUtilisateurView(generics.RetrieveUpdateAPIView):
    """
    Vue pour consulter et modifier le profil utilisateur
    """
    serializer_class = ProfilUtilisateurSerializer
    permission_classes = [permissions.IsAuthenticated, EstProprietaireOuLectureSeule]

    def get_object(self):
        return self.request.user


class ListeUtilisateursView(generics.ListAPIView):
    """
    Vue pour lister tous les utilisateurs (pour les assignments)
    """
    serializer_class = UtilisateurListSerializer
    permission_classes = [permissions.IsAuthenticated]  # <- corrigé ici

    def get_queryset(self):
        queryset = Utilisateur.objects.filter(is_active=True)
        type_util = self.request.query_params.get('type', None)
        if type_util:
            queryset = queryset.filter(type_utilisateur=type_util.upper())
        return queryset

