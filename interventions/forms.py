from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from .models import User, Demande, Commune, Theme, PieceJointe

# ============================================================================
# FORMULAIRES POUR LES UTILISATEURS
# ============================================================================

class UserForm(forms.ModelForm):
    """Formulaire pour créer/modifier un utilisateur"""
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        required=False,
        help_text='Laissez vide pour conserver le mot de passe actuel'
    )
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'role', 'commune']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'role': forms.Select(attrs={'class': 'form-select'}),
            'commune': forms.Select(attrs={'class': 'form-select'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Personnalisation des labels
        self.fields['username'].label = 'Nom d\'utilisateur'
        self.fields['email'].label = 'Adresse email'
        self.fields['first_name'].label = 'Prénom'
        self.fields['last_name'].label = 'Nom'
        self.fields['role'].label = 'Rôle'
        self.fields['commune'].label = 'Commune'
    
    def save(self, commit=True):
        user = super().save(commit=False)
        if self.cleaned_data['password']:
            user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
            # Vérifier que l'utilisateur est bien sauvegardé
            from django.db import transaction
            with transaction.atomic():
                user.refresh_from_db()
        return user

class CustomUserCreationForm(UserCreationForm):
    """Formulaire pour créer un nouvel utilisateur"""
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'role', 'commune', 'password1', 'password2')
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'role': forms.Select(attrs={'class': 'form-select'}),
            'commune': forms.Select(attrs={'class': 'form-select'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Personnalisation des labels
        self.fields['username'].label = 'Nom d\'utilisateur'
        self.fields['email'].label = 'Adresse email'
        self.fields['first_name'].label = 'Prénom'
        self.fields['last_name'].label = 'Nom'
        self.fields['role'].label = 'Rôle'
        self.fields['commune'].label = 'Commune'
        
        # Personnalisation des widgets de mot de passe
        self.fields['password1'].widget.attrs.update({'class': 'form-control'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control'})

# ============================================================================
# FORMULAIRES POUR LES DEMANDES
# ============================================================================

class DemandeForm(forms.ModelForm):
    """Formulaire pour créer/modifier une demande"""
    
    # Champ pour l'upload de fichier joint
    fichier_joint = forms.FileField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': '.pdf,.doc,.docx,.jpg,.jpeg,.png'
        }),
        help_text='Formats acceptés : PDF, DOC, DOCX, JPG, PNG (max 10MB)'
    )
    
    # Champ pour choisir l'action (brouillon ou soumettre)
    action = forms.ChoiceField(
        choices=[
            ('draft', 'Sauvegarder en brouillon'),
            ('submit', 'Soumettre la demande')
        ],
        initial='submit',
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        label='Action',
        help_text='Choisissez si vous voulez sauvegarder en brouillon ou soumettre la demande'
    )
    
    class Meta:
        model = Demande
        fields = ['title', 'description', 'commune', 'theme']  # Exclure status car géré par action
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Titre de la demande'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Description détaillée de la demande...'
            }),
            'commune': forms.Select(attrs={'class': 'form-select'}),
            'theme': forms.Select(attrs={'class': 'form-select'}),
        }
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Stocker l'utilisateur pour l'utiliser dans save()
        self.user = user
        
        # Personnalisation des labels
        self.fields['title'].label = 'Titre'
        self.fields['description'].label = 'Description'
        self.fields['commune'].label = 'Commune'
        self.fields['theme'].label = 'Thème juridique'
        self.fields['fichier_joint'].label = 'Pièce jointe'
        
        # Vérifier si le champ status existe avant de définir son label
        if 'status' in self.fields:
            self.fields['status'].label = 'Statut'
        
        # Filtrer les thèmes actifs
        self.fields['theme'].queryset = Theme.objects.filter(is_active=True)
        
        # Si l'utilisateur est lié à une commune, pré-sélectionner
        if user and user.commune:
            self.fields['commune'].initial = user.commune
            # Si l'utilisateur n'est pas admin, limiter à sa commune
            if user.role != 'admin':
                self.fields['commune'].queryset = Commune.objects.filter(id=user.commune.id)
                self.fields['commune'].widget.attrs['readonly'] = True
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        
        # Définir le statut selon l'action choisie
        action = self.cleaned_data.get('action', 'submit')
        if action == 'submit':
            instance.status = 'submitted'  # Soumise pour traitement
        else:
            instance.status = 'draft'  # Brouillon
        
        # Définir created_by si disponible
        if hasattr(self, 'user') and self.user:
            instance.created_by = self.user
        
        if commit:
            instance.save()
            # Gérer l'upload du fichier joint
            if self.cleaned_data.get('fichier_joint'):
                try:
                    PieceJointe.objects.create(
                        demande=instance,
                        file=self.cleaned_data['fichier_joint'],
                        original_filename=self.cleaned_data['fichier_joint'].name,
                        uploaded_by=self.user if hasattr(self, 'user') and self.user else None
                    )
                except Exception as e:
                    # En cas d'erreur lors de la création de la pièce jointe, on continue
                    print(f"Erreur lors de la création de la pièce jointe: {e}")
        return instance


