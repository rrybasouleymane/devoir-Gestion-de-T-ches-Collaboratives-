from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class Projet(models.Model):
    """
    Modèle représentant un projet collaboratif
    """
    titre = models.CharField(max_length=200, verbose_name=_("Titre"))
    description = models.TextField(verbose_name=_("Description"))
    cree_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='projets_crees',
        verbose_name=_("Créé par")
    )
    membres = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='projets',
        verbose_name=_("Membres")
    )
    date_creation = models.DateTimeField(auto_now_add=True, verbose_name=_("Date de création"))
    date_mise_a_jour = models.DateTimeField(auto_now=True, verbose_name=_("Date de mise à jour"))

    class Meta:
        ordering = ['-date_creation']
        verbose_name = _("Projet")
        verbose_name_plural = _("Projets")

    def __str__(self):
        return self.titre

    def nombre_taches(self):
        """Retourne le nombre total de tâches dans le projet"""
        return self.taches.count()

    def nombre_taches_terminees(self):
        """Retourne le nombre de tâches terminées"""
        return self.taches.filter(statut='TERMINE').count()

    def progression(self):
        """Calcule le pourcentage de progression du projet"""
        total = self.nombre_taches()
        if total == 0:
            return 0
        terminees = self.nombre_taches_terminees()
        return int((terminees / total) * 100)