from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.contrib import messages
from django.db.models import Q, Count
from django.http import JsonResponse, HttpResponseForbidden, Http404, HttpResponse
from django.core.paginator import Paginator
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from .models import User, Demande, Commune, Theme, PieceJointe
from .forms import (
    DemandeForm, DemandeCreationForm, DemandeResponseForm, 
    PieceJointeForm, UserForm, CustomUserCreationForm, CommuneForm, ThemeForm
)

# ============================================================================
# IMPORT DES VUES MONGODB
# ============================================================================
# Import des vues MongoDB pour l'intégration avec la base NoSQL
try:
    from .mongo_views import (
        mongo_dashboard, mongo_demande_upload, mongo_demandes_liste,
        mongo_document_detail, mongo_api_documents, mongo_api_logs
    )
    MONGODB_VIEWS_AVAILABLE = True
except ImportError:
    MONGODB_VIEWS_AVAILABLE = False
    print("⚠️  Vues MongoDB non disponibles - l'intégration MongoDB sera désactivée")


# ============================================================================
# VUES PRINCIPALES
# ============================================================================

def home(request):
    """Page d'accueil"""
    if request.user.is_authenticated:
        return redirect_to_dashboard(request.user)
    
    # Statistiques pour la page d'accueil
    stats = {
        'total_demandes': Demande.objects.count(),
        'demandes_en_cours': Demande.objects.filter(status='in_review').count(),
        'demandes_traitees': Demande.objects.filter(status='completed').count(),
        'total_communes': Commune.objects.count(),
    }
    
    # Dernières demandes pour les activités récentes
    dernieres_demandes = Demande.objects.select_related('commune', 'theme', 'created_by')[:5]
    
    return render(request, 'interventions/home_modern.html', {
        'stats': stats,
        'dernieres_demandes': dernieres_demandes,
    })


def redirect_to_dashboard(user):
    """Rediriger vers le dashboard approprié selon le rôle"""
    role_dashboard_mapping = {
        'admin': 'dashboard_admin',
        'jurist': 'dashboard_juriste', 
        'mayor': 'dashboard_maire',
        'secretary': 'dashboard_secretaire',
    }
    
    dashboard_name = role_dashboard_mapping.get(user.role, 'dashboard_juriste')  # Default fallback
    return redirect(dashboard_name)


class CustomLoginView(LoginView):
    """Vue de connexion personnalisée avec redirection selon le rôle"""
    template_name = 'registration/login.html'
    redirect_authenticated_user = True

    def get_success_url(self):
        """Rediriger vers le dashboard selon le rôle de l'utilisateur"""
        user = self.request.user
        role_urls = {
            'admin': reverse_lazy('dashboard_admin'),
            'jurist': reverse_lazy('dashboard_juriste'),
            'mayor': reverse_lazy('dashboard_maire'),
            'secretary': reverse_lazy('dashboard_secretaire'),
        }
        return str(role_urls.get(user.role, reverse_lazy('dashboard_juriste')))


# ============================================================================
# DASHBOARDS PAR RÔLE
# ============================================================================

def check_user_role(user, required_role):
    """Vérifier le rôle de l'utilisateur et rediriger si nécessaire"""
    if user.role != required_role:
        return redirect_to_dashboard(user)
    return None


@login_required
def dashboard_admin(request):
    """Dashboard pour administrateurs"""
    role_check = check_user_role(request.user, 'admin')
    if role_check:
        return role_check
    
    # Statistiques générales
    stats = {
        'total_demandes': Demande.objects.count(),
        'demandes_en_attente': Demande.objects.filter(status='submitted').count(),
        'demandes_en_cours': Demande.objects.filter(status='in_review').count(),
        'demandes_traitees': Demande.objects.filter(status='completed').count(),
        'total_users': User.objects.count(),
        'total_communes': Commune.objects.count(),
    }
    
    # Dernières demandes
    dernieres_demandes = Demande.objects.select_related('commune', 'theme', 'created_by')[:5]
    
    return render(request, 'interventions/dashboard_admin_modern.html', {
        'stats': stats,
        'dernieres_demandes': dernieres_demandes,
        'show_welcome_header': True,
    })


