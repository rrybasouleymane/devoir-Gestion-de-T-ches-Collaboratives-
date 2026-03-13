from rest_framework import serializers
from .models import Tache
from apps.accounts.serializers import UtilisateurListSerializer


class TacheSerializer(serializers.ModelSerializer):
    """
    Serializer pour les tâches
    """
    assignee_a_nom = serializers.CharField(source='assignee_a.get_full_name', read_only=True)
    cree_par_nom = serializers.CharField(source='cree_par.get_full_name', read_only=True)
    projet_titre = serializers.CharField(source='projet.titre', read_only=True)
    est_en_retard = serializers.BooleanField(read_only=True)
    jours_restants = serializers.IntegerField(read_only=True)

    class Meta:
        model = Tache
        fields = ('id', 'titre', 'description', 'projet', 'projet_titre',
                  'assignee_a', 'assignee_a_nom', 'cree_par', 'cree_par_nom',
                  'statut', 'date_limite', 'date_fin', 'est_en_retard',
                  'jours_restants', 'date_creation', 'date_mise_a_jour')
        read_only_fields = ('cree_par', 'date_creation', 'date_mise_a_jour', 'date_fin')


class TacheListSerializer(serializers.ModelSerializer):
    """
    Serializer simplifié pour la liste des tâches
    """
    assignee_a_nom = serializers.CharField(source='assignee_a.get_full_name', read_only=True)
    est_en_retard = serializers.BooleanField(read_only=True)

    class Meta:
        model = Tache
        fields = ('id', 'titre', 'projet', 'assignee_a_nom', 'statut',
                  'date_limite', 'est_en_retard')