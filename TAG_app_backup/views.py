from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.db.models import Count, Q
from django.utils import timezone
from django.http import HttpResponseForbidden, JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import ListView, DetailView, CreateView, UpdateView, TemplateView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.core.paginator import Paginator
from django.db.models import Sum
import json
import os
from .models import (
    InterventionRequest, Commune, CustomUser, RequestAttachment, 
    RequestHistory, LegalTheme
)
from .forms import (
    RequestForm, JuristResponseForm, UserCreateForm, 
    UserUpdateForm, LoginForm, RequestFilterForm
)


# Mixins for role-based access control
class AdminRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_admin()


class JuristRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_jurist()


class MayorRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_mayor()


class SecretaryRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_secretary()


# Root redirect view
def redirect_user_dashboard(request):
    """
    Root URL redirect based on user authentication and role
    """
    if request.user.is_authenticated:
        user = request.user
        
        if user.is_admin():
            return redirect('TAG_app:dashboard_admin')
        elif user.is_jurist():
            return redirect('TAG_app:dashboard_jurist')
        elif user.is_mayor():
            return redirect('TAG_app:dashboard_mayor')
        elif user.is_secretary():
            return redirect('TAG_app:dashboard_secretary')
        else:
            messages.error(request, 'Rôle utilisateur non reconnu.')
            return redirect('TAG_app:login')
    else:
        return redirect('TAG_app:login')