@login_required
def dashboard_juriste(request):
    """Dashboard pour juristes"""
    role_check = check_user_role(request.user, 'jurist')
    if role_check:
        return role_check
    
    # Demandes assignées à ce juriste
    demandes_assignees = Demande.objects.filter(
        assigned_to=request.user
    ).select_related('commune', 'theme', 'created_by')
    
    # Demandes en attente de traitement
    demandes_en_attente = Demande.objects.filter(
        status='submitted'
    ).select_related('commune', 'theme', 'created_by')[:10]
    
    # Statistiques du juriste
    total_demandes = Demande.objects.filter(
        Q(status__in=['submitted', 'in_review', 'completed']) |
        Q(assigned_to=request.user)
    ).count()
    
    demandes_ce_mois = Demande.objects.filter(
        Q(status='completed') &
        Q(updated_at__month=timezone.now().month) &
        Q(updated_at__year=timezone.now().year)
    ).count()
    
    # Calculer le pourcentage de satisfaction (simulation basée sur les demandes complétées)
    total_completees = Demande.objects.filter(status='completed').count()
    total_traitees = Demande.objects.filter(status__in=['completed', 'in_review']).count()
    satisfaction = round((total_completees / max(total_traitees, 1)) * 100) if total_traitees > 0 else 0
    
    stats = {
        'total_demandes': total_demandes,
        'en_attente': demandes_en_attente.count(),
        'terminees': demandes_ce_mois,
        'satisfaction': satisfaction,
        'assignees': demandes_assignees.count(),
        'en_cours': demandes_assignees.filter(status='in_review').count(),
        'completees': demandes_assignees.filter(status='completed').count(),
    }
    
    # Demandes récentes pour le dashboard (inclure toutes les demandes visibles par le juriste)
    demandes_recentes = Demande.objects.filter(
        Q(status__in=['submitted', 'in_review', 'completed']) |
        Q(assigned_to=request.user)
    ).select_related('commune', 'theme', 'created_by').order_by('-created_at')[:5]
    
    return render(request, 'interventions/dashboard_juriste_modern.html', {
        'demandes_assignees': demandes_assignees,
        'demandes_en_attente': demandes_en_attente,
        'demandes_recentes': demandes_recentes,
        'stats': stats,
        'show_welcome_header': True,
    })


@login_required
def dashboard_maire(request):
    """Dashboard pour maires"""
    role_check = check_user_role(request.user, 'mayor')
    if role_check:
        return role_check
    
    # Demandes de la commune du maire
    demandes_commune = Demande.objects.filter(
        commune=request.user.commune
    ).select_related('theme', 'created_by') if request.user.commune else Demande.objects.none()
    
    stats = {
        'total_demandes': demandes_commune.count(),
        'en_attente': demandes_commune.filter(status='submitted').count(),
        'terminees': demandes_commune.filter(status='completed').count(),
        'satisfaction': 92,  # Valeur par défaut
    }
    
    # Demandes récentes (pour correspondre au template)
    demandes_recentes = demandes_commune.order_by('-created_at')[:5]
    
    return render(request, 'interventions/dashboard_maire_modern.html', {
        'demandes_commune': demandes_commune,
        'demandes_recentes': demandes_recentes,
        'stats': stats,
        'show_welcome_header': True,
    })


