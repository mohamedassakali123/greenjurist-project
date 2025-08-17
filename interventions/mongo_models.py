# ============================================================================
# MODÈLES MONGODB POUR GREENJURIST PROJECT
# ============================================================================
# Ce fichier contient les modèles MongoDB utilisant mongoengine
# Ces modèles sont séparés des modèles Django PostgreSQL pour une meilleure organisation

from mongoengine import Document, StringField, IntField, DateTimeField, BooleanField, ListField, ReferenceField, EmbeddedDocumentField, EmbeddedDocument
from datetime import datetime
import os

# ============================================================================
# MODÈLE POUR LES DOCUMENTS PDF
# ============================================================================
class DocumentPDF(Document):
    """
    Modèle MongoDB pour stocker les informations sur les documents PDF
    Utilise mongoengine pour une meilleure intégration avec Django
    """
    
    # Champs de base
    title = StringField(required=True, max_length=200, help_text="Titre du document PDF")
    filename = StringField(required=True, max_length=255, help_text="Nom du fichier PDF")
    file_path = StringField(required=True, help_text="Chemin vers le fichier PDF")
    file_size = IntField(required=True, help_text="Taille du fichier en bytes")
    mime_type = StringField(default="application/pdf", help_text="Type MIME du fichier")
    
    # Métadonnées
    description = StringField(max_length=1000, help_text="Description du document")
    tags = ListField(StringField(), default=list, help_text="Tags pour catégoriser le document")
    
    # Timestamps
    created_at = DateTimeField(default=datetime.utcnow, help_text="Date de création")
    updated_at = DateTimeField(default=datetime.utcnow, help_text="Date de dernière modification")
    
    # Relations et permissions
    created_by = StringField(required=True, help_text="ID de l'utilisateur qui a créé le document")
    is_public = BooleanField(default=True, help_text="Si le document est public ou privé")
    
    # Métadonnées supplémentaires
    file_hash = StringField(help_text="Hash du fichier pour vérification d'intégrité")
    version = StringField(default="1.0", help_text="Version du document")
    
    # Configuration de la collection
    meta = {
        'collection': 'document_pdfs',
        'indexes': [
            'title',
            'created_at',
            'created_by',
            'tags',
            ('title', 'created_at'),  # Index composé
        ],
        'ordering': ['-created_at']
    }
    
    def __str__(self):
        return f"{self.title} ({self.filename})"
    
    def save(self, *args, **kwargs):
        """Override save pour mettre à jour updated_at automatiquement"""
        self.updated_at = datetime.utcnow()
        return super().save(*args, **kwargs)
    
    @property
    def file_size_mb(self):
        """Retourne la taille du fichier en MB"""
        return round(self.file_size / (1024 * 1024), 2)
    
    @property
    def exists(self):
        """Vérifie si le fichier physique existe"""
        return os.path.exists(self.file_path)

# ============================================================================
# MODÈLE POUR LES MÉTADONNÉES DE FICHIERS
# ============================================================================
class FileMetadata(Document):
    """
    Modèle MongoDB pour stocker les métadonnées de tous types de fichiers
    Plus générique que DocumentPDF, pour tous les types de fichiers
    """
    
    # Informations de base
    original_filename = StringField(required=True, max_length=255, help_text="Nom original du fichier")
    stored_filename = StringField(required=True, max_length=255, help_text="Nom du fichier stocké")
    file_path = StringField(required=True, help_text="Chemin vers le fichier")
    file_size = IntField(required=True, help_text="Taille du fichier en bytes")
    mime_type = StringField(required=True, help_text="Type MIME du fichier")
    
    # Sécurité et intégrité
    file_hash = StringField(help_text="Hash du fichier pour vérification d'intégrité")
    
    # Timestamps
    created_at = DateTimeField(default=datetime.utcnow, help_text="Date de création")
    
    # Relations
    uploaded_by = StringField(required=True, help_text="ID de l'utilisateur qui a uploadé le fichier")
    related_demande_id = IntField(help_text="ID de la demande liée (optionnel)")
    
    # Métadonnées supplémentaires
    description = StringField(max_length=500, help_text="Description du fichier")
    tags = ListField(StringField(), default=list, help_text="Tags pour catégoriser le fichier")
    
    # Configuration de la collection
    meta = {
        'collection': 'file_metadata',
        'indexes': [
            'original_filename',
            'created_at',
            'uploaded_by',
            'related_demande_id',
            'mime_type',
        ],
        'ordering': ['-created_at']
    }
    
    def __str__(self):
        return f"{self.original_filename} ({self.mime_type})"
    
    @property
    def file_size_mb(self):
        """Retourne la taille du fichier en MB"""
        return round(self.file_size / (1024 * 1024), 2)
    
    @property
    def exists(self):
        """Vérifie si le fichier physique existe"""
        return os.path.exists(self.file_path)

