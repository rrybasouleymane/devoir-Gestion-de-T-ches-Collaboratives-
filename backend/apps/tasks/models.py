from django.db import models
from django.conf import settings
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from apps.projects.models import Projet


class Tache(models.Model):
    """
    Modèle représentant une tâche dans un projet
    """

    class Statut(models.TextChoices):
        A_FAIRE = 'A_FAIRE', _('À faire')
        EN_COURS = 'EN_COURS', _('En cours')
        TERMINE = 'TERMINE', _('Terminé')

    titre = models.CharField(max_length=200, verbose_name=_("Titre"))
    description = models.TextField(verbose_name=_("Description"))
    projet = models.ForeignKey(
        Projet,
        on_delete=models.CASCADE,
        related_name='taches',
        verbose_name=_("Projet")
    )
    assignee_a = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='taches_assignees',
        verbose_name=_("Assigné à")
    )
    cree_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='taches_creees',
        verbose_name=_("Créé par")
    )
    statut = models.CharField(
        max_length=20,
        choices=Statut.choices,
        default=Statut.A_FAIRE,
        verbose_name=_("Statut")
    )
    date_limite = models.DateTimeField(verbose_name=_("Date limite"))
    date_fin = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("Date de fin")
    )
    date_creation = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Date de création")
    )
    date_mise_a_jour = models.DateTimeField(
        auto_now=True,
        verbose_name=_("Date de mise à jour")
    )

    class Meta:
        ordering = ['date_limite', '-date_creation']
        verbose_name = _("Tâche")
        verbose_name_plural = _("Tâches")

    def __str__(self):
        return f"{self.titre} - {self.projet.titre}"

    def save(self, *args, **kwargs):
        """Surcharge de save pour gérer la date de fin"""
        if self.statut == self.Statut.TERMINE and not self.date_fin:
            self.date_fin = timezone.now()
        elif self.statut != self.Statut.TERMINE:
            self.date_fin = None
        super().save(*args, **kwargs)

    def est_terminee_dans_les_delais(self):
        """Vérifie si la tâche a été terminée dans les délais"""
        if self.date_fin and self.date_limite:
            return self.date_fin <= self.date_limite
        return False

    @property
    def est_en_retard(self):
        """Vérifie si la tâche est en retard"""
        if self.statut != self.Statut.TERMINE:
            return timezone.now() > self.date_limite
        return False

    @property
    def jours_restants(self):
        """Calcule le nombre de jours restants avant la date limite"""
        if self.statut == self.Statut.TERMINE:
            return 0
        delta = self.date_limite - timezone.now()
        return max(0, delta.days)


class StatistiquesTaches:
    """
    Classe utilitaire pour les statistiques des tâches
    """

    @staticmethod
    def get_statistiques_utilisateur(utilisateur, periode='annee'):
        """
        Calcule les statistiques d'un utilisateur pour une période donnée
        """
        maintenant = timezone.now()

        if periode == 'trimestre':
            date_debut = maintenant - timezone.timedelta(days=90)
        else:  # année
            date_debut = maintenant - timezone.timedelta(days=365)

        taches = Tache.objects.filter(
            assignee_a=utilisateur,
            date_creation__gte=date_debut
        )

        total_taches = taches.count()
        taches_terminees = taches.filter(statut='TERMINE').count()
        terminees_dans_delais = sum(
            1 for tache in taches.filter(statut='TERMINE')
            if tache.est_terminee_dans_les_delais()
        )

        return {
            'total_taches': total_taches,
            'taches_terminees': taches_terminees,
            'taux_achevement': round((taches_terminees / total_taches * 100) if total_taches > 0 else 0, 2),
            'taux_delais_respectes': round(
                (terminees_dans_delais / taches_terminees * 100) if taches_terminees > 0 else 0, 2),
            'taches_en_retard': taches.filter(statut__in=['A_FAIRE', 'EN_COURS'], date_limite__lt=maintenant).count(),
        }

    @staticmethod
    def calculer_prime(utilisateur):
        """
        Calcule la prime d'un professeur basée sur ses performances
        """
        if utilisateur.type_utilisateur != 'PROFESSEUR':
            return 0

        stats_annuelles = StatistiquesTaches.get_statistiques_utilisateur(utilisateur, 'annee')
        taux_achevement = stats_annuelles['taux_achevement']
        taux_delais = stats_annuelles['taux_delais_respectes']

        # La prime est basée sur le taux d'achèvement ET le respect des délais
        taux_effectif = (taux_achevement + taux_delais) / 2

        if taux_effectif >= 100:
            return 100000  # 100k FCFA pour 100%
        elif taux_effectif >= 90:
            return 30000  # 30k FCFA pour 90% ou plus
        return 0