@login_required
def dashboard_secretaire(request):
    """Dashboard pour secrétaires"""
    role_check = check_user_role(request.user, 'secretary')
    if role_check:
        return role_check
    
    # Demandes de la commune du secrétaire
    demandes_commune = Demande.objects.filter(
        commune=request.user.commune
    ).select_related('theme', 'created_by') if request.user.commune else Demande.objects.none()
    
    stats = {
        'total_demandes': demandes_commune.count(),
        'en_attente': demandes_commune.filter(status='submitted').count(),
        'terminees': demandes_commune.filter(status='completed').count(),
        'satisfaction': 92,  # Valeur par défaut
    }
    
    # Demandes récentes (pour correspondre au template)
    demandes_recentes = demandes_commune.order_by('-created_at')[:5]
    
    return render(request, 'interventions/dashboard_secretaire_modern.html', {
        'demandes_commune': demandes_commune,
        'demandes_recentes': demandes_recentes,
        'stats': stats,
        'show_welcome_header': True,
    })


# ============================================================================
# GESTION DES DEMANDES
# ============================================================================

@login_required
def liste_demandes(request):
    """Liste des demandes avec filtres"""
    demandes = Demande.objects.select_related('commune', 'theme', 'created_by', 'assigned_to')
    
    # Filtrer selon le rôle de l'utilisateur
    if request.user.role == 'mayor' or request.user.role == 'secretary':
        # Les maires et secrétaires ne voient que les demandes de leur commune
        if request.user.commune:
            demandes = demandes.filter(commune=request.user.commune)
            print(f"🔍 Filtrage pour {request.user.get_full_name()} : demandes de la commune {request.user.commune.name}")
        else:
            demandes = demandes.none()
            print(f"⚠️  {request.user.get_full_name()} n'a pas de commune assignée")
    elif request.user.role == 'jurist':
        # Les juristes voient toutes les demandes soumises + leurs assignations
        demandes = demandes.filter(
            Q(status__in=['submitted', 'in_review', 'completed']) |
            Q(assigned_to=request.user)
        )
        print(f"🔍 Filtrage pour juriste {request.user.get_full_name()} : demandes soumises + assignées")
    elif request.user.role == 'admin':
        # Les admins voient tout
        print(f"🔍 Admin {request.user.get_full_name()} : accès à toutes les demandes")
    else:
        # Rôle non reconnu, pas d'accès
        demandes = demandes.none()
        print(f"⚠️  Rôle non reconnu pour {request.user.get_full_name()}")
    
    # Filtres
    status_filter = request.GET.get('status')
    commune_filter = request.GET.get('commune')
    theme_filter = request.GET.get('theme')
    search = request.GET.get('search')
    
    if status_filter:
        demandes = demandes.filter(status=status_filter)
    
    if commune_filter:
        demandes = demandes.filter(commune_id=commune_filter)
    
    if theme_filter:
        demandes = demandes.filter(theme_id=theme_filter)
    
    if search:
        demandes = demandes.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search)
        )
    
    # Pagination
    paginator = Paginator(demandes, 10)
    page_number = request.GET.get('page')
    demandes_page = paginator.get_page(page_number)
    
    # Options pour les filtres
    communes = Commune.objects.all()
    themes = Theme.objects.filter(is_active=True)
    
    # Statistiques pour la page
    stats = {
        'en_attente': demandes.filter(status='submitted').count(),
        'en_cours': demandes.filter(status='in_review').count(),
        'terminees': demandes.filter(status='completed').count(),
    }
    
    return render(request, 'interventions/liste_demandes_modern.html', {
        'demandes': demandes_page,
        'communes': communes,
        'themes': themes,
        'status_choices': Demande.Status.choices,
        'stats': stats,
        'current_filters': {
            'status': status_filter,
            'commune': commune_filter,
            'theme': theme_filter,
            'search': search,
        }
    })


@login_required
def detail_demande(request, demande_id):
    """Détail d'une demande"""
    demande = get_object_or_404(
        Demande.objects.select_related('commune', 'theme', 'created_by', 'assigned_to'),
        id=demande_id
    )
    
    # Vérifier les permissions
    if not _can_view_demande(request.user, demande):
        return HttpResponseForbidden("Accès non autorisé")
    
    # Pièces jointes
    pieces_jointes = demande.pieces_jointes.all()
    
    return render(request, 'interventions/detail_demande_modern.html', {
        'demande': demande,
        'pieces_jointes': pieces_jointes,
        'can_edit': demande.can_be_edited_by(request.user),
        'can_respond': demande.can_be_responded_by(request.user),
    })


