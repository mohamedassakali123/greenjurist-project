// ============================================================================
// SCRIPT D'INITIALISATION MONGODB POUR GREENJURIST PROJECT
// ============================================================================
// Ce script s'exécute automatiquement au premier démarrage de MongoDB
// pour créer la base de données et les collections nécessaires

// Connexion à la base de données
db = db.getSiblingDB('greenjurist_docs');

// ============================================================================
// CRÉATION DES COLLECTIONS
// ============================================================================

// Collection pour les documents PDF
db.createCollection('document_pdfs', {
    validator: {
        $jsonSchema: {
            bsonType: "object",
            required: ["title", "filename", "created_at"],
            properties: {
                title: {
                    bsonType: "string",
                    description: "Titre du document PDF"
                },
                filename: {
                    bsonType: "string",
                    description: "Nom du fichier PDF"
                },
                file_path: {
                    bsonType: "string",
                    description: "Chemin vers le fichier PDF"
                },
                file_size: {
                    bsonType: "int",
                    description: "Taille du fichier en bytes"
                },
                mime_type: {
                    bsonType: "string",
                    description: "Type MIME du fichier"
                },
                description: {
                    bsonType: "string",
                    description: "Description du document"
                },
                tags: {
                    bsonType: "array",
                    items: {
                        bsonType: "string"
                    },
                    description: "Tags pour catégoriser le document"
                },
                created_at: {
                    bsonType: "date",
                    description: "Date de création"
                },
                updated_at: {
                    bsonType: "date",
                    description: "Date de dernière modification"
                },
                created_by: {
                    bsonType: "string",
                    description: "ID de l'utilisateur qui a créé le document"
                },
                is_public: {
                    bsonType: "bool",
                    description: "Si le document est public ou privé"
                }
            }
        }
    }
});

// Collection pour les métadonnées de fichiers
db.createCollection('file_metadata', {
    validator: {
        $jsonSchema: {
            bsonType: "object",
            required: ["original_filename", "stored_filename", "created_at"],
            properties: {
                original_filename: {
                    bsonType: "string",
                    description: "Nom original du fichier"
                },
                stored_filename: {
                    bsonType: "string",
                    description: "Nom du fichier stocké"
                },
                file_path: {
                    bsonType: "string",
                    description: "Chemin vers le fichier"
                },
                file_size: {
                    bsonType: "int",
                    description: "Taille du fichier en bytes"
                },
                mime_type: {
                    bsonType: "string",
                    description: "Type MIME du fichier"
                },
                file_hash: {
                    bsonType: "string",
                    description: "Hash du fichier pour vérification d'intégrité"
                },
                created_at: {
                    bsonType: "date",
                    description: "Date de création"
                },
                uploaded_by: {
                    bsonType: "string",
                    description: "ID de l'utilisateur qui a uploadé le fichier"
                },
                related_demande_id: {
                    bsonType: "int",
                    description: "ID de la demande liée (optionnel)"
                }
            }
        }
    }
});

// Collection pour les logs d'activité
db.createCollection('activity_logs', {
    validator: {
        $jsonSchema: {
            bsonType: "object",
            required: ["action", "timestamp", "user_id"],
            properties: {
                action: {
                    bsonType: "string",
                    description: "Action effectuée"
                },
                timestamp: {
                    bsonType: "date",
                    description: "Timestamp de l'action"
                },
                user_id: {
                    bsonType: "string",
                    description: "ID de l'utilisateur"
                },
                details: {
                    bsonType: "object",
                    description: "Détails de l'action"
                },
                ip_address: {
                    bsonType: "string",
                    description: "Adresse IP de l'utilisateur"
                },
                user_agent: {
                    bsonType: "string",
                    description: "User agent du navigateur"
                }
            }
        }
    }
});

// ============================================================================
// CRÉATION DES INDEX POUR LES PERFORMANCES
// ============================================================================

// Index pour document_pdfs
db.document_pdfs.createIndex({ "title": 1 });
db.document_pdfs.createIndex({ "created_at": -1 });
db.document_pdfs.createIndex({ "created_by": 1 });
db.document_pdfs.createIndex({ "tags": 1 });

// Index pour file_metadata
db.file_metadata.createIndex({ "original_filename": 1 });
db.file_metadata.createIndex({ "created_at": -1 });
db.file_metadata.createIndex({ "uploaded_by": 1 });
db.file_metadata.createIndex({ "related_demande_id": 1 });

// Index pour activity_logs
db.activity_logs.createIndex({ "timestamp": -1 });
db.activity_logs.createIndex({ "user_id": 1 });
db.activity_logs.createIndex({ "action": 1 });

// ============================================================================
// DONNÉES D'EXEMPLE (OPTIONNEL)
// ============================================================================

// Insertion d'un document PDF d'exemple
db.document_pdfs.insertOne({
    title: "Guide d'utilisation - Exemple",
    filename: "guide_utilisation_exemple.pdf",
    file_path: "/media/documents/guide_utilisation_exemple.pdf",
    file_size: 1024000, // 1MB
    mime_type: "application/pdf",
    description: "Document d'exemple pour tester l'intégration MongoDB",
    tags: ["guide", "exemple", "test"],
    created_at: new Date(),
    updated_at: new Date(),
    created_by: "admin",
    is_public: true
});

// Insertion d'un log d'activité d'exemple
db.activity_logs.insertOne({
    action: "database_initialized",
    timestamp: new Date(),
    user_id: "system",
    details: {
        message: "Base de données MongoDB initialisée avec succès",
        collections_created: ["document_pdfs", "file_metadata", "activity_logs"]
    },
    ip_address: "127.0.0.1",
    user_agent: "MongoDB Initialization Script"
});

print("✅ Base de données MongoDB 'greenjurist_docs' initialisée avec succès !");
print("📁 Collections créées : document_pdfs, file_metadata, activity_logs");
print("📊 Index créés pour optimiser les performances");
print("📄 Données d'exemple insérées");

