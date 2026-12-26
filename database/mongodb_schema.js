/*
 * ForenShield - MongoDB Database Schema
 * 
 * This file defines the MongoDB collections structure, indexes, and validation rules
 * Run this in MongoDB shell or use it as a reference
 */

// ============================================================================
// COLLECTION: images_analysis
// Stores all image analysis results and metadata
// ============================================================================

// Create collection with validation schema
db.createCollection("images_analysis", {
    validator: {
        $jsonSchema: {
            bsonType: "object",
            required: ["filename", "classification", "confidence_score", "risk_level", "upload_timestamp"],
            properties: {
                _id: {
                    bsonType: "objectId"
                },
                filename: {
                    bsonType: "string",
                    description: "Name of the uploaded image file"
                },
                upload_timestamp: {
                    bsonType: "date",
                    description: "Timestamp when image was uploaded"
                },
                file_path: {
                    bsonType: "string",
                    description: "Path to uploaded file"
                },
                classification: {
                    enum: ["Real", "AI Manipulated", "Manually Morphed"],
                    description: "Classification result"
                },
                confidence_score: {
                    bsonType: "double",
                    minimum: 0,
                    maximum: 100,
                    description: "Confidence score 0-100"
                },
                risk_level: {
                    enum: ["Low", "Medium", "High"],
                    description: "Risk assessment level"
                },
                metadata: {
                    bsonType: "object",
                    properties: {
                        camera_info: { bsonType: "object" },
                        gps_info: { bsonType: "object" },
                        editing_software: { bsonType: "array" },
                        consistency: { bsonType: "object" },
                        exif_data: { bsonType: "object" }
                    }
                },
                forensic_analysis: {
                    bsonType: "object",
                    properties: {
                        ela: {
                            bsonType: "object",
                            properties: {
                                detected: { bsonType: "bool" },
                                score: { bsonType: "double" }
                            }
                        },
                        noise: {
                            bsonType: "object",
                            properties: {
                                inconsistency: { bsonType: "bool" },
                                score: { bsonType: "double" }
                            }
                        },
                        color: {
                            bsonType: "object",
                            properties: {
                                anomaly: { bsonType: "bool" },
                                score: { bsonType: "double" }
                            }
                        },
                        compression: {
                            bsonType: "object",
                            properties: {
                                inconsistency: { bsonType: "bool" },
                                score: { bsonType: "double" }
                            }
                        },
                        faces: {
                            bsonType: "object",
                            properties: {
                                count: { bsonType: "int" },
                                detected: { bsonType: "bool" },
                                landmarks: { bsonType: "array" }
                            }
                        }
                    }
                },
                action_taken: {
                    enum: ["Allowed", "Blocked", "Review"],
                    description: "Action taken on the image"
                },
                analysis_details: {
                    bsonType: "string",
                    description: "Detailed analysis summary"
                }
            }
        }
    }
});

// Create indexes for better query performance
db.images_analysis.createIndex({ "upload_timestamp": -1 }); // Sort by latest first
db.images_analysis.createIndex({ "classification": 1 }); // Search by classification
db.images_analysis.createIndex({ "risk_level": 1 }); // Search by risk level
db.images_analysis.createIndex({ "confidence_score": -1 }); // Sort by confidence
db.images_analysis.createIndex({ "action_taken": 1 }); // Filter by action
db.images_analysis.createIndex({ "filename": 1 }, { unique: true }); // Unique filename

// Create TTL index to auto-delete old records after 90 days
db.images_analysis.createIndex(
    { "upload_timestamp": 1 },
    { expireAfterSeconds: 7776000 } // 90 days in seconds
);

// ============================================================================
// COLLECTION: users (Optional - for future user authentication)
// ============================================================================

db.createCollection("users", {
    validator: {
        $jsonSchema: {
            bsonType: "object",
            required: ["username", "email", "password_hash"],
            properties: {
                _id: { bsonType: "objectId" },
                username: {
                    bsonType: "string",
                    pattern: "^[a-zA-Z0-9_]{3,20}$"
                },
                email: {
                    bsonType: "string",
                    pattern: "^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$"
                },
                password_hash: { bsonType: "string" },
                created_at: { bsonType: "date" },
                last_login: { bsonType: "date" },
                is_active: { bsonType: "bool" },
                role: {
                    enum: ["user", "admin", "moderator"],
                    default: "user"
                }
            }
        }
    }
});

db.users.createIndex({ "username": 1 }, { unique: true });
db.users.createIndex({ "email": 1 }, { unique: true });

// ============================================================================
// COLLECTION: system_logs (Optional - for audit trail)
// ============================================================================

db.createCollection("system_logs", {
    validator: {
        $jsonSchema: {
            bsonType: "object",
            required: ["timestamp", "event_type", "details"],
            properties: {
                _id: { bsonType: "objectId" },
                timestamp: { bsonType: "date" },
                event_type: {
                    enum: ["upload", "analysis", "block", "review", "admin_login", "export"]
                },
                details: { bsonType: "object" },
                ip_address: { bsonType: "string" },
                user_id: { bsonType: "objectId" }
            }
        }
    }
});