@login_required
def creer_demande(request):
    """Créer une nouvelle demande"""
    if request.user.role not in ['mayor', 'secretary', 'admin']:
        return HttpResponseForbidden("Vous n'avez pas le droit de créer des demandes")
    
    if request.method == 'POST':
        form = DemandeForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            # L'utilisateur est déjà passé au formulaire dans __init__
            demande = form.save()
            
            # Message selon l'action
            action = form.cleaned_data.get('action', 'submit')
            if action == 'submit':
                messages.success(request, "Demande soumise avec succès. Elle sera traitée par nos juristes.")
            else:
                messages.success(request, "Demande sauvegardée en brouillon.")
            
            return redirect('detail_demande', demande_id=demande.id)
    else:
        form = DemandeForm(user=request.user)
    
    return render(request, 'interventions/creer_demande_modern.html', {
        'form': form,
    })


@login_required
def modifier_demande(request, demande_id):
    """Modifier une demande existante"""
    demande = get_object_or_404(Demande, id=demande_id)
    
    if not demande.can_be_edited_by(request.user):
        return HttpResponseForbidden("Vous n'avez pas le droit de modifier cette demande")
    
    if request.method == 'POST':
        form = DemandeForm(request.POST, request.FILES, instance=demande, user=request.user)
        if form.is_valid():
            form.save()
            
            # Gérer les nouvelles pièces jointes
            files = request.FILES.getlist('pieces_jointes')
            for file in files:
                PieceJointe.objects.create(
                    demande=demande,
                    file=file,
                    original_filename=file.name,
                    uploaded_by=request.user
                )
            
            messages.success(request, "Demande modifiée avec succès.")
            return redirect('detail_demande', demande_id=demande.id)
    else:
        form = DemandeForm(instance=demande, user=request.user)
    
    # Récupérer les pièces jointes existantes
    pieces_jointes = demande.pieces_jointes.all()
    
    return render(request, 'interventions/creer_demande_modern.html', {
        'form': form,
        'demande': demande,
        'pieces_jointes': pieces_jointes,
        'is_edit': True,
    })


@login_required
def repondre_demande(request, demande_id):
    """Répondre à une demande (juristes/admins)"""
    demande = get_object_or_404(Demande, id=demande_id)
    
    if not demande.can_be_responded_by(request.user):
        return HttpResponseForbidden("Vous n'avez pas le droit de répondre à cette demande")
    
    if request.method == 'POST':
        form = DemandeResponseForm(request.POST, instance=demande)
        if form.is_valid():
            response = form.save(commit=False)
            if response.response and response.status == 'completed':
                response.response_date = timezone.now()
            response.save()
            messages.success(request, "Réponse enregistrée avec succès.")
            return redirect('detail_demande', demande_id=demande.id)
    else:
        form = DemandeResponseForm(instance=demande)
    
    # Récupérer les pièces jointes
    pieces_jointes = demande.pieces_jointes.all()
    
    return render(request, 'interventions/repondre_demande.html', {
        'form': form,
        'demande': demande,
        'pieces_jointes': pieces_jointes,
    })


@login_required
def archiver_demande(request, demande_id):
    """Archiver une demande (admins/juristes)"""
    demande = get_object_or_404(Demande, id=demande_id)
    
    # Vérifier les permissions
    if request.user.role not in ['admin', 'jurist']:
        return HttpResponseForbidden("Vous n'avez pas le droit d'archiver cette demande")
    
    if request.method == 'POST':
        demande.status = 'archived'
        demande.save()
        messages.success(request, "Demande archivée avec succès.")
        return redirect('liste_demandes')
    
    return render(request, 'interventions/archiver_demande.html', {
        'demande': demande,
    })


