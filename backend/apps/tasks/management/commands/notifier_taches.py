from django.core.management.base import BaseCommand
from apps.tasks.utils import notifier_taches_proches


class Command(BaseCommand):

    help = "Envoyer des emails pour les tâches proches de la date limite"

    def handle(self, *args, **kwargs):

        notifier_taches_proches()

        self.stdout.write(
            self.style.SUCCESS("Notifications envoyées avec succès")
        )