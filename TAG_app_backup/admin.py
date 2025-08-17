from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from .models import (
    Commune, LegalTheme, CustomUser, InterventionRequest, 
    RequestAttachment, RequestHistory
)


@admin.register(Commune)
class CommuneAdmin(admin.ModelAdmin):
    list_display = ('nom', 'region')
    list_filter = ('region',)
    search_fields = ('nom', 'region')
    ordering = ('nom',)


@admin.register(LegalTheme)
class LegalThemeAdmin(admin.ModelAdmin):
    list_display = ('nom', 'description')
    search_fields = ('nom', 'description')
    ordering = ('nom',)


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'commune', 'is_active')
    list_filter = ('role', 'commune', 'is_active', 'is_staff')
    search_fields = ('username', 'first_name', 'last_name', 'email')
    ordering = ('username',)
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Informations personnelles', {'fields': ('first_name', 'last_name', 'email')}),
        ('Rôle et commune', {'fields': ('role', 'commune')}),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        ('Dates importantes', {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'password1', 'password2', 'first_name', 'last_name', 'email', 'role', 'commune'),
        }),
    )


class RequestAttachmentInline(admin.TabularInline):
    model = RequestAttachment
    extra = 0
    readonly_fields = ('original_name', 'size', 'uploaded_at')
    fields = ('file', 'original_name', 'size', 'uploaded_at')


class RequestHistoryInline(admin.TabularInline):
    model = RequestHistory
    extra = 0
    readonly_fields = ('action', 'performed_by', 'timestamp')
    fields = ('action', 'comment', 'performed_by', 'timestamp')
    
    def has_add_permission(self, request, obj=None):
        return False


@admin.register(InterventionRequest)
class InterventionRequestAdmin(admin.ModelAdmin):
    list_display = ('titre', 'commune', 'theme', 'status', 'priority', 'creator', 'assigned_jurist', 'created_at')
    list_filter = ('status', 'priority', 'theme', 'commune', 'is_urgent', 'is_draft', 'created_at')
    search_fields = ('titre', 'objet', 'description', 'creator__username', 'assigned_jurist__username')
    readonly_fields = ('created_at', 'updated_at')
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('titre', 'objet', 'description', 'theme', 'commune')
        }),
        ('Statut et priorité', {
            'fields': ('status', 'priority', 'is_urgent', 'is_draft')
        }),
        ('Utilisateurs', {
            'fields': ('creator', 'assigned_jurist')
        }),
        ('Dates', {
            'fields': ('deadline', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
        ('Réponse juridique', {
            'fields': ('jurist_response',),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [RequestAttachmentInline, RequestHistoryInline]
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'commune', 'theme', 'creator', 'assigned_jurist'
        )


@admin.register(RequestAttachment)
class RequestAttachmentAdmin(admin.ModelAdmin):
    list_display = ('original_name', 'request', 'size_formatted', 'uploaded_at')
    list_filter = ('uploaded_at',)
    search_fields = ('original_name', 'request__titre')
    readonly_fields = ('original_name', 'size', 'uploaded_at')
    date_hierarchy = 'uploaded_at'
    
    def size_formatted(self, obj):
        if obj.size < 1024:
            return f"{obj.size} B"
        elif obj.size < 1024 * 1024:
            return f"{obj.size / 1024:.1f} KB"
        else:
            return f"{obj.size / (1024 * 1024):.1f} MB"
    size_formatted.short_description = 'Taille'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('request')


@admin.register(RequestHistory)
class RequestHistoryAdmin(admin.ModelAdmin):
    list_display = ('request', 'action', 'performed_by', 'timestamp')
    list_filter = ('action', 'timestamp', 'performed_by__role')
    search_fields = ('request__titre', 'action', 'comment', 'performed_by__username')
    readonly_fields = ('timestamp',)
    date_hierarchy = 'timestamp'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('request', 'performed_by')


# Customize admin site
admin.site.site_header = "TAG Greenland - Administration"
admin.site.site_title = "TAG Greenland"
admin.site.index_title = "Gestion des interventions juridiques"
