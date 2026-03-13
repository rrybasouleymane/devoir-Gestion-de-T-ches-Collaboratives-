from rest_framework import permissions


class EstCreateurProjet(permissions.BasePermission):
    """
    Permission : seul le créateur du projet peut modifier/supprimer
    """

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.cree_par == request.user


class PeutModifierProjet(permissions.BasePermission):
    """
    Permission pour modifier un projet
    - Le créateur peut tout faire
    - Les membres peuvent voir mais pas modifier
    """

    def has_object_permission(self, request, view, obj):
        # Le créateur peut tout faire
        if obj.cree_par == request.user:
            return True

        # Les membres peuvent voir
        if request.method in permissions.SAFE_METHODS:
            return obj.membres.filter(id=request.user.id).exists()

        return False