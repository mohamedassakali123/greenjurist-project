# ============================================================================
# VUES MONGODB POUR GREENJURIST PROJECT
# ============================================================================
# Ce fichier contient les vues pour tester et utiliser MongoDB
# Ces vues sont séparées des vues Django principales

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
import os
from datetime import datetime

# Import des modèles MongoDB
try:
    from .mongo_models import DocumentPDF, FileMetadata, ActivityLog, log_activity
    MONGODB_AVAILABLE = True
except ImportError:
    MONGODB_AVAILABLE = False
    print("⚠️  MongoDB non disponible - les vues MongoDB seront désactivées")

# ============================================================================
# VUES DE TEST ET DÉMONSTRATION
# ============================================================================

@login_required
def mongo_dashboard(request):
    """
    Dashboard pour tester l'intégration MongoDB
    Affiche les statistiques et les documents PDF stockés
    """
    if not MONGODB_AVAILABLE:
        messages.error(request, "MongoDB n'est pas disponible")
        return redirect('home')
    
    try:
        # Statistiques MongoDB
        total_docs = DocumentPDF.objects.count()
        total_files = FileMetadata.objects.count()
        recent_logs = ActivityLog.objects.all()[:10]
        
        # Documents PDF récents
        recent_docs = DocumentPDF.objects.all()[:5]
        
        context = {
            'total_docs': total_docs,
            'total_files': total_files,
            'recent_logs': recent_logs,
            'recent_docs': recent_docs,
            'mongodb_available': True,
        }
        
        # Log de l'activité
        log_activity(
            action="mongo_dashboard_accessed",
            user_id=str(request.user.id),
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT')
        )
        
        return render(request, 'interventions/mongo_dashboard.html', context)
        
    except Exception as e:
        messages.error(request, f"Erreur MongoDB: {e}")
        return redirect('home')

@login_required
def mongo_demande_upload(request):
    """
    Page pour uploader des documents PDF liés à une demande
    """
    if not MONGODB_AVAILABLE:
        messages.error(request, "MongoDB n'est pas disponible")
        return redirect('home')
    
    if request.method == 'POST':
        try:
            # Récupération des données du formulaire
            title = request.POST.get('title')
            description = request.POST.get('description', '')
            tags = request.POST.get('tags', '').split(',')
            demande_id = request.POST.get('demande_id')
            
            # Gestion du fichier
            if 'pdf_file' in request.FILES:
                pdf_file = request.FILES['pdf_file']
                
                # Vérification du type de fichier
                if not pdf_file.name.lower().endswith('.pdf'):
                    messages.error(request, "Seuls les fichiers PDF sont acceptés")
                    return redirect('mongo_demande_upload')
                
                # Sauvegarde du fichier
                from django.conf import settings
                import uuid
                
                # Génération d'un nom unique
                filename = f"{uuid.uuid4()}_{pdf_file.name}"
                file_path = os.path.join(settings.MEDIA_ROOT, 'documents', filename)
                
                # Création du dossier si nécessaire
                os.makedirs(os.path.dirname(file_path), exist_ok=True)
                
                # Sauvegarde du fichier
                with open(file_path, 'wb+') as destination:
                    for chunk in pdf_file.chunks():
                        destination.write(chunk)
                
                # Création du document PDF dans MongoDB
                doc_pdf = DocumentPDF(
                    title=title,
                    filename=filename,
                    file_path=file_path,
                    file_size=pdf_file.size,
                    description=description,
                    tags=[tag.strip() for tag in tags if tag.strip()],
                    created_by=str(request.user.id),
                    is_public=True
                )
                doc_pdf.save()
                
                # Création des métadonnées de fichier
                file_metadata = FileMetadata(
                    original_filename=pdf_file.name,
                    stored_filename=filename,
                    file_path=file_path,
                    file_size=pdf_file.size,
                    mime_type=pdf_file.content_type,
                    uploaded_by=str(request.user.id),
                    related_demande_id=int(demande_id) if demande_id else None,
                    description=description,
                    tags=[tag.strip() for tag in tags if tag.strip()]
                )
                file_metadata.save()
                
                # Log de l'activité
                log_activity(
                    action="pdf_uploaded",
                    user_id=str(request.user.id),
                    details={
                        'title': title,
                        'filename': filename,
                        'demande_id': demande_id
                    },
                    ip_address=request.META.get('REMOTE_ADDR'),
                    user_agent=request.META.get('HTTP_USER_AGENT')
                )
                
                messages.success(request, f"Document PDF '{title}' uploadé avec succès")
                return redirect('mongo_dashboard')
            else:
                messages.error(request, "Aucun fichier PDF sélectionné")
                
        except Exception as e:
            messages.error(request, f"Erreur lors de l'upload: {e}")
    
    # Récupération des demandes pour le formulaire
    from .models import Demande
    demandes = Demande.objects.all()[:10]
    
    context = {
        'demandes': demandes,
        'mongodb_available': True,
    }
    
    return render(request, 'interventions/mongo_demande_upload.html', context)

