from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import (
    CustomUser, InterventionRequest, RequestAttachment, 
    RequestHistory, Commune, LegalTheme, STATUT_CHOICES, PRIORITE_CHOICES
)


class RequestForm(forms.ModelForm):
    """
    Form for creating and editing intervention requests
    """
    attachments = forms.FileField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': '.pdf,.doc,.docx,.jpg,.jpeg,.png'
        }),
        label='Pièces jointes',
        help_text='Formats acceptés: PDF, DOC, DOCX, JPG. Taille max: 30MB par fichier. Vous pouvez sélectionner plusieurs fichiers.'
    )
    
    class Meta:
        model = InterventionRequest
        fields = [
            'titre', 'objet', 'description', 'legal_context', 'involved_parties', 
            'expected_result', 'theme', 'commune', 'priority', 'deadline'
        ]
        widgets = {
            'titre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Entrez le titre de la demande'
            }),
            'objet': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Entrez l\'objet de la demande'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 4,
                'placeholder': 'Décrivez la situation générale...'
            }),
            'legal_context': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 4,
                'placeholder': 'Décrivez le contexte juridique...'
            }),
            'involved_parties': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 3,
                'placeholder': 'Listez les parties impliquées...'
            }),
            'expected_result': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 3,
                'placeholder': 'Décrivez le résultat attendu...'
            }),
            'theme': forms.Select(attrs={'class': 'form-select'}),
            'commune': forms.Select(attrs={'class': 'form-select'}),
            'priority': forms.Select(attrs={'class': 'form-select'}),
            'deadline': forms.DateInput(attrs={
                'class': 'form-control', 
                'type': 'date'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Filter commune choices based on user role
        if user and not user.is_admin():
            if user.commune:
                self.fields['commune'].queryset = Commune.objects.filter(id=user.commune.id)
                self.fields['commune'].initial = user.commune
                self.fields['commune'].widget.attrs['readonly'] = True
    
    def clean_attachments(self):
        """Validate uploaded files"""
        files = self.files.getlist('attachments')
        if files:
            for file in files:
                if file.size > 30 * 1024 * 1024:  # 30MB
                    raise ValidationError(f'Le fichier {file.name} est trop volumineux (max 30MB)')
                
                ext = file.name.split('.')[-1].lower()
                allowed_extensions = ['pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png']
                if ext not in allowed_extensions:
                    raise ValidationError(f'Type de fichier non autorisé pour {file.name}')
        
        return files


class JuristResponseForm(forms.ModelForm):
    """
    Form for jurists to respond to requests
    """
    class Meta:
        model = InterventionRequest
        fields = ['jurist_response', 'status', 'assigned_jurist']
        widgets = {
            'jurist_response': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 6,
                'placeholder': 'Entrez votre réponse juridique ici...'
            }),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'assigned_jurist': forms.Select(attrs={'class': 'form-select'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show jurists in the assigned_jurist field
        self.fields['assigned_jurist'].queryset = CustomUser.objects.filter(role='jurist')
    
    def clean(self):
        cleaned_data = super().clean()
        status = cleaned_data.get('status')
        jurist_response = cleaned_data.get('jurist_response')
        
        if status in ['TERMINEE', 'REJETEE'] and not jurist_response:
            raise ValidationError('Une réponse juridique est requise pour terminer ou rejeter une demande.')
        
        return cleaned_data


class UserCreateForm(UserCreationForm):
    """
    Form for creating new users (admin only)
    """
    class Meta:
        model = CustomUser
        fields = [
            'username', 'first_name', 'last_name', 'email', 
            'role', 'commune', 'is_active'
        ]
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'role': forms.Select(attrs={'class': 'form-select'}),
            'commune': forms.Select(attrs={'class': 'form-select'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make password fields required
        self.fields['password1'].widget.attrs.update({'class': 'form-control'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control'})
    
    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get('role')
        commune = cleaned_data.get('commune')
        
        # Mayors and secretaries must have a commune
        if role in ['mayor', 'secretary'] and not commune:
            raise ValidationError('Les maires et secrétaires doivent être associés à une commune.')
        
        return cleaned_data


class UserUpdateForm(UserChangeForm):
    """
    Form for updating existing users (admin only)
    """
    class Meta:
        model = CustomUser
        fields = [
            'username', 'first_name', 'last_name', 'email', 
            'role', 'commune', 'is_active'
        ]
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'role': forms.Select(attrs={'class': 'form-select'}),
            'commune': forms.Select(attrs={'class': 'form-select'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Remove password field from the form
        if 'password' in self.fields:
            del self.fields['password']
    
    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get('role')
        commune = cleaned_data.get('commune')
        
        # Mayors and secretaries must have a commune
        if role in ['mayor', 'secretary'] and not commune:
            raise ValidationError('Les maires et secrétaires doivent être associés à une commune.')
        
        return cleaned_data


class LoginForm(forms.Form):
    """
    Custom login form
    """
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nom d\'utilisateur'
        }),
        label='Nom d\'utilisateur'
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Mot de passe'
        }),
        label='Mot de passe'
    )


class RequestFilterForm(forms.Form):
    """
    Form for filtering requests
    """
    status = forms.ChoiceField(
        choices=[('', 'Tous les statuts')] + STATUT_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    commune = forms.ModelChoiceField(
        queryset=Commune.objects.all(),
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
        empty_label='Toutes les communes'
    )
    theme = forms.ModelChoiceField(
        queryset=LegalTheme.objects.all(),
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
        empty_label='Tous les thèmes'
    )
    priority = forms.ChoiceField(
        choices=[('', 'Toutes les priorités')] + PRIORITE_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    is_urgent = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label='Urgent uniquement'
    )
    is_draft = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label='Brouillons uniquement'
    )
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Filter commune choices based on user role
        if user and not user.is_admin():
            if user.commune:
                self.fields['commune'].queryset = Commune.objects.filter(id=user.commune.id)
                self.fields['commune'].initial = user.commune
                self.fields['commune'].widget.attrs['readonly'] = True 