db.system_logs.createIndex({ "timestamp": -1 });
db.system_logs.createIndex({ "event_type": 1 });

// Create TTL index - keep logs for 30 days
db.system_logs.createIndex(
    { "timestamp": 1 },
    { expireAfterSeconds: 2592000 }
);

// ============================================================================
// COLLECTION: model_performance (Optional - for tracking model accuracy)
// ============================================================================

db.createCollection("model_performance", {
    validator: {
        $jsonSchema: {
            bsonType: "object",
            required: ["model_version", "test_date", "metrics"],
            properties: {
                _id: { bsonType: "objectId" },
                model_version: { bsonType: "string" },
                test_date: { bsonType: "date" },
                metrics: {
                    bsonType: "object",
                    properties: {
                        accuracy: { bsonType: "double" },
                        precision: { bsonType: "double" },
                        recall: { bsonType: "double" },
                        f1_score: { bsonType: "double" }
                    }
                },
                dataset_size: { bsonType: "int" },
                training_time_minutes: { bsonType: "double" }
            }
        }
    }
});

db.model_performance.createIndex({ "model_version": 1 });
db.model_performance.createIndex({ "test_date": -1 });

// ============================================================================
// USEFUL QUERIES
// ============================================================================

/*

// Get all analyses
db.images_analysis.find()

// Get high-risk images
db.images_analysis.find({ "risk_level": "High" })

// Get AI manipulated images
db.images_analysis.find({ "classification": "AI Manipulated" })

// Count analyses by classification
db.images_analysis.aggregate([
    {
        $group: {
            _id: "$classification",
            count: { $sum: 1 }
        }
    }
])

// Count analyses by risk level
db.images_analysis.aggregate([
    {
        $group: {
            _id: "$risk_level",
            count: { $sum: 1 }
        }
    }
])

// Get latest 10 analyses
db.images_analysis.find().sort({ "upload_timestamp": -1 }).limit(10)

// Get analyses from last 7 days
db.images_analysis.find({
    "upload_timestamp": {
        $gte: new Date(Date.now() - 7 * 24 * 60 * 60 * 1000)
    }
})

// Get average confidence by classification
db.images_analysis.aggregate([
    {
        $group: {
            _id: "$classification",
            avg_confidence: { $avg: "$confidence_score" }
        }
    }
])

// Get blocked images with high confidence
db.images_analysis.find({
    "action_taken": "Blocked",
    "confidence_score": { $gte: 85 }
})

// Delete old records (older than 90 days)
db.images_analysis.deleteMany({
    "upload_timestamp": {
        $lt: new Date(Date.now() - 90 * 24 * 60 * 60 * 1000)
    }
})

// Export all analyses to JSON (in MongoDB shell)
db.images_analysis.find().forEach(function(doc) {
    print(JSON.stringify(doc));
});

*/

// ============================================================================
// BACKUP & RESTORE COMMANDS
// ============================================================================

/*

# Backup entire database
mongodump --db forenshield --out ./backup

# Backup specific collection
mongodump --db forenshield --collection images_analysis --out ./backup

# Restore database
mongorestore --db forenshield ./backup/forenshield

# Backup to MongoDB Atlas
mongodump --uri "mongodb+srv://username:password@cluster.mongodb.net/forenshield" --out ./backup

# Restore from MongoDB Atlas
mongorestore --uri "mongodb+srv://username:password@cluster.mongodb.net/forenshield" ./backup/forenshield

*/

// ============================================================================
// SAMPLE DATA
// ============================================================================

/*

// Insert sample analysis result
db.images_analysis.insertOne({
    filename: "20250101_120000_photo.jpg",
    upload_timestamp: new Date(),
    file_path: "uploads/20250101_120000_photo.jpg",
    classification: "Real",
    confidence_score: 92.5,
    risk_level: "Low",
    metadata: {
        camera_info: {
            format: "JPEG",
            camera_model: "Canon EOS 5D",
            width: 3000,
            height: 2000
        },
        gps_info: {
            has_gps: false
        },
        editing_software: [],
        consistency: {
            has_metadata: true,
            complete: true,
            metadata_score: 1.0,
            issues: []
        }
    },
    forensic_analysis: {
        ela: { detected: false, score: 0.05 },
        noise: { inconsistency: false, score: 0.08 },
        color: { anomaly: false, score: 0.12 },
        compression: { inconsistency: false, score: 0.10 },
        faces: { count: 1, detected: true, landmarks: [{x: 100, y: 150, width: 200, height: 200}] }
    },
    action_taken: "Allowed",
    analysis_details: "Image appears to be authentic with no signs of manipulation detected."
})

*/

console.log("MongoDB schema setup complete!");