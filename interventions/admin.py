from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _
from .models import User, Commune, Demande, Theme, PieceJointe

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'commune', 'is_active', 'date_joined')
    list_filter = ('role', 'commune', 'is_active', 'date_joined')
    search_fields = ('username', 'first_name', 'last_name', 'email')
    ordering = ('username',)
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        (_('Personal info'), {'fields': ('first_name', 'last_name', 'email')}),
        (_('Permissions'), {
            'fields': ('role', 'commune', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'role', 'commune'),
        }),
    )

@admin.register(Commune)
class CommuneAdmin(admin.ModelAdmin):
    list_display = ('name', 'code_insee')
    search_fields = ('name', 'code_insee')
    ordering = ('name',)

class PieceJointeInline(admin.TabularInline):
    model = PieceJointe
    extra = 0
    readonly_fields = ('uploaded_at', 'file_size_mb', 'file_extension')
    
    def file_size_mb(self, obj):
        return f"{obj.file_size_mb} MB" if obj.file_size_mb else "0 MB"
    file_size_mb.short_description = _("File size")


@admin.register(Demande)
class DemandeAdmin(admin.ModelAdmin):
    list_display = ('title', 'commune', 'theme', 'created_by', 'status', 'assigned_to', 'created_at')
    list_filter = ('status', 'commune', 'theme', 'assigned_to', 'created_at')
    search_fields = ('title', 'description', 'commune__name', 'theme__name', 'created_by__username')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-created_at',)
    inlines = [PieceJointeInline]
    
    fieldsets = (
        (None, {
            'fields': ('title', 'description', 'commune', 'theme', 'status')
        }),
        (_('Assignment'), {
            'fields': ('created_by', 'assigned_to')
        }),
        (_('Response'), {
            'fields': ('response', 'response_date')
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['mark_in_review', 'mark_completed']
    
    def mark_in_review(self, request, queryset):
        updated = queryset.update(status=Demande.Status.IN_REVIEW)
        self.message_user(request, f'{updated} {_("request(s) marked as in review")}')
    mark_in_review.short_description = _("Mark as in review")
    
    def mark_completed(self, request, queryset):
        updated = queryset.update(status=Demande.Status.COMPLETED)
        self.message_user(request, f'{updated} {_("request(s) marked as completed")}')
    mark_completed.short_description = _("Mark as completed")


@admin.register(Theme)
class ThemeAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'is_active')
    list_filter = ('category', 'is_active')
    search_fields = ('name', 'description')
    ordering = ('category', 'name')
    
    actions = ['activate_themes', 'deactivate_themes']
    
    def activate_themes(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} {_("theme(s) activated")}')
    activate_themes.short_description = _("Activate selected themes")
    
    def deactivate_themes(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} {_("theme(s) deactivated")}')
    deactivate_themes.short_description = _("Deactivate selected themes")


@admin.register(PieceJointe)
class PieceJointeAdmin(admin.ModelAdmin):
    list_display = ('original_filename', 'demande', 'uploaded_by', 'file_size_mb', 'uploaded_at')
    list_filter = ('uploaded_at', 'demande__commune', 'uploaded_by')
    search_fields = ('original_filename', 'description', 'demande__title')
    readonly_fields = ('uploaded_at', 'file_size_mb', 'file_extension')
    ordering = ('-uploaded_at',)
    
    def file_size_mb(self, obj):
        return f"{obj.file_size_mb} MB" if obj.file_size_mb else "0 MB"
    file_size_mb.short_description = _("File size")
