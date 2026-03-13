from rest_framework import permissions


class EstProprietaireOuLectureSeule(permissions.BasePermission):
    """
    Permission personnalisée : seul le propriétaire peut modifier
    """
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj == request.user


class EstProfesseur(permissions.BasePermission):
    """
    Permission : uniquement pour les professeurs
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.est_professeur


class EstEtudiant(permissions.BasePermission):
    """
    Permission : uniquement pour les étudiants
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.est_etudiant