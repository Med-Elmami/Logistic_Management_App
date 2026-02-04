# student_management_app/management/commands/populate_planning.py

from django.core.management.base import BaseCommand
from student_management_app.models import Planning
from django.utils import timezone
from datetime import time

class Command(BaseCommand):
    help = 'Populate Planning table with initial MI2 schedule'

    def handle(self, *args, **kwargs):
        plannings = [
            # Lundi
            {'day': 'Lundi', 'subject': 'Java', 'start_time': time(8, 0), 'end_time': time(10, 0), 'location': 'Salle 101'},
            {'day': 'Lundi', 'subject': 'Analyse numérique', 'start_time': time(10, 0), 'end_time': time(12, 0), 'location': 'Salle 102'},
            {'day': 'Lundi', 'subject': 'Mesure et intégration', 'start_time': time(14, 0), 'end_time': time(16, 0), 'location': 'Salle 103'},

            # Mardi
            {'day': 'Mardi', 'subject': 'Python', 'start_time': time(8, 0), 'end_time': time(10, 0), 'location': 'Salle 104'},
            {'day': 'Mardi', 'subject': 'Calcul différentiel', 'start_time': time(10, 0), 'end_time': time(12, 0), 'location': 'Salle 105'},

            # Mercredi
            {'day': 'Mercredi', 'subject': 'Base de données', 'start_time': time(8, 0), 'end_time': time(10, 0), 'location': 'Salle 106'},
            {'day': 'Mercredi', 'subject': 'Java', 'start_time': time(10, 0), 'end_time': time(12, 0), 'location': 'Salle 101'},

            # Jeudi
            {'day': 'Jeudi', 'subject': 'Python', 'start_time': time(8, 0), 'end_time': time(10, 0), 'location': 'Salle 104'},
            {'day': 'Jeudi', 'subject': 'Analyse numérique', 'start_time': time(10, 0), 'end_time': time(12, 0), 'location': 'Salle 102'},

            # Vendredi
            {'day': 'Vendredi', 'subject': 'Mesure et intégration', 'start_time': time(8, 0), 'end_time': time(10, 0), 'location': 'Salle 103'},
            {'day': 'Vendredi', 'subject': 'Calcul différentiel', 'start_time': time(10, 0), 'end_time': time(12, 0), 'location': 'Salle 105'},

            # Samedi
            {'day': 'Samedi', 'subject': 'Base de données', 'start_time': time(8, 0), 'end_time': time(10, 0), 'location': 'Salle 106'},
            {'day': 'Samedi', 'subject': 'Projet Python', 'start_time': time(10, 0), 'end_time': time(12, 0), 'location': 'Salle 107'},
        ]

        Planning.objects.all().delete()  # Nettoyer la table avant d'ajouter

        for entry in plannings:
            Planning.objects.create(
                day=entry['day'],
                subject=entry['subject'],
                start_time=entry['start_time'],
                end_time=entry['end_time'],
                location=entry['location']
            )
        
        self.stdout.write(self.style.SUCCESS('Planning table successfully populated! 🎓🗓️'))
