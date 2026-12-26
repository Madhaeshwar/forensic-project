# ForenShield: Pre-Upload Detection of AI-Manipulated and Manually Morphed Images

## Current Fixed Version Notes

This project has been completed as a runnable pre-upload forensic screening prototype. The backend, frontend pages, MongoDB schema, training pipeline, private dataset generator, workflow notes, viva notes, and future enhancement docs are included.

Important dataset point: there are currently no training images inside `ai_model/dataset`. You can use open-source datasets, but do not use an open-source pre-trained detector model. To import open-source datasets, see `docs/OPEN_SOURCE_DATASET_GUIDE.md`.

To create a private synthetic manipulation dataset from your own real images, add images to `ai_model/source_real`, then run:

```powershell
cd C:\forensic
.\tfenv\Scripts\python.exe ai_model\data_generator.py --source ai_model\source_real --output ai_model\dataset --variants 3
.\tfenv\Scripts\python.exe ai_model\train_model.py
```

The app uses `ai_model/model/forenshield_model.h5` for CNN inference. If the trained model is unavailable, the system fails closed and does not automatically publish the image.

Useful docs:

- `docs/DATASET_AND_TRAINING_GUIDE.md`
- `docs/OPEN_SOURCE_DATASET_GUIDE.md`
- `docs/WORKFLOW.md`
- `docs/VIVA_EXPLANATION_POINTS.md`
- `docs/FUTURE_ENHANCEMENTS.md`

**A forensic image analysis system for social media safety - detecting manipulated images BEFORE they are posted.**

---

## 📋 PROJECT OVERVIEW

ForenShield is an AI-powered pre-upload screening system that analyzes images before they are posted on social media platforms. The system:

- ✅ **Allows** real, unmanipulated images
- ⚠️ **Warns** about suspicious/medium-risk images
- 🚫 **Blocks** highly manipulated or harmful content

### Core Detection Capabilities
1. **AI Manipulated Images** (Deepfakes, Face Swaps, AI Enhancements)
2. **Manually Morphed Images** (Photoshop, Copy-Paste, Clone Edits)
3. **Forensic Anomalies** (Texture, Lighting, Pixel-Level Inconsistencies)

---

## 🏗️ COMPLETE PROJECT STRUCTURE

```
ForenShield/
│
├── README.md (this file)
├── requirements.txt
├── config.py
├── .env.example
│
├── backend/
│   ├── app.py (Flask application)
│   ├── routes.py (API endpoints)
│   ├── models.py (Database models)
│   ├── forensics.py (Forensic analysis functions)
│   ├── metadata_analyzer.py (EXIF extraction)
│   └── utils.py (Utility functions)
│
├── frontend/
│   ├── index.html (Home page)
│   ├── upload.html (Upload page)
│   ├── result.html (Result display page)
│   ├── admin_login.html (Admin login)
│   ├── admin_dashboard.html (Admin dashboard)
│   ├── css/
│   │   └── style.css (All styling)
│   └── js/
│       ├── upload.js (Upload page logic)
│       ├── result.js (Result page logic)
│       ├── admin.js (Admin functionality)
│       └── chart.js (Chart.js library)
│
├── ai_model/
│   ├── train_model.py (Model training script)
│   ├── model_builder.py (Model architecture)
│   ├── data_generator.py (Data augmentation)
│   ├── model_inference.py (Model prediction)
│   └── model/ (Trained models directory)
│       ├── forenshield_model.h5 (TensorFlow model)
│       └── model_weights.json (Model weights)
│
├── database/
│   └── mongodb_schema.js (MongoDB schema & indexes)
│
└── docs/
    ├── WORKFLOW.md (Workflow diagram & explanation)
    ├── VIVA_POINTS.md (Viva examination points)
    ├── API_DOCUMENTATION.md (API endpoints)
    ├── SETUP_INSTRUCTIONS.md (Step-by-step setup)
    └── FUTURE_ENHANCEMENTS.md (Roadmap)
```

---

## 🔧 TECH STACK

### Frontend
- **HTML5**, **CSS3**, **JavaScript (ES6+)**
- Modern, responsive design with animations

### Backend
- **Python Flask** (REST API)
- **PyMongo** (MongoDB driver)
- **OpenCV** (Image processing)
- **TensorFlow/Keras** (Deep Learning)
- **EXIF libraries** (Metadata extraction)

### AI/ML
- **TensorFlow/Keras** (CNN model)
- **NumPy**, **Pandas** (Data processing)
- **Pillow** (Image manipulation)
- **Scikit-learn** (Preprocessing)

### Database
- **MongoDB** (Document storage)

### DevOps
- **Python 3.9+**
- **pip** (Package management)

---

## 🚀 QUICK START