# ============================================================================
# GESTION DES PIÈCES JOINTES
# ============================================================================

@login_required
@require_http_methods(["POST"])
def upload_piece_jointe(request, demande_id):
    """Upload d'une pièce jointe"""
    demande = get_object_or_404(Demande, id=demande_id)
    
    if not demande.can_be_edited_by(request.user):
        return HttpResponseForbidden("Vous n'avez pas le droit de modifier cette demande")
    
    form = PieceJointeForm(request.POST, request.FILES)
    if form.is_valid():
        piece_jointe = form.save(commit=False)
        piece_jointe.demande = demande
        piece_jointe.save()
        
        return JsonResponse({
            'success': True,
            'message': 'Pièce jointe uploadée avec succès',
            'piece_jointe_id': piece_jointe.id
        })
    else:
        return JsonResponse({
            'success': False,
            'errors': form.errors
        })


@login_required
def download_piece_jointe(request, piece_jointe_id):
    """Télécharger une pièce jointe"""
    piece_jointe = get_object_or_404(PieceJointe, id=piece_jointe_id)
    
    # Vérifier les permissions
    if not _can_view_demande(request.user, piece_jointe.demande):
        return HttpResponseForbidden("Accès non autorisé")
    
    # Vérifier si le fichier existe
    if not piece_jointe.file:
        raise Http404("Fichier non disponible")
    
    # Ouvrir et servir le fichier
    try:
        with open(piece_jointe.file.path, 'rb') as f:
            response = HttpResponse(f.read(), content_type='application/octet-stream')
            response['Content-Disposition'] = f'attachment; filename="{piece_jointe.original_filename}"'
            return response
    except FileNotFoundError:
        raise Http404("Fichier non trouvé sur le serveur")
    except Exception as e:
        raise Http404(f"Erreur lors du téléchargement : {str(e)}")


# ============================================================================
# GESTION DES UTILISATEURS (ADMIN UNIQUEMENT)
# ============================================================================

@login_required
def gestion_utilisateurs(request):
    """Gestion des utilisateurs (admin uniquement)"""
    if request.user.role != 'admin':
        return HttpResponseForbidden("Accès réservé aux administrateurs")
    
    users = User.objects.select_related('commune').all()
    communes = Commune.objects.all()
    
    # Statistiques
    stats = {
        'total_users': users.count(),
        'active_users': users.filter(is_active=True).count(),
        'inactive_users': users.filter(is_active=False).count(),
        'total_demandes': Demande.objects.count(),
    }
    
    return render(request, 'interventions/gestion_utilisateurs.html', {
        'users': users,
        'communes': communes,
        'total_users': stats['total_users'],
        'active_users': stats['active_users'],
        'inactive_users': stats['inactive_users'],
        'total_demandes': stats['total_demandes'],
    })


@login_required
def creer_utilisateur(request):
    """Créer un nouvel utilisateur (admin uniquement)"""
    if request.user.role != 'admin':
        return HttpResponseForbidden("Accès réservé aux administrateurs")
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            try:
                # Utiliser une transaction pour garantir l'intégrité
                from django.db import transaction
                with transaction.atomic():
                    user = form.save()
                    # Vérifier que l'utilisateur est bien créé en base
                    user_from_db = User.objects.get(id=user.id)
                    if user_from_db:
                        messages.success(request, f"Utilisateur {user.username} créé avec succès.")
                        return redirect('gestion_utilisateurs')
                    else:
                        messages.error(request, "Erreur lors de la création de l'utilisateur.")
            except Exception as e:
                messages.error(request, f"Erreur lors de la création : {str(e)}")
        else:
            messages.error(request, "Veuillez corriger les erreurs dans le formulaire.")
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'interventions/creer_utilisateur.html', {
        'form': form,
    })


