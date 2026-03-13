from rest_framework import serializers
from .models import Projet
from apps.accounts.serializers import UtilisateurListSerializer
from apps.tasks.serializers import TacheListSerializer


class ProjetSerializer(serializers.ModelSerializer):
    """
    Serializer de base pour les projets
    """
    cree_par_nom = serializers.CharField(source='cree_par.get_full_name', read_only=True)
    nombre_taches = serializers.IntegerField(source='nombre_taches', read_only=True)
    progression = serializers.IntegerField(source='progression', read_only=True)

    class Meta:
        model = Projet
        fields = ('id', 'titre', 'description', 'cree_par', 'cree_par_nom',
                  'nombre_taches', 'progression', 'date_creation', 'date_mise_a_jour')
        read_only_fields = ('cree_par', 'date_creation', 'date_mise_a_jour')


class ProjetDetailSerializer(serializers.ModelSerializer):
    """
    Serializer détaillé pour les projets (avec membres et tâches)
    """
    cree_par = UtilisateurListSerializer(read_only=True)
    membres = UtilisateurListSerializer(many=True, read_only=True)
    taches = TacheListSerializer(many=True, read_only=True)
    nombre_taches = serializers.IntegerField(source='nombre_taches', read_only=True)
    nombre_taches_terminees = serializers.IntegerField(source='nombre_taches_terminees', read_only=True)
    progression = serializers.IntegerField(source='progression', read_only=True)

    class Meta:
        model = Projet
        fields = ('id', 'titre', 'description', 'cree_par', 'membres',
                  'taches', 'nombre_taches', 'nombre_taches_terminees',
                  'progression', 'date_creation', 'date_mise_a_jour')