class DemandeCreationForm(DemandeForm):
    """Formulaire pour créer une nouvelle demande"""
    
    class Meta(DemandeForm.Meta):
        fields = ['title', 'description', 'commune', 'theme']  # Pas de statut pour la création
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Le champ status est déjà exclu par Meta.fields, pas besoin de le supprimer manuellement
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        # Définir le statut par défaut lors de la création
        instance.status = 'draft'  # Demande.Status.DRAFT
        if commit:
            instance.save()
        return instance


class DemandeResponseForm(forms.ModelForm):
    """Formulaire pour répondre à une demande (juristes/admins)"""
    
    class Meta:
        model = Demande
        fields = ['response', 'status', 'assigned_to']
        widgets = {
            'response': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 6,
                'placeholder': 'Rédigez votre réponse...'
            }),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'assigned_to': forms.Select(attrs={'class': 'form-select'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Personnalisation des labels
        self.fields['response'].label = 'Réponse'
        self.fields['status'].label = 'Nouveau statut'
        self.fields['assigned_to'].label = 'Assigner à'
        
        # Limiter les utilisateurs assignables aux juristes
        self.fields['assigned_to'].queryset = User.objects.filter(role='jurist')
        self.fields['assigned_to'].empty_label = "Aucune assignation"
        
        # Limiter les statuts disponibles
        status_choices = [
            ('in_review', 'En examen'),
            ('completed', 'Traité'),
            ('archived', 'Archivé'),
        ]
        self.fields['status'].choices = status_choices


class PieceJointeForm(forms.ModelForm):
    """Formulaire pour uploader des pièces jointes"""
    
    class Meta:
        model = PieceJointe
        fields = ['file', 'description']
        widgets = {
            'file': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,.doc,.docx,.jpg,.jpeg,.png'
            }),
            'description': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Description optionnelle du fichier'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Personnalisation des labels et help text
        self.fields['file'].label = 'Fichier'
        self.fields['file'].help_text = 'Formats autorisés: PDF, DOC, DOCX, JPG, JPEG, PNG. Taille max: 30MB'
        self.fields['description'].label = 'Description'


class ThemeForm(forms.ModelForm):
    """Formulaire pour créer/modifier un thème juridique"""
    
    class Meta:
        model = Theme
        fields = ['name', 'category', 'description', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom du thème juridique'
            }),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Description du thème...'
            }),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Personnalisation des labels
        self.fields['name'].label = 'Nom du thème'
        self.fields['category'].label = 'Catégorie juridique'
        self.fields['description'].label = 'Description' 
        self.fields['is_active'].label = 'Thème actif'

# ============================================================================
# FORMULAIRES POUR LES COMMUNES
# ============================================================================

class CommuneForm(forms.ModelForm):
    """Formulaire pour créer/modifier une commune"""
    
    class Meta:
        model = Commune
        fields = ['name', 'code_insee']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom de la commune'
            }),
            'code_insee': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Code INSEE (5 chiffres)'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Personnalisation des labels
        self.fields['name'].label = 'Nom de la commune'
        self.fields['code_insee'].label = 'Code INSEE'
    
    def clean_code_insee(self):
        """Validation du code INSEE"""
        code_insee = self.cleaned_data['code_insee']
        if len(code_insee) != 5 or not code_insee.isdigit():
            raise ValidationError('Le code INSEE doit contenir exactement 5 chiffres.')
        return code_insee 