@login_required
def modifier_utilisateur(request, user_id):
    """Modifier un utilisateur (admin uniquement)"""
    if request.user.role != 'admin':
        return HttpResponseForbidden("Accès réservé aux administrateurs")
    
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        form = UserForm(request.POST, instance=user)
        if form.is_valid():
            try:
                # Utiliser une transaction pour garantir l'intégrité
                from django.db import transaction
                with transaction.atomic():
                    # Sauvegarder les anciennes valeurs pour comparaison
                    old_username = user.username
                    old_role = user.role
                    old_is_active = user.is_active
                    
                    # Sauvegarder les modifications
                    updated_user = form.save()
                    
                    # Vérifier que les changements sont persistés
                    user_from_db = User.objects.get(id=user.id)
                    if (user_from_db.username == updated_user.username and 
                        user_from_db.role == updated_user.role and 
                        user_from_db.is_active == updated_user.is_active):
                        
                        # Construire le message de succès
                        changes = []
                        if old_username != updated_user.username:
                            changes.append(f"nom d'utilisateur: {old_username} → {updated_user.username}")
                        if old_role != updated_user.role:
                            changes.append(f"rôle: {dict(User.Role.choices)[old_role]} → {dict(User.Role.choices)[updated_user.role]}")
                        if old_is_active != updated_user.is_active:
                            status = "activé" if updated_user.is_active else "désactivé"
                            changes.append(f"statut: {status}")
                        
                        if changes:
                            messages.success(request, f"Utilisateur modifié avec succès. Changements: {', '.join(changes)}")
                        else:
                            messages.success(request, f"Utilisateur {updated_user.username} modifié avec succès.")
                        
                        return redirect('gestion_utilisateurs')
                    else:
                        messages.error(request, "Erreur lors de la sauvegarde des modifications.")
            except Exception as e:
                messages.error(request, f"Erreur lors de la modification : {str(e)}")
        else:
            messages.error(request, "Veuillez corriger les erreurs dans le formulaire.")
    else:
        form = UserForm(instance=user)
    
    return render(request, 'interventions/modifier_utilisateur.html', {
        'form': form,
        'user': user,
    })


@login_required
@require_http_methods(["POST"])
def toggle_user_status(request, user_id):
    """Activer/désactiver un utilisateur (admin uniquement)"""
    if request.user.role != 'admin':
        return HttpResponseForbidden("Accès réservé aux administrateurs")
    
    user = get_object_or_404(User, id=user_id)
    
    # Empêcher de désactiver son propre compte
    if user == request.user:
        return JsonResponse({
            'success': False,
            'error': 'Vous ne pouvez pas désactiver votre propre compte'
        })
    
    user.is_active = not user.is_active
    user.save()
    
    status = "activé" if user.is_active else "désactivé"
    return JsonResponse({
        'success': True,
        'message': f'Utilisateur {user.username} {status} avec succès',
        'is_active': user.is_active
    })


@login_required
@require_http_methods(["POST"])
def delete_user(request, user_id):
    """Supprimer un utilisateur (admin uniquement)"""
    if request.user.role != 'admin':
        return HttpResponseForbidden("Accès réservé aux administrateurs")
    
    user = get_object_or_404(User, id=user_id)
    
    # Empêcher de supprimer son propre compte
    if user == request.user:
        return JsonResponse({
            'success': False,
            'error': 'Vous ne pouvez pas supprimer votre propre compte'
        })
    
    username = user.username
    user.delete()
    
    return JsonResponse({
        'success': True,
        'message': f'Utilisateur {username} supprimé avec succès'
    })


@login_required
@require_http_methods(["POST"])
def reset_user_password(request, user_id):
    """Réinitialiser le mot de passe d'un utilisateur (admin uniquement)"""
    if request.user.role != 'admin':
        return HttpResponseForbidden("Accès réservé aux administrateurs")
    
    user = get_object_or_404(User, id=user_id)
    
    # Générer un nouveau mot de passe
    import random
    import string
    new_password = ''.join(random.choices(string.ascii_letters + string.digits, k=12))
    
    user.set_password(new_password)
    user.save()
    
    return JsonResponse({
        'success': True,
        'message': f'Mot de passe de {user.username} réinitialisé avec succès',
        'new_password': new_password
    })