### 1. Clone/Setup Project
```bash
git clone https://github.com/yourusername/ForenShield.git
cd ForenShield
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup MongoDB
```bash
# Using MongoDB Atlas (Cloud) or Local MongoDB
# Update .env with your MongoDB URI
```

### 5. Configure Environment
```bash
cp .env.example .env
# Edit .env with your settings
```

### 6. Run Backend
```bash
python backend/app.py
```

### 7. Open Frontend
```bash
# Open http://localhost:5000 in your browser
```

---

## 📊 SYSTEM ARCHITECTURE

```
┌─────────────────────────────────────────────────────────────┐
│                        FORENSHIELD SYSTEM                   │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌─────────────────────────────────────────────────────┐   │
│  │          FRONTEND (HTML/CSS/JavaScript)             │   │
│  │  ├─ Upload Page (Drag & Drop)                      │   │
│  │  ├─ Result Display (Classification + Heatmap)      │   │
│  │  └─ Admin Dashboard (Statistics & Charts)          │   │
│  └─────────────────────────────────────────────────────┘   │
│                            ↓                                  │
│  ┌─────────────────────────────────────────────────────┐   │
│  │      BACKEND API (Flask + REST Endpoints)           │   │
│  │  ├─ /api/upload (POST)                             │   │
│  │  ├─ /api/analyze (POST)                            │   │
│  │  ├─ /api/results (GET)                             │   │
│  │  └─ /api/admin/dashboard (GET)                     │   │
│  └─────────────────────────────────────────────────────┘   │
│                            ↓                                  │
│  ┌─────────────────────────────────────────────────────┐   │
│  │      ANALYSIS PIPELINE                             │   │
│  │  ├─ Metadata Analysis (EXIF Extraction)            │   │
│  │  ├─ Face Detection (dlib/OpenCV)                   │   │
│  │  ├─ Forensic Analysis (ELA, Noise, etc.)           │   │
│  │  └─ AI Model Inference (CNN Classification)        │   │
│  └─────────────────────────────────────────────────────┘   │
│                            ↓                                  │
│  ┌─────────────────────────────────────────────────────┐   │
│  │      AI/ML MODEL (TensorFlow CNN)                  │   │
│  │  Classes: Real | AI Manipulated | Manually Morphed │   │
│  └─────────────────────────────────────────────────────┘   │
│                            ↓                                  │
│  ┌─────────────────────────────────────────────────────┐   │
│  │      DATABASE (MongoDB)                            │   │
│  │  ├─ Image Records                                  │   │
│  │  ├─ Analysis Results                               │   │
│  │  ├─ User Logs                                      │   │
│  │  └─ Admin Statistics                               │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

---

## 📁 FILES INCLUDED IN THIS DELIVERY

1. **README.md** - Project overview
2. **requirements.txt** - Python dependencies
3. **config.py** - Configuration management
4. **backend/app.py** - Flask application entry point
5. **backend/routes.py** - API endpoints
6. **backend/models.py** - Database models
7. **backend/forensics.py** - Forensic analysis functions
8. **backend/metadata_analyzer.py** - EXIF extraction
9. **backend/utils.py** - Utility functions
10. **frontend/index.html** - Home page
11. **frontend/upload.html** - Upload interface
12. **frontend/result.html** - Results display
13. **frontend/admin_login.html** - Admin login
14. **frontend/admin_dashboard.html** - Dashboard
15. **frontend/css/style.css** - Complete styling
16. **frontend/js/upload.js** - Upload logic
17. **frontend/js/result.js** - Result logic
18. **frontend/js/admin.js** - Admin logic
19. **ai_model/train_model.py** - Model training
20. **ai_model/model_builder.py** - Model architecture
21. **ai_model/data_generator.py** - Data augmentation
22. **ai_model/model_inference.py** - Prediction logic
23. **database/mongodb_schema.js** - Database schema
24. **docs/WORKFLOW.md** - Workflow diagrams
25. **docs/VIVA_POINTS.md** - Exam preparation
26. **docs/API_DOCUMENTATION.md** - API reference
27. **docs/SETUP_INSTRUCTIONS.md** - Setup guide
28. **docs/FUTURE_ENHANCEMENTS.md** - Roadmap

---

## 🎯 KEY FEATURES

### Pre-Upload Analysis
- ✅ Real-time image analysis before posting
- ✅ No external APIs (fully self-contained)
- ✅ Works without metadata

### Detection Capabilities
- 🔍 AI Manipulation Detection (Deepfakes, Face Swaps)
- 🔍 Manual Morphing Detection (Photoshop, Copy-Paste)
- 🔍 Pixel-Level Forensic Analysis
- 🔍 Face Detection & Landmark Analysis

