from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from TAG_app.models import CustomUser, Commune


class Command(BaseCommand):
    help = 'Create an emergency admin user for recovery purposes'

    def add_arguments(self, parser):
        parser.add_argument(
            '--username',
            type=str,
            default='emergency_admin',
            help='Username for the emergency admin (default: emergency_admin)'
        )
        parser.add_argument(
            '--password',
            type=str,
            default='test123',
            help='Password for the emergency admin (default: test123)'
        )
        parser.add_argument(
            '--email',
            type=str,
            default='emergency@tag-greenland.com',
            help='Email for the emergency admin'
        )
        parser.add_argument(
            '--reset-existing',
            action='store_true',
            help='Reset password for existing user instead of creating new one'
        )

    def handle(self, *args, **options):
        username = options['username']
        password = options['password']
        email = options['email']
        reset_existing = options['reset_existing']

        try:
            if reset_existing:
                # Reset password for existing user
                try:
                    user = CustomUser.objects.get(username=username)
                    user.set_password(password)
                    user.is_active = True
                    user.is_staff = True
                    user.is_superuser = True
                    user.role = 'admin'
                    user.save()
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'Successfully reset password for user "{username}" to "{password}"'
                        )
                    )
                except CustomUser.DoesNotExist:
                    self.stdout.write(
                        self.style.ERROR(f'User "{username}" does not exist')
                    )
                    return
            else:
                # Create new emergency user
                if CustomUser.objects.filter(username=username).exists():
                    self.stdout.write(
                        self.style.WARNING(
                            f'User "{username}" already exists. Use --reset-existing to reset password.'
                        )
                    )
                    return

                # Get first commune for the user
                commune = Commune.objects.first()
                
                user = CustomUser.objects.create(
                    username=username,
                    email=email,
                    first_name='Emergency',
                    last_name='Admin',
                    role='admin',
                    commune=commune,
                    is_active=True,
                    is_staff=True,
                    is_superuser=True
                )
                user.set_password(password)
                user.save()

                self.stdout.write(
                    self.style.SUCCESS(
                        f'Successfully created emergency admin user "{username}" with password "{password}"'
                    )
                )

            # Test password hashing
            from django.contrib.auth.hashers import check_password
            if check_password(password, user.password):
                self.stdout.write(
                    self.style.SUCCESS('Password hashing verification: SUCCESS')
                )
            else:
                self.stdout.write(
                    self.style.ERROR('Password hashing verification: FAILED')
                )

        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error creating emergency user: {str(e)}')
            ) 
 