# ============================================================================
# API ENDPOINTS POUR MONGODB
# ============================================================================

@csrf_exempt
@require_http_methods(["GET"])
def mongo_api_documents(request):
    """
    API endpoint pour récupérer les documents PDF
    """
    if not MONGODB_AVAILABLE:
        return JsonResponse({'error': 'MongoDB non disponible'}, status=503)
    
    try:
        # Paramètres de pagination
        page = int(request.GET.get('page', 1))
        limit = int(request.GET.get('limit', 10))
        offset = (page - 1) * limit
        
        # Récupération des documents
        documents = DocumentPDF.objects.all()[offset:offset + limit]
        
        # Conversion en JSON
        docs_data = []
        for doc in documents:
            docs_data.append({
                'id': str(doc.id),
                'title': doc.title,
                'filename': doc.filename,
                'file_size_mb': doc.file_size_mb,
                'description': doc.description,
                'tags': doc.tags,
                'created_at': doc.created_at.isoformat(),
                'created_by': doc.created_by,
                'is_public': doc.is_public,
                'exists': doc.exists
            })
        
        return JsonResponse({
            'documents': docs_data,
            'total': DocumentPDF.objects.count(),
            'page': page,
            'limit': limit
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@csrf_exempt
@require_http_methods(["GET"])
def mongo_api_logs(request):
    """
    API endpoint pour récupérer les logs d'activité
    """
    if not MONGODB_AVAILABLE:
        return JsonResponse({'error': 'MongoDB non disponible'}, status=503)
    
    try:
        # Paramètres
        limit = int(request.GET.get('limit', 50))
        user_id = request.GET.get('user_id')
        
        # Récupération des logs
        if user_id:
            logs = ActivityLog.objects.filter(user_id=user_id).limit(limit)
        else:
            logs = ActivityLog.objects.all().limit(limit)
        
        # Conversion en JSON
        logs_data = []
        for log in logs:
            logs_data.append({
                'id': str(log.id),
                'action': log.action,
                'timestamp': log.timestamp.isoformat(),
                'user_id': log.user_id,
                'details': log.details,
                'level': log.level,
                'ip_address': log.ip_address
            })
        
        return JsonResponse({
            'logs': logs_data,
            'total': logs.count()
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

# ============================================================================
# VUES DE GESTION DES DOCUMENTS
# ============================================================================

@login_required
def mongo_demandes_liste(request):
    """
    Liste des demandes avec leurs documents PDF associés
    """
    if not MONGODB_AVAILABLE:
        messages.error(request, "MongoDB n'est pas disponible")
        return redirect('home')
    
    try:
        # Récupération des demandes avec leurs documents PDF
        from .models import Demande
        
        demandes = Demande.objects.all()
        demandes_with_docs = []
        
        for demande in demandes:
            # Récupération des documents PDF liés
            docs = FileMetadata.objects.filter(related_demande_id=demande.id)
            
            demandes_with_docs.append({
                'demande': demande,
                'documents': docs,
                'doc_count': docs.count()
            })
        
        context = {
            'demandes_with_docs': demandes_with_docs,
            'mongodb_available': True,
        }
        
        return render(request, 'interventions/mongo_demandes_liste.html', context)
        
    except Exception as e:
        messages.error(request, f"Erreur: {e}")
        return redirect('home')

@login_required
def mongo_document_detail(request, doc_id):
    """
    Détail d'un document PDF
    """
    if not MONGODB_AVAILABLE:
        messages.error(request, "MongoDB n'est pas disponible")
        return redirect('home')
    
    try:
        # Récupération du document
        doc = DocumentPDF.objects.get(id=doc_id)
        
        # Vérification des permissions
        if not doc.is_public and str(request.user.id) != doc.created_by:
            messages.error(request, "Vous n'avez pas accès à ce document")
            return redirect('mongo_dashboard')
        
        context = {
            'document': doc,
            'mongodb_available': True,
        }
        
        return render(request, 'interventions/mongo_document_detail.html', context)
        
    except DocumentPDF.DoesNotExist:
        messages.error(request, "Document non trouvé")
        return redirect('mongo_dashboard')
    except Exception as e:
        messages.error(request, f"Erreur: {e}")
        return redirect('mongo_dashboard')