### Classification Output
- 📊 Image Status (Real/AI Manipulated/Manually Morphed)
- 📊 Confidence Score (0-100%)
- 📊 Risk Level (Low/Medium/High)
- 📊 Visual Heatmaps (Suspicious Regions)

### Risk Decision Engine
- ✅ **Low Risk** → Allow upload
- ⚠️ **Medium Risk** → Show warning + optional review
- 🚫 **High Risk** → Block upload

### Admin Dashboard
- 📈 Total uploads analyzed
- 📊 Statistics by classification
- 📉 Charts and graphs (Chart.js)
- 🔐 Secure admin login
- 📝 Detailed analysis logs

---

## 🤖 AI MODEL DETAILS

### Architecture
- **Type**: Convolutional Neural Network (CNN)
- **Framework**: TensorFlow/Keras
- **Input Size**: 224×224 pixels
- **Output Classes**: 3 (Real, AI Manipulated, Manually Morphed)

### Training Data Classes
1. **Real Images**: Unmanipulated, authentic photos
2. **AI Manipulated Images**: Deepfakes, face swaps, AI enhancements
3. **Manually Morphed Images**: Photoshop, copy-paste, clone edits

### Preprocessing Pipeline
- Image resizing (224×224)
- Normalization (0-1 range)
- Optional face cropping
- Data augmentation (rotation, brightness, noise, blur)

### Model Performance
- Training includes validation split (80/20)
- Loss: Categorical Cross-Entropy
- Optimizer: Adam
- Metrics: Accuracy, Precision, Recall, F1-Score

---

## 🔐 SECURITY FEATURES

1. **Input Validation**
   - File type verification
   - File size limits
   - Image dimension checks

2. **Admin Authentication**
   - Session-based login
   - Password hashing (bcrypt)
   - JWT tokens support

3. **Database Security**
   - Connection encryption
   - No sensitive data exposure
   - Indexed queries for performance

4. **CORS Protection**
   - Configured origins
   - Request validation

---

## 📊 DATABASE SCHEMA

### Collections

**images_analysis**
```json
{
  "_id": ObjectId,
  "filename": "string",
  "upload_timestamp": "datetime",
  "file_path": "string",
  "classification": "Real | AI Manipulated | Manually Morphed",
  "confidence_score": number (0-100),
  "risk_level": "Low | Medium | High",
  "metadata": {
    "camera_model": "string",
    "software": "string",
    "timestamp": "datetime",
    "gps": "object"
  },
  "forensic_analysis": {
    "ela_detected": boolean,
    "noise_inconsistency": boolean,
    "color_anomaly": boolean,
    "face_landmarks": "array",
    "suspicious_regions": "array"
  },
  "action_taken": "Allowed | Blocked | Review",
  "analysis_details": "string"
}
```

---

## 🚨 COMMON ISSUES & SOLUTIONS

### MongoDB Connection Error
```bash
# Check if MongoDB is running
# Update .env with correct MongoDB URI
# Ensure network access (if using MongoDB Atlas)
```

### Model Loading Error
```bash
# Ensure model file exists: ai_model/model/forenshield_model.h5
# Check TensorFlow version compatibility
# Run: pip install --upgrade tensorflow
```

### CORS Issues
```bash
# Check Flask-CORS configuration in app.py
# Verify frontend URL in CORS allowed origins
```

---

## 📚 DOCUMENTATION

All detailed documentation is in the `docs/` folder:

1. **WORKFLOW.md** - System workflow diagrams and explanations
2. **VIVA_POINTS.md** - Interview/examination preparation points
3. **API_DOCUMENTATION.md** - Complete API reference
4. **SETUP_INSTRUCTIONS.md** - Step-by-step installation guide
5. **FUTURE_ENHANCEMENTS.md** - Roadmap and improvements

---

## 🤝 CONTRIBUTING

To improve ForenShield:

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

---

## 📄 LICENSE

This project is open-source and available under the MIT License.

---

## 📞 SUPPORT

For questions or issues:
- Check the documentation in `docs/`
- Review the setup instructions
- Check the VIVA points for common questions

---

## ✨ PROJECT HIGHLIGHTS

✅ **Complete End-to-End System**
- Fully functional pre-upload image analysis

✅ **Production-Ready Code**
- Professional structure, error handling, logging

✅ **No External APIs**
- Self-contained, privacy-focused solution

✅ **Advanced Forensics**
- Multiple detection techniques (Metadata, Pixel-level, AI Model)

✅ **Beautiful UI**
- Modern, intuitive, responsive interface

✅ **Admin Dashboard**
- Real-time analytics and statistics

✅ **Well-Documented**
- Complete setup guides and API documentation

---

**ForenShield: Securing Social Media, One Image at a Time.**

---

*Last Updated: 2025*
*Version: 1.0.0*
