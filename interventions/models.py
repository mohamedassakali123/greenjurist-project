from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import FileExtensionValidator
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
import os

class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = 'admin', _('Administrateur')
        JURIST = 'jurist', _('Juriste')
        MAYOR = 'mayor', _('Maire')
        SECRETARY = 'secretary', _('Secrétaire')

    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.JURIST,
        verbose_name=_('Rôle')
    )
    commune = models.ForeignKey('Commune', on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"{self.get_full_name()} ({self.role})"

class Commune(models.Model):
    name = models.CharField(max_length=100, verbose_name=_('Nom'))
    code_insee = models.CharField(max_length=5, unique=True, verbose_name=_('Code INSEE'))

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = _('Commune')
        verbose_name_plural = _('Communes')
        ordering = ['name']


class Theme(models.Model):
    """Modèle pour les thèmes juridiques"""
    
    class Category(models.TextChoices):
        CIVIL = 'civil', _('Droit Civil')
        ADMINISTRATIVE = 'administrative', _('Droit Administratif')
        COMMERCIAL = 'commercial', _('Droit Commercial')
        LABOR = 'labor', _('Droit du Travail')
        ENVIRONMENTAL = 'environmental', _('Droit de l\'Environnement')
        URBAN = 'urban', _('Droit de l\'Urbanisme')
        PUBLIC = 'public', _('Droit Public')
        PROPERTY = 'property', _('Droit de la Propriété')
    
    name = models.CharField(max_length=100, verbose_name=_('Nom du thème'))
    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        verbose_name=_('Catégorie juridique')
    )
    description = models.TextField(blank=True, verbose_name=_('Description'))
    is_active = models.BooleanField(default=True, verbose_name=_('Actif'))
    
    def __str__(self):
        return f"{self.name} ({self.get_category_display()})"
    
    class Meta:
        verbose_name = _('Thème juridique')
        verbose_name_plural = _('Thèmes juridiques')
        ordering = ['category', 'name']


def validate_file_size(value):
    """Valide que le fichier ne dépasse pas 30MB"""
    filesize = value.size
    if filesize > 30 * 1024 * 1024:  # 30MB en bytes
        raise ValidationError(_('La taille du fichier ne peut pas dépasser 30MB.'))


def upload_to_demand(instance, filename):
    """Définit le chemin d'upload pour les pièces jointes"""
    return f'demandes/{instance.demande.id}/pieces_jointes/{filename}'

class Demande(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'draft', _('Brouillon')
        SUBMITTED = 'submitted', _('Soumis')
        IN_REVIEW = 'in_review', _('En examen')
        COMPLETED = 'completed', _('Traité')
        ARCHIVED = 'archived', _('Archivé')

    title = models.CharField(max_length=200, verbose_name=_('Titre'))
    description = models.TextField(verbose_name=_('Description'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.SUBMITTED,
        verbose_name=_('Statut')
    )
    commune = models.ForeignKey(Commune, on_delete=models.CASCADE, verbose_name=_('Commune'))
    theme = models.ForeignKey(
        Theme, 
        on_delete=models.CASCADE, 
        null=True,  # Permettre null temporairement pour la migration
        blank=True,  # Permettre blank dans les forms
        verbose_name=_('Thème juridique'),
        help_text=_('Sélectionnez le thème juridique de cette demande')
    )
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='requests')
    assigned_to = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='assigned_requests',
        limit_choices_to={'role': 'jurist'},
        verbose_name=_('Assigné à')
    )
    response = models.TextField(blank=True, verbose_name=_('Réponse'))
    response_date = models.DateTimeField(null=True, blank=True, verbose_name=_('Date de réponse'))

    class Meta:
        verbose_name = _('Demande')
        verbose_name_plural = _('Demandes')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"
    
    def can_be_edited_by(self, user):
        """Vérifie si l'utilisateur peut éditer cette demande"""
        if user.role == 'admin':
            return True
        if user == self.created_by and self.status in ['draft', 'submitted']:
            return True
        return False
    
    def can_be_responded_by(self, user):
        """Vérifie si l'utilisateur peut répondre à cette demande"""
        return user.role in ['admin', 'jurist']
    
    def save(self, *args, **kwargs):
        """Sauvegarde avec assignation automatique du thème par défaut si nécessaire"""
        if not self.theme_id:
            # Créer ou récupérer le thème par défaut
            default_theme, created = Theme.objects.get_or_create(
                name='Général',
                defaults={
                    'category': 'civil',
                    'description': 'Thème général pour les demandes non catégorisées',
                    'is_active': True
                }
            )
            self.theme = default_theme
        super().save(*args, **kwargs)


class PieceJointe(models.Model):
    """Modèle pour les pièces jointes des demandes"""
    
    demande = models.ForeignKey(
        Demande, 
        on_delete=models.CASCADE, 
        related_name='pieces_jointes',
        verbose_name=_('Demande')
    )
    file = models.FileField(
        upload_to=upload_to_demand,
        validators=[
            FileExtensionValidator(allowed_extensions=['pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png']),
            validate_file_size
        ],
        verbose_name=_('Fichier')
    )
    original_filename = models.CharField(max_length=255, verbose_name=_('Nom du fichier'))
    uploaded_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Date d\'upload'))
    uploaded_by = models.ForeignKey(
        User, 
        on_delete=models.CASCADE,
        verbose_name=_('Uploadé par')
    )
    description = models.CharField(
        max_length=200, 
        blank=True, 
        verbose_name=_('Description')
    )
    
    def save(self, *args, **kwargs):
        """Sauvegarde avec nom original"""
        if self.file and not self.original_filename:
            self.original_filename = self.file.name
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.original_filename} ({self.demande.title})"
    
    @property
    def file_size_mb(self):
        """Retourne la taille du fichier en MB"""
        if self.file:
            return round(self.file.size / (1024 * 1024), 2)
        return 0
    
    @property
    def file_extension(self):
        """Retourne l'extension du fichier"""
        if self.file:
            return os.path.splitext(self.file.name)[1].lower()
        return ''
    
    class Meta:
        verbose_name = _('Pièce jointe')
        verbose_name_plural = _('Pièces jointes')
        ordering = ['-uploaded_at']
