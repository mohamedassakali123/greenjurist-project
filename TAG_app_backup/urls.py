from django.urls import path
from . import views

app_name = 'TAG_app'

urlpatterns = [
    # Root URL - redirects based on authentication and role
    path('', views.redirect_user_dashboard, name='redirect_user_dashboard'),
    
    # Authentication
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboards
    path('dashboard/admin/', views.AdminDashboardView.as_view(), name='dashboard_admin'),
    path('dashboard/jurist/', views.JuristDashboardView.as_view(), name='dashboard_jurist'),
    path('dashboard/mayor/', views.MayorDashboardView.as_view(), name='dashboard_mayor'),
    path('dashboard/secretary/', views.SecretaryDashboardView.as_view(), name='dashboard_secretary'),
    
    # Requests management
    path('requests/', views.RequestListView.as_view(), name='request_list'),
    path('requests/new/', views.RequestCreateView.as_view(), name='request_create'),
    path('requests/<int:pk>/', views.RequestDetailView.as_view(), name='request_detail'),
    path('requests/<int:pk>/edit/', views.RequestUpdateView.as_view(), name='request_update'),
    path('requests/<int:pk>/respond/', views.RequestRespondView.as_view(), name='request_respond'),
    
    # File downloads
    path('attachments/<int:attachment_id>/download/', views.download_attachment, name='download_attachment'),
    
    # Admin management
    path('admin/utilisateurs/', views.UserManagementView.as_view(), name='admin_utilisateurs'),
    path('admin/statistiques/', views.StatisticsView.as_view(), name='admin_statistiques'),
    
    # API endpoints for user management
    path('api/users/<int:user_id>/', views.get_user_data, name='get_user_data'),
    path('api/users/', views.create_or_update_user, name='create_user'),
    path('api/users/<int:user_id>/update/', views.create_or_update_user, name='update_user'),
    path('api/users/<int:user_id>/toggle/', views.toggle_user_status, name='toggle_user_status'),
    path('api/users/<int:user_id>/delete/', views.delete_user, name='delete_user'),
] 