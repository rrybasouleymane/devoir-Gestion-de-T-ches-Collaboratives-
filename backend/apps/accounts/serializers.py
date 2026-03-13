from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

Utilisateur = get_user_model()


class InscriptionUtilisateurSerializer(serializers.ModelSerializer):
    """
    Serializer pour l'inscription des utilisateurs
    """
    mot_de_passe = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    mot_de_passe2 = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'}
    )

    class Meta:
        model = Utilisateur
        fields = ('username', 'email', 'mot_de_passe', 'mot_de_passe2',
                  'first_name', 'last_name', 'type_utilisateur', 'telephone')

    def validate(self, attrs):
        if attrs['mot_de_passe'] != attrs['mot_de_passe2']:
            raise serializers.ValidationError({
                "mot_de_passe": "Les mots de passe ne correspondent pas."
            })
        return attrs

    def create(self, validated_data):
        validated_data.pop('mot_de_passe2')
        utilisateur = Utilisateur.objects.create_user(**validated_data)
        return utilisateur


class ProfilUtilisateurSerializer(serializers.ModelSerializer):
    """
    Serializer pour le profil utilisateur
    """

    class Meta:
        model = Utilisateur
        fields = ('id', 'username', 'email', 'first_name', 'last_name',
                  'type_utilisateur', 'avatar', 'bio', 'telephone')
        read_only_fields = ('id', 'type_utilisateur')


class UtilisateurListSerializer(serializers.ModelSerializer):
    """
    Serializer simplifié pour la liste des utilisateurs
    """
    nom_complet = serializers.SerializerMethodField()

    class Meta:
        model = Utilisateur
        fields = ('id', 'username', 'email', 'nom_complet', 'type_utilisateur', 'avatar')

    def get_nom_complet(self, obj):
        return obj.get_full_name()