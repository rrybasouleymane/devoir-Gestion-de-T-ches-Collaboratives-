from django.contrib import admin
from .models import Tache


@admin.register(Tache)
class TacheAdmin(admin.ModelAdmin):
    """
    Configuration de l'admin pour les tâches
    """
    list_display = ('titre', 'projet', 'assignee_a', 'statut', 'date_limite', 'est_terminee_dans_les_delais')
    list_filter = ('statut', 'date_limite', 'projet')
    search_fields = ('titre', 'description')
    readonly_fields = ('date_creation', 'date_mise_a_jour', 'date_fin')

    fieldsets = (
        (None, {
            'fields': ('titre', 'description', 'projet')
        }),
        ('Assignation', {
            'fields': ('assignee_a', 'cree_par')
        }),
        ('Statut et dates', {
            'fields': ('statut', 'date_limite', 'date_fin', 'date_creation', 'date_mise_a_jour')
        }),
    )