@login_required
def get_user_data(request, user_id):
    """Récupérer les données d'un utilisateur pour l'édition AJAX"""
    if request.user.role != 'admin':
        return HttpResponseForbidden("Accès réservé aux administrateurs")
    
    user = get_object_or_404(User, id=user_id)
    
    return JsonResponse({
        'username': user.username,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'role': user.role,
        'commune': user.commune.id if user.commune else None,
        'is_active': user.is_active,
    })


@login_required
@require_http_methods(["POST"])
def create_user_ajax(request):
    """Créer un utilisateur via AJAX"""
    if request.user.role != 'admin':
        return HttpResponseForbidden("Accès réservé aux administrateurs")
    
    form = CustomUserCreationForm(request.POST)
    if form.is_valid():
        try:
            # Utiliser une transaction pour garantir l'intégrité
            from django.db import transaction
            with transaction.atomic():
                user = form.save()
                # Vérifier que l'utilisateur est bien créé en base
                user_from_db = User.objects.get(id=user.id)
                if user_from_db:
                    return JsonResponse({
                        'success': True,
                        'message': f'Utilisateur {user.username} créé avec succès',
                        'user_id': user.id,
                        'username': user.username,
                        'email': user.email,
                        'role': user.get_role_display(),
                        'commune': user.commune.name if user.commune else 'Aucune'
                    })
                else:
                    return JsonResponse({
                        'success': False,
                        'error': 'Erreur lors de la création de l\'utilisateur'
                    })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': f'Erreur lors de la création : {str(e)}'
            })
    else:
        return JsonResponse({
            'success': False,
            'errors': form.errors
        })


@login_required
@require_http_methods(["POST"])
def update_user_ajax(request, user_id):
    """Modifier un utilisateur via AJAX"""
    if request.user.role != 'admin':
        return HttpResponseForbidden("Accès réservé aux administrateurs")
    
    user = get_object_or_404(User, id=user_id)
    form = UserForm(request.POST, instance=user)
    
    if form.is_valid():
        try:
            # Utiliser une transaction pour garantir l'intégrité
            from django.db import transaction
            with transaction.atomic():
                # Sauvegarder les anciennes valeurs pour comparaison
                old_username = user.username
                old_role = user.role
                old_is_active = user.is_active
                
                # Sauvegarder les modifications
                updated_user = form.save()
                
                # Vérifier que les changements sont persistés
                user_from_db = User.objects.get(id=user.id)
                if (user_from_db.username == updated_user.username and 
                    user_from_db.role == updated_user.role and 
                    user_from_db.is_active == updated_user.is_active):
                    
                    # Construire le message de succès
                    changes = []
                    if old_username != updated_user.username:
                        changes.append(f"nom d'utilisateur: {old_username} → {updated_user.username}")
                    if old_role != updated_user.role:
                        changes.append(f"rôle: {dict(User.Role.choices)[old_role]} → {dict(User.Role.choices)[updated_user.role]}")
                    if old_is_active != updated_user.is_active:
                        status = "activé" if updated_user.is_active else "désactivé"
                        changes.append(f"statut: {status}")
                    
                    message = f'Utilisateur {updated_user.username} modifié avec succès'
                    if changes:
                        message += f'. Changements: {", ".join(changes)}'
                    
                    return JsonResponse({
                        'success': True,
                        'message': message,
                        'username': updated_user.username,
                        'email': updated_user.email,
                        'role': updated_user.get_role_display(),
                        'commune': updated_user.commune.name if updated_user.commune else 'Aucune',
                        'is_active': updated_user.is_active
                    })
                else:
                    return JsonResponse({
                        'success': False,
                        'error': 'Erreur lors de la sauvegarde des modifications'
                    })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': f'Erreur lors de la modification : {str(e)}'
            })
    else:
        return JsonResponse({
            'success': False,
            'errors': form.errors
        })