# Authentication views
def login_view(request):
    """
    Custom login view with improved error handling
    """
    if request.user.is_authenticated:
        return redirect('TAG_app:redirect_user_dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            
            # Debug: Check if user exists
            try:
                user_exists = CustomUser.objects.filter(username=username).exists()
                if not user_exists:
                    messages.error(request, f'Utilisateur "{username}" n\'existe pas.')
                    return render(request, 'TAG_app/login.html', {'form': form})
            except Exception as e:
                messages.error(request, f'Erreur lors de la vérification de l\'utilisateur: {str(e)}')
                return render(request, 'TAG_app/login.html', {'form': form})
            
            # Authenticate user
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                if user.is_active:
                    login(request, user)
                    messages.success(request, f'Bienvenue {user.get_full_name()} !')
                    return redirect('TAG_app:redirect_user_dashboard')
                else:
                    messages.error(request, 'Ce compte utilisateur est désactivé.')
            else:
                messages.error(request, 'Nom d\'utilisateur ou mot de passe incorrect.')
        else:
            messages.error(request, 'Veuillez corriger les erreurs dans le formulaire.')
    else:
        form = LoginForm()
    
    return render(request, 'TAG_app/login.html', {'form': form})


@login_required
def logout_view(request):
    """
    Logout view
    """
    logout(request)
    messages.success(request, 'Vous avez été déconnecté avec succès.')
    return redirect('TAG_app:login')


# Dashboard views
class AdminDashboardView(LoginRequiredMixin, AdminRequiredMixin, TemplateView):
    template_name = 'TAG_app/dashboard_admin.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Global statistics
        context['total_requests'] = InterventionRequest.objects.count()
        context['pending_requests'] = InterventionRequest.objects.filter(status='EN_ATTENTE').count()
        context['in_progress_requests'] = InterventionRequest.objects.filter(status='EN_COURS').count()
        context['completed_requests'] = InterventionRequest.objects.filter(status='TERMINEE').count()
        context['rejected_requests'] = InterventionRequest.objects.filter(status='REJETEE').count()
        
        # User statistics
        context['total_users'] = CustomUser.objects.count()
        context['active_users'] = CustomUser.objects.filter(is_active=True).count()
        context['admin_users'] = CustomUser.objects.filter(role='admin').count()
        context['jurist_users'] = CustomUser.objects.filter(role='jurist').count()
        context['mayor_users'] = CustomUser.objects.filter(role='mayor').count()
        context['secretary_users'] = CustomUser.objects.filter(role='secretary').count()
        
        # Recent requests
        context['recent_requests'] = InterventionRequest.objects.all()[:10]
        
        # Statistics by commune
        context['commune_stats'] = InterventionRequest.objects.values('commune__nom').annotate(
            total=Count('id'),
            pending=Count('id', filter=Q(status='EN_ATTENTE')),
            in_progress=Count('id', filter=Q(status='EN_COURS')),
            completed=Count('id', filter=Q(status='TERMINEE')),
            rejected=Count('id', filter=Q(status='REJETEE'))
        )
        
        return context


class JuristDashboardView(LoginRequiredMixin, JuristRequiredMixin, TemplateView):
    template_name = 'TAG_app/dashboard_jurist.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Assigned requests
        context['assigned_requests'] = InterventionRequest.objects.filter(
            assigned_jurist=user
        ).order_by('-created_at')[:10]
        
        # Statistics
        context['total_assigned'] = InterventionRequest.objects.filter(assigned_jurist=user).count()
        context['pending_assigned'] = InterventionRequest.objects.filter(
            assigned_jurist=user, status='EN_ATTENTE'
        ).count()
        context['in_progress_assigned'] = InterventionRequest.objects.filter(
            assigned_jurist=user, status='EN_COURS'
        ).count()
        context['completed_assigned'] = InterventionRequest.objects.filter(
            assigned_jurist=user, status='TERMINEE'
        ).count()
        
        # Recent requests (all for jurists)
        context['recent_requests'] = InterventionRequest.objects.all().order_by('-created_at')[:10]
        
        return context


class MayorDashboardView(LoginRequiredMixin, MayorRequiredMixin, TemplateView):
    template_name = 'TAG_app/dashboard_mayor.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Commune-specific requests
        if user.commune:
            context['commune_requests'] = InterventionRequest.objects.filter(
                commune=user.commune
            ).order_by('-created_at')[:10]
            
            context['total_commune_requests'] = InterventionRequest.objects.filter(
                commune=user.commune
            ).count()
            context['pending_commune_requests'] = InterventionRequest.objects.filter(
                commune=user.commune, status='EN_ATTENTE'
            ).count()
            context['in_progress_commune_requests'] = InterventionRequest.objects.filter(
                commune=user.commune, status='EN_COURS'
            ).count()
            context['completed_commune_requests'] = InterventionRequest.objects.filter(
                commune=user.commune, status='TERMINEE'
            ).count()
        
        return context


class SecretaryDashboardView(LoginRequiredMixin, SecretaryRequiredMixin, TemplateView):
    template_name = 'TAG_app/dashboard_secretary.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Commune-specific requests
        if user.commune:
            context['commune_requests'] = InterventionRequest.objects.filter(
                commune=user.commune
            ).order_by('-created_at')[:10]
            
            context['total_commune_requests'] = InterventionRequest.objects.filter(
                commune=user.commune
            ).count()
            context['pending_commune_requests'] = InterventionRequest.objects.filter(
                commune=user.commune, status='EN_ATTENTE'
            ).count()
            context['in_progress_commune_requests'] = InterventionRequest.objects.filter(
                commune=user.commune, status='EN_COURS'
            ).count()
            context['completed_commune_requests'] = InterventionRequest.objects.filter(
                commune=user.commune, status='TERMINEE'
            ).count()
        
        return context


# Request views
class RequestListView(LoginRequiredMixin, ListView):
    model = InterventionRequest
    template_name = 'TAG_app/request_list.html'
    context_object_name = 'requests'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = InterventionRequest.objects.select_related('commune', 'theme', 'creator', 'assigned_jurist')
        
        # Apply role-based filtering
        user = self.request.user
        if user.is_mayor() or user.is_secretary():
            if user.commune:
                queryset = queryset.filter(commune=user.commune)
        
        # Apply filters
        form = RequestFilterForm(self.request.GET, user=user)
        if form.is_valid():
            if form.cleaned_data.get('status'):
                queryset = queryset.filter(status=form.cleaned_data['status'])
            if form.cleaned_data.get('commune'):
                queryset = queryset.filter(commune=form.cleaned_data['commune'])
            if form.cleaned_data.get('theme'):
                queryset = queryset.filter(theme=form.cleaned_data['theme'])
            if form.cleaned_data.get('priority'):
                queryset = queryset.filter(priority=form.cleaned_data['priority'])
            if form.cleaned_data.get('is_urgent'):
                queryset = queryset.filter(is_urgent=True)
            if form.cleaned_data.get('is_draft'):
                queryset = queryset.filter(is_draft=True)
        
        return queryset.order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter_form'] = RequestFilterForm(self.request.GET, user=self.request.user)
        return context


class RequestDetailView(LoginRequiredMixin, DetailView):
    model = InterventionRequest
    template_name = 'TAG_app/request_detail.html'
    context_object_name = 'request'
    
    def get_queryset(self):
        queryset = InterventionRequest.objects.select_related(
            'commune', 'theme', 'creator', 'assigned_jurist'
        ).prefetch_related('attachments', 'history__performed_by')
        
        # Apply role-based filtering
        user = self.request.user
        if user.is_mayor() or user.is_secretary():
            if user.commune:
                queryset = queryset.filter(commune=user.commune)
        
        return queryset


class RequestCreateView(LoginRequiredMixin, CreateView):
    model = InterventionRequest
    form_class = RequestForm
    template_name = 'TAG_app/request_form.html'
    success_url = reverse_lazy('TAG_app:request_list')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs
    
    def form_valid(self, form):
        form.instance.creator = self.request.user
        
        # Handle draft vs submit action
        action = self.request.POST.get('action')
        if action == 'draft':
            form.instance.is_draft = True
            form.instance.status = 'EN_ATTENTE'  # Draft status
            success_message = 'Demande enregistrée comme brouillon.'
        else:
            form.instance.is_draft = False
            form.instance.status = 'EN_ATTENTE'  # Submitted status
            success_message = 'Demande soumise avec succès.'
        
        response = super().form_valid(form)
        
        # Handle file uploads
        files = self.request.FILES.getlist('attachments')
        for file in files:
            RequestAttachment.objects.create(
                request=form.instance,
                file=file,
                original_name=file.name,
                size=file.size
            )
        
        # Add history entry
        action_text = 'Brouillon créé' if form.instance.is_draft else 'Demande créée'
        form.instance.add_history(
            self.request.user,
            action_text,
            f'Demande "{form.instance.titre}" - {action_text.lower()}'
        )
        
        messages.success(self.request, success_message)
        return response


class RequestUpdateView(LoginRequiredMixin, UpdateView):
    model = InterventionRequest
    form_class = RequestForm
    template_name = 'TAG_app/request_form.html'
    
    def get_queryset(self):
        queryset = InterventionRequest.objects.all()
        user = self.request.user
        
        # Apply role-based filtering
        if user.is_mayor() or user.is_secretary():
            if user.commune:
                queryset = queryset.filter(commune=user.commune)
        
        return queryset
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs
    
    def form_valid(self, form):
        response = super().form_valid(form)
        
        # Handle file uploads
        files = self.request.FILES.getlist('attachments')
        for file in files:
            RequestAttachment.objects.create(
                request=form.instance,
                file=file,
                original_name=file.name,
                size=file.size
            )
        
        # Add history entry
        form.instance.add_history(
            self.request.user,
            'Demande modifiée',
            f'Demande "{form.instance.titre}" modifiée'
        )
        
        messages.success(self.request, 'Demande modifiée avec succès.')
        return response
    
    def get_success_url(self):
        return reverse_lazy('TAG_app:request_detail', kwargs={'pk': self.object.pk})


class RequestRespondView(LoginRequiredMixin, JuristRequiredMixin, UpdateView):
    model = InterventionRequest
    form_class = JuristResponseForm
    template_name = 'TAG_app/request_respond.html'
    
    def form_valid(self, form):
        response = super().form_valid(form)
        
        # Add history entry
        action = f'Réponse juridique ajoutée - Statut: {form.instance.get_status_display()}'
        form.instance.add_history(
            self.request.user,
            action,
            form.cleaned_data.get('jurist_response')
        )
        
        messages.success(self.request, 'Réponse juridique ajoutée avec succès.')
        return response
    
    def get_success_url(self):
        return reverse_lazy('TAG_app:request_detail', kwargs={'pk': self.object.pk})


# Admin views
class UserManagementView(LoginRequiredMixin, AdminRequiredMixin, ListView):
    model = CustomUser
    template_name = 'TAG_app/admin/user_management.html'
    context_object_name = 'users'
    paginate_by = 20
    
    def get_queryset(self):
        return CustomUser.objects.select_related('commune').order_by('username')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_users'] = CustomUser.objects.count()
        context['active_users'] = CustomUser.objects.filter(is_active=True).count()
        context['admin_users'] = CustomUser.objects.filter(role='admin').count()
        context['jurist_users'] = CustomUser.objects.filter(role='jurist').count()
        context['mayor_users'] = CustomUser.objects.filter(role='mayor').count()
        context['secretary_users'] = CustomUser.objects.filter(role='secretary').count()
        return context


class StatisticsView(LoginRequiredMixin, AdminRequiredMixin, TemplateView):
    template_name = 'TAG_app/admin/statistics.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Request statistics
        context['total_requests'] = InterventionRequest.objects.count()
        context['requests_by_status'] = InterventionRequest.objects.values('status').annotate(
            count=Count('id')
        )
        context['requests_by_priority'] = InterventionRequest.objects.values('priority').annotate(
            count=Count('id')
        )
        context['requests_by_commune'] = InterventionRequest.objects.values('commune__nom').annotate(
            count=Count('id')
        )
        context['requests_by_theme'] = InterventionRequest.objects.values('theme__nom').annotate(
            count=Count('id')
        )
        
        # User statistics
        context['users_by_role'] = CustomUser.objects.values('role').annotate(
            count=Count('id')
        )
        context['users_by_commune'] = CustomUser.objects.values('commune__nom').annotate(
            count=Count('id')
        ).exclude(commune__isnull=True)
        
        return context


# API views for AJAX operations
@require_http_methods(["GET"])
@login_required
def get_user_data(request, user_id):
    """Get user data for editing"""
    if not request.user.is_admin():
        return HttpResponseForbidden("Accès refusé")
    
    user = get_object_or_404(CustomUser, id=user_id)
    data = {
        'id': user.id,
        'username': user.username,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'email': user.email,
        'role': user.role,
        'commune_id': user.commune.id if user.commune else None,
        'is_active': user.is_active,
    }
    return JsonResponse(data)


@require_http_methods(["POST"])
@login_required
def create_or_update_user(request, user_id=None):
    """Create or update user via AJAX"""
    if not request.user.is_admin():
        return HttpResponseForbidden("Accès refusé")
    
    try:
        data = json.loads(request.body)
        
        if user_id:
            # Update existing user
            user = get_object_or_404(CustomUser, id=user_id)
            form = UserUpdateForm(data, instance=user)
        else:
            # Create new user
            form = UserCreateForm(data)
        
        if form.is_valid():
            user = form.save()
            return JsonResponse({
                'success': True,
                'message': 'Utilisateur sauvegardé avec succès.',
                'user_id': user.id
            })
        else:
            return JsonResponse({
                'success': False,
                'errors': form.errors
            }, status=400)
    
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Données invalides.'
        }, status=400)


