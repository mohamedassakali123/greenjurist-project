import os
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import FileExtensionValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from django.utils import timezone

# Role choices for users
ROLE_CHOICES = [
    ('admin', 'Administrateur'),
    ('jurist', 'Juriste'),
    ('mayor', 'Maire'),
    ('secretary', 'Secrétaire'),
]

# Status choices for requests
STATUT_CHOICES = [
    ('EN_ATTENTE', 'En attente'),
    ('EN_COURS', 'En cours'),
    ('TERMINEE', 'Terminée'),
    ('REJETEE', 'Rejetée'),
]

# Priority choices
PRIORITE_CHOICES = [
    ('basse', 'Basse'),
    ('moyenne', 'Moyenne'),
    ('haute', 'Haute'),
]

# Allowed file extensions for uploads
ALLOWED_EXTENSIONS = ['pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png']
MAX_FILE_SIZE = 30 * 1024 * 1024  # 30MB


def validate_file_size(value):
    """Validate file size (max 30MB)"""
    if value.size > MAX_FILE_SIZE:
        raise ValidationError(f'La taille du fichier ne peut pas dépasser {MAX_FILE_SIZE // (1024*1024)}MB.')


def validate_file_extension(value):
    """Validate file extension"""
    ext = os.path.splitext(value.name)[1][1:].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValidationError(f'Type de fichier non autorisé. Extensions autorisées: {", ".join(ALLOWED_EXTENSIONS)}')


class Commune(models.Model):
    """
    Model representing a Greenland municipality
    """
    nom = models.CharField(max_length=100, unique=True, verbose_name='Nom')
    region = models.CharField(max_length=100, verbose_name='Région', default='Non spécifiée')
    
    def __str__(self):
        return self.nom
    
    class Meta:
        verbose_name = 'Commune'
        verbose_name_plural = 'Communes'
        ordering = ['nom']


class LegalTheme(models.Model):
    """
    Model for legal themes/categories
    """
    nom = models.CharField(max_length=100, unique=True, verbose_name='Nom')
    description = models.TextField(blank=True, verbose_name='Description')
    
    def __str__(self):
        return self.nom
    
    class Meta:
        verbose_name = 'Thème juridique'
        verbose_name_plural = 'Thèmes juridiques'
        ordering = ['nom']



class InterventionRequest(models.Model):
    """
    Model for legal intervention requests
    """
    titre = models.CharField(max_length=200, verbose_name='Titre')
    objet = models.CharField(max_length=200, verbose_name='Objet')
    description = models.TextField(verbose_name='Description générale')
    legal_context = models.TextField(verbose_name='Contexte juridique')
    involved_parties = models.TextField(verbose_name='Parties impliquées')
    expected_result = models.TextField(verbose_name='Résultat attendu')
    
    # Relationships
    theme = models.ForeignKey(
        LegalTheme, 
        on_delete=models.CASCADE, 
        verbose_name='Thème juridique'
    )
    commune = models.ForeignKey(
        Commune, 
        on_delete=models.CASCADE, 
        verbose_name='Commune'
    )
    creator = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='requests_created',
        verbose_name='Créateur'
    )
    assigned_jurist = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='requests_assigned',
        verbose_name='Juriste assigné',
        limit_choices_to={'role': 'jurist'}
    )
    
    # Status and priority
    status = models.CharField(
        max_length=20, 
        choices=STATUT_CHOICES, 
        default='EN_ATTENTE',
        verbose_name='Statut'
    )
    priority = models.CharField(
        max_length=20, 
        choices=PRIORITE_CHOICES, 
        default='moyenne',
        verbose_name='Priorité'
    )
    is_urgent = models.BooleanField(default=False, verbose_name='Urgent')
    is_draft = models.BooleanField(default=True, verbose_name='Brouillon')
    
    # Optional fields
    deadline = models.DateField(null=True, blank=True, verbose_name='Échéance')
    jurist_response = models.TextField(blank=True, verbose_name='Réponse du juriste')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Dernière modification')
    
    def __str__(self):
        return f"{self.titre} - {self.commune.nom}"
    
    class Meta:
        verbose_name = 'Demande d\'intervention'
        verbose_name_plural = 'Demandes d\'intervention'
        ordering = ['-created_at']
    
    def add_history(self, user, action, comment=None):
        """Add a history entry for this request"""
        return RequestHistory.objects.create(
            request=self,
            action=action,
            comment=comment,
            performed_by=user
        )
    
    def can_be_modified_by(self, user):
        """Check if user can modify this request"""
        if user.is_admin():
            return True
        if user.is_jurist():
            return True
        if user.is_mayor() and user.commune == self.commune:
            return True
        if user.is_secretary() and user.commune == self.commune:
            return True
        return False
    
    def can_be_responded_by(self, user):
        """Check if user can respond to this request"""
        return user.is_jurist() or user.is_admin()


class RequestAttachment(models.Model):
    """
    Model for file attachments to requests
    """
    request = models.ForeignKey(
        InterventionRequest, 
        on_delete=models.CASCADE, 
        related_name='attachments',
        verbose_name='Demande'
    )
    file = models.FileField(
        upload_to='attachments/%Y/%m/%d/',
        validators=[validate_file_size, validate_file_extension],
        verbose_name='Fichier'
    )
    original_name = models.CharField(max_length=255, verbose_name='Nom original')
    size = models.PositiveIntegerField(verbose_name='Taille (octets)')
    uploaded_at = models.DateTimeField(auto_now_add=True, verbose_name='Date d\'upload')
    
    def __str__(self):
        return self.original_name
    
    class Meta:
        verbose_name = 'Pièce jointe'
        verbose_name_plural = 'Pièces jointes'
        ordering = ['-uploaded_at']
    
    def save(self, *args, **kwargs):
        """Override save to set original_name and size"""
        if not self.original_name and self.file:
            self.original_name = os.path.basename(self.file.name)
        if not self.size and self.file:
            self.size = self.file.size
        super().save(*args, **kwargs)


class RequestHistory(models.Model):
    """
    Model for tracking request history and changes
    """
    request = models.ForeignKey(
        InterventionRequest, 
        on_delete=models.CASCADE, 
        related_name='history',
        verbose_name='Demande'
    )
    action = models.CharField(max_length=100, verbose_name='Action')
    comment = models.TextField(blank=True, null=True, verbose_name='Commentaire')
    performed_by = models.ForeignKey(
        User, 
        on_delete=models.CASCADE,
        verbose_name='Effectué par'
    )
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name='Horodatage')
    
    def __str__(self):
        return f"{self.action} - {self.request.titre}"
    
    class Meta:
        verbose_name = 'Historique de demande'
        verbose_name_plural = 'Historiques de demandes'
        ordering = ['-timestamp']