# ============================================================================
# GESTION DES COMMUNES (ADMIN UNIQUEMENT)
# ============================================================================

@login_required
def gestion_communes(request):
    """Gestion des communes (admin uniquement)"""
    if request.user.role != 'admin':
        return HttpResponseForbidden("Accès réservé aux administrateurs")
    
    communes = Commune.objects.annotate(
        nb_demandes=Count('demande')
    ).all()
    
    return render(request, 'interventions/gestion_communes.html', {
        'communes': communes,
    })


@login_required
def creer_commune(request):
    """Créer une nouvelle commune (admin uniquement)"""
    if request.user.role != 'admin':
        return HttpResponseForbidden("Accès réservé aux administrateurs")
    
    if request.method == 'POST':
        form = CommuneForm(request.POST)
        if form.is_valid():
            commune = form.save()
            messages.success(request, f"Commune {commune.name} créée avec succès.")
            return redirect('gestion_communes')
    else:
        form = CommuneForm()
    
    return render(request, 'interventions/creer_commune.html', {
        'form': form,
    })


@login_required
def detail_commune(request, commune_id):
    """Détail d'une commune (admin uniquement)"""
    if request.user.role != 'admin':
        return HttpResponseForbidden("Accès réservé aux administrateurs")
    
    commune = get_object_or_404(Commune, id=commune_id)
    demandes = Demande.objects.filter(commune=commune).select_related('theme', 'created_by')
    utilisateurs = User.objects.filter(commune=commune)
    
    return render(request, 'interventions/detail_commune.html', {
        'commune': commune,
        'demandes': demandes,
        'utilisateurs': utilisateurs,
    })


@login_required
def modifier_commune(request, commune_id):
    """Modifier une commune (admin uniquement)"""
    if request.user.role != 'admin':
        return HttpResponseForbidden("Accès réservé aux administrateurs")
    
    commune = get_object_or_404(Commune, id=commune_id)
    
    if request.method == 'POST':
        form = CommuneForm(request.POST, instance=commune)
        if form.is_valid():
            form.save()
            messages.success(request, f"Commune {commune.name} modifiée avec succès.")
            return redirect('gestion_communes')
    else:
        form = CommuneForm(instance=commune)
    
    return render(request, 'interventions/modifier_commune.html', {
        'form': form,
        'commune': commune,
    })


# ============================================================================
# API POUR AJAX
# ============================================================================

@login_required
def api_statistiques(request):
    """API pour récupérer les statistiques en AJAX"""
    if request.user.role != 'admin':
        return JsonResponse({'error': 'Accès non autorisé'}, status=403)
    
    stats = {
        'total_demandes': Demande.objects.count(),
        'demandes_en_attente': Demande.objects.filter(status='submitted').count(),
        'demandes_en_cours': Demande.objects.filter(status='in_review').count(),
        'demandes_traitees': Demande.objects.filter(status='completed').count(),
        'total_users': User.objects.count(),
        'total_communes': Commune.objects.count(),
    }
    
    return JsonResponse(stats)


# ============================================================================
# FONCTIONS UTILITAIRES
# ============================================================================

def _can_view_demande(user, demande):
    """Vérifier si un utilisateur peut voir une demande"""
    # Les admins peuvent tout voir
    if user.role == 'admin':
        return True
    
    # Les juristes peuvent voir toutes les demandes soumises + leurs assignations
    if user.role == 'jurist':
        return demande.status in ['submitted', 'in_review', 'completed'] or demande.assigned_to == user
    
    # Les maires et secrétaires ne peuvent voir que les demandes de leur commune
    if user.role in ['mayor', 'secretary']:
        return user.commune and demande.commune == user.commune
    
    # Par défaut, pas d'accès
    return False