@require_http_methods(["POST"])
@login_required
def toggle_user_status(request, user_id):
    """Toggle user active status"""
    if not request.user.is_admin():
        return HttpResponseForbidden("Accès refusé")
    
    user = get_object_or_404(CustomUser, id=user_id)
    user.is_active = not user.is_active
    user.save()
    
    return JsonResponse({
        'success': True,
        'is_active': user.is_active,
        'message': f'Utilisateur {"activé" if user.is_active else "désactivé"} avec succès.'
    })


@require_http_methods(["POST"])
@login_required
def delete_user(request, user_id):
    """Delete user"""
    if not request.user.is_admin():
        return HttpResponseForbidden("Accès refusé")
    
    user = get_object_or_404(CustomUser, id=user_id)
    
    # Prevent self-deletion
    if user == request.user:
        return JsonResponse({
            'success': False,
            'message': 'Vous ne pouvez pas supprimer votre propre compte.'
        }, status=400)
    
    user.delete()
    return JsonResponse({
        'success': True,
        'message': 'Utilisateur supprimé avec succès.'
    })


# Utility views
@login_required
def download_attachment(request, attachment_id):
    """Download file attachment"""
    attachment = get_object_or_404(RequestAttachment, id=attachment_id)
    
    # Check permissions
    user = request.user
    if not (user.is_admin() or user.is_jurist() or 
            (user.is_mayor() and user.commune == attachment.request.commune) or
            (user.is_secretary() and user.commune == attachment.request.commune)):
        return HttpResponseForbidden("Accès refusé")
    
    response = HttpResponse(attachment.file, content_type='application/octet-stream')
    response['Content-Disposition'] = f'attachment; filename="{attachment.original_name}"'
    return response
