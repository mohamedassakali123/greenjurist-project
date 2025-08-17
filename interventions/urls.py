from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

# ============================================================================
# CONFIGURATION DES URLS POUR L'APPLICATION INTERVENTIONS
# ============================================================================

urlpatterns = [
    # ========================================================================
    # PAGES PRINCIPALES
    # ========================================================================
    path('', views.home, name='home'),
    
    # ========================================================================
    # AUTHENTIFICATION
    # ========================================================================
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    
    # ========================================================================
    # DASHBOARDS PAR RÔLE
    # ========================================================================
    path('dashboard/admin/', views.dashboard_admin, name='dashboard_admin'),
    path('dashboard/juriste/', views.dashboard_juriste, name='dashboard_juriste'),
    path('dashboard/maire/', views.dashboard_maire, name='dashboard_maire'),
    path('dashboard/secretaire/', views.dashboard_secretaire, name='dashboard_secretaire'),
    
    # ========================================================================
    # GESTION DES DEMANDES
    # ========================================================================
    path('demandes/', views.liste_demandes, name='liste_demandes'),
    path('demandes/creer/', views.creer_demande, name='creer_demande'),
    path('demandes/<int:demande_id>/', views.detail_demande, name='detail_demande'),
    path('demandes/<int:demande_id>/modifier/', views.modifier_demande, name='modifier_demande'),
    path('demandes/<int:demande_id>/repondre/', views.repondre_demande, name='repondre_demande'),
    path('demandes/<int:demande_id>/archiver/', views.archiver_demande, name='archiver_demande'),
    
    # ========================================================================
    # GESTION DES PIÈCES JOINTES
    # ========================================================================
    path('demandes/<int:demande_id>/upload/', views.upload_piece_jointe, name='upload_piece_jointe'),
    path('pieces-jointes/<int:piece_jointe_id>/download/', views.download_piece_jointe, name='download_piece_jointe'),
    
    # ========================================================================
    # GESTION DES UTILISATEURS (ADMIN UNIQUEMENT)
    # ========================================================================
    path('admin/utilisateurs/', views.gestion_utilisateurs, name='gestion_utilisateurs'),
    path('admin/utilisateurs/creer/', views.creer_utilisateur, name='creer_utilisateur'),
    path('admin/utilisateurs/<int:user_id>/modifier/', views.modifier_utilisateur, name='modifier_utilisateur'),
    path('admin/utilisateurs/<int:user_id>/toggle-status/', views.toggle_user_status, name='toggle_user_status'),
    path('admin/utilisateurs/<int:user_id>/delete/', views.delete_user, name='delete_user'),
    path('admin/utilisateurs/<int:user_id>/reset-password/', views.reset_user_password, name='reset_user_password'),
    path('admin/utilisateurs/<int:user_id>/get-data/', views.get_user_data, name='get_user_data'),
    path('admin/utilisateurs/create-ajax/', views.create_user_ajax, name='create_user_ajax'),
    path('admin/utilisateurs/<int:user_id>/update-ajax/', views.update_user_ajax, name='update_user_ajax'),
    
    # ========================================================================
    # GESTION DES COMMUNES (ADMIN UNIQUEMENT)
    # ========================================================================
    path('admin/communes/', views.gestion_communes, name='gestion_communes'),
    path('admin/communes/creer/', views.creer_commune, name='creer_commune'),
    path('admin/communes/<int:commune_id>/', views.detail_commune, name='detail_commune'),
    path('admin/communes/<int:commune_id>/modifier/', views.modifier_commune, name='modifier_commune'),
    
    # ========================================================================
    # API POUR AJAX
    # ========================================================================
    path('api/statistiques/', views.api_statistiques, name='api_statistiques'),
    
    # ========================================================================
    # MONGODB - GESTION DES DOCUMENTS PDF ET LOGS
    # ========================================================================
    # Dashboard MongoDB pour tester l'intégration
    path('mongodb/dashboard/', views.mongo_dashboard, name='mongo_dashboard'),
    
    # Upload de documents PDF liés aux demandes
    path('mongodb/upload/', views.mongo_demande_upload, name='mongo_demande_upload'),
    
    # Liste des demandes avec leurs documents PDF
    path('mongodb/demandes/', views.mongo_demandes_liste, name='mongo_demandes_liste'),
    
    # Détail d'un document PDF
    path('mongodb/document/<str:doc_id>/', views.mongo_document_detail, name='mongo_document_detail'),
    
    # ========================================================================
    # API MONGODB - ENDPOINTS JSON
    # ========================================================================
    # API pour récupérer les documents PDF
    path('api/mongodb/documents/', views.mongo_api_documents, name='mongo_api_documents'),
    
    # API pour récupérer les logs d'activité
    path('api/mongodb/logs/', views.mongo_api_logs, name='mongo_api_logs'),
]
