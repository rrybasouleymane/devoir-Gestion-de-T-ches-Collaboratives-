from django.core.mail import send_mail
from django.utils import timezone
from datetime import timedelta
from .models import Tache


def notifier_taches_proches():

    demain = timezone.now() + timedelta(days=1)

    taches = Tache.objects.filter(
        date_limite__date=demain.date(),
        statut="en_attente"
    )

    for tache in taches:

        etudiant = tache.etudiant

        send_mail(
            subject="Rappel : tâche bientôt à rendre",
            message=f"La tâche '{tache.titre}' doit être rendue avant {tache.date_limite}",
            from_email="admin@plateforme.com",
            recipient_list=[etudiant.email],
            fail_silently=False,
        )