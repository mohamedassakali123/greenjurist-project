from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group

class Command(BaseCommand):
    help = 'Crée des utilisateurs de test pour différents rôles'

    def handle(self, *args, **options):
        # Création des groupes si nécessaire
        Group.objects.get_or_create(name='Administrateur')
        Group.objects.get_or_create(name='Juriste')
        Group.objects.get_or_create(name='Maire')
        Group.objects.get_or_create(name='Secrétaire')

        # Administrateur
        admin, created = User.objects.get_or_create(
            username='admin_test',
            defaults={
                'email': 'admin@example.com',
                'is_staff': True,
                'is_superuser': True
            }
        )
        if created:
            admin.set_password('adminpass')
            admin.groups.add(Group.objects.get(name='Administrateur'))
            admin.save()
            self.stdout.write(self.style.SUCCESS('Admin créé'))

        # Juriste
        juriste, created = User.objects.get_or_create(
            username='juriste_test',
            defaults={'email': 'juriste@example.com'}
        )
        if created:
            juriste.set_password('juristepass')
            juriste.groups.add(Group.objects.get(name='Juriste'))
            juriste.save()
            self.stdout.write(self.style.SUCCESS('Juriste créé'))

        # Maire
        maire, created = User.objects.get_or_create(
            username='maire_test',
            defaults={'email': 'maire@example.com'}
        )
        if created:
            maire.set_password('mairepass')
            maire.groups.add(Group.objects.get(name='Maire'))
            maire.save()
            self.stdout.write(self.style.SUCCESS('Maire créé'))

        # Secrétaire
        secretaire, created = User.objects.get_or_create(
            username='secretaire_test',
            defaults={'email': 'secretaire@example.com'}
        )
        if created:
            secretaire.set_password('secretairepass')
            secretaire.groups.add(Group.objects.get(name='Secrétaire'))
            secretaire.save()
            self.stdout.write(self.style.SUCCESS('Secrétaire créé'))
