from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    """
    Modèle utilisateur personnalisé avec types Étudiant/Professeur
    """

    class Types(models.TextChoices):
        ETUDIANT = 'ETUDIANT', _('Étudiant')
        PROFESSEUR = 'PROFESSEUR', _('Professeur')

    type_utilisateur = models.CharField(
        max_length=20,
        choices=Types.choices,
        default=Types.ETUDIANT,
        verbose_name=_("Type d'utilisateur")
    )
    avatar = models.ImageField(
        upload_to='avatars/',
        null=True,
        blank=True,
        verbose_name=_("Avatar")
    )
    bio = models.TextField(
        max_length=500,
        blank=True,
        verbose_name=_("Biographie")
    )
    telephone = models.CharField(
        max_length=20,
        blank=True,
        verbose_name=_("Téléphone")
    )
    date_modification = models.DateTimeField(
        auto_now=True,
        verbose_name=_("Date de modification")
    )

    class Meta:
        db_table = 'users'
        verbose_name = _("Utilisateur")
        verbose_name_plural = _("Utilisateurs")

    def __str__(self):
        return f"{self.get_full_name()} ({self.get_type_utilisateur_display()})"

    def get_full_name(self):
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username

    @property
    def est_etudiant(self):
        return self.type_utilisateur == self.Types.ETUDIANT

    @property
    def est_professeur(self):
        return self.type_utilisateur == self.Types.PROFESSEUR