# ============================================================================
# MODÈLE POUR LES LOGS D'ACTIVITÉ
# ============================================================================
class ActivityLog(Document):
    """
    Modèle MongoDB pour stocker les logs d'activité des utilisateurs
    Permet de tracer toutes les actions importantes dans l'application
    """
    
    # Informations de base
    action = StringField(required=True, max_length=100, help_text="Action effectuée")
    timestamp = DateTimeField(default=datetime.utcnow, help_text="Timestamp de l'action")
    user_id = StringField(required=True, help_text="ID de l'utilisateur")
    
    # Détails de l'action
    details = StringField(help_text="Détails de l'action (JSON string)")
    
    # Informations de session
    ip_address = StringField(help_text="Adresse IP de l'utilisateur")
    user_agent = StringField(help_text="User agent du navigateur")
    session_id = StringField(help_text="ID de session Django")
    
    # Niveau de log
    level = StringField(choices=['INFO', 'WARNING', 'ERROR', 'CRITICAL'], default='INFO')
    
    # Configuration de la collection
    meta = {
        'collection': 'activity_logs',
        'indexes': [
            'timestamp',
            'user_id',
            'action',
            'level',
            ('user_id', 'timestamp'),  # Index composé
        ],
        'ordering': ['-timestamp']
    }
    
    def __str__(self):
        return f"{self.action} par {self.user_id} à {self.timestamp}"

# ============================================================================
# FONCTIONS UTILITAIRES POUR MONGODB
# ============================================================================

def log_activity(action, user_id, details=None, ip_address=None, user_agent=None, level='INFO'):
    """
    Fonction utilitaire pour créer un log d'activité
    
    Args:
        action (str): Action effectuée
        user_id (str): ID de l'utilisateur
        details (dict, optional): Détails de l'action
        ip_address (str, optional): Adresse IP
        user_agent (str, optional): User agent
        level (str): Niveau de log (INFO, WARNING, ERROR, CRITICAL)
    """
    try:
        import json
        details_json = json.dumps(details) if details else None
        
        ActivityLog(
            action=action,
            user_id=user_id,
            details=details_json,
            ip_address=ip_address,
            user_agent=user_agent,
            level=level
        ).save()
    except Exception as e:
        # En cas d'erreur, on ne fait pas échouer l'application
        print(f"Erreur lors de la création du log d'activité: {e}")

def get_user_activity_logs(user_id, limit=50):
    """
    Récupère les logs d'activité d'un utilisateur
    
    Args:
        user_id (str): ID de l'utilisateur
        limit (int): Nombre maximum de logs à retourner
    
    Returns:
        QuerySet: Logs d'activité de l'utilisateur
    """
    return ActivityLog.objects.filter(user_id=user_id).limit(limit)

def get_recent_activity_logs(limit=100):
    """
    Récupère les logs d'activité récents
    
    Args:
        limit (int): Nombre maximum de logs à retourner
    
    Returns:
        QuerySet: Logs d'activité récents
    """
    return ActivityLog.objects.all().limit(limit)

