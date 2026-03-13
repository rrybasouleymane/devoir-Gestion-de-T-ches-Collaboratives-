from django.contrib import admin
from .models import Projet


@admin.register(Projet)
class ProjetAdmin(admin.ModelAdmin):
    """
    Configuration de l'admin pour les projets
    """
    list_display = ('titre', 'cree_par', 'date_creation', 'nombre_taches')
    list_filter = ('date_creation', 'cree_par')
    search_fields = ('titre', 'description')
    filter_horizontal = ('membres',)
    readonly_fields = ('date_creation', 'date_mise_a_jour')

    fieldsets = (
        (None, {
            'fields': ('titre', 'description', 'cree_par')
        }),
        ('Membres', {
            'fields': ('membres',)
        }),
        ('Dates', {
            'fields': ('date_creation', 'date_mise_a_jour')
        }),
    )