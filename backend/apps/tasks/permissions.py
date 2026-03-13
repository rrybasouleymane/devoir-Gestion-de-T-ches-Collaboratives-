from rest_framework import permissions


class PeutModifierTache(permissions.BasePermission):
    """
    Permission pour modifier une tâche
    - Le créateur du projet peut tout faire
    - L'utilisateur assigné peut modifier sa tâche
    - Les autres membres peuvent voir
    """

    def has_object_permission(self, request, view, obj):
        # Le créateur du projet peut tout faire
        if obj.projet.cree_par == request.user:
            return True

        # L'utilisateur assigné peut modifier sa tâche
        if obj.assignee_a == request.user:
            return True

        # Lecture seule pour les autres membres
        if request.method in permissions.SAFE_METHODS:
            return obj.projet.membres.filter(id=request.user.id).exists()

        return False


class EtudiantNePeutPasAssignerProfesseur(permissions.BasePermission):
    """
    Permission : les étudiants ne peuvent pas assigner de tâches à des professeurs
    """

    def has_permission(self, request, view):
        if request.method in ['POST', 'PUT', 'PATCH']:
            assignee_a_id = request.data.get('assignee_a')
            if assignee_a_id and request.user.est_etudiant:
                from django.contrib.auth import get_user_model
                Utilisateur = get_user_model()
                try:
                    utilisateur_assigne = Utilisateur.objects.get(id=assignee_a_id)
                    if utilisateur_assigne.est_professeur:
                        return False
                except Utilisateur.DoesNotExist:
                    pass
        return True