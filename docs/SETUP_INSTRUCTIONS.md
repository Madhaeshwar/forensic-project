# ForenShield - Setup Instructions & Deployment Guide

Complete step-by-step guide to set up and run ForenShield on your system.

---

## 📋 PREREQUISITES

Before starting, ensure you have:

- **Python 3.9+** installed
- **pip** (Python package manager)
- **MongoDB** (local or cloud instance)
- **Git** (optional)
- **4GB+ RAM** (recommended)
- **1GB+ free disk space**

### Check Prerequisites

```bash
# Check Python version
python --version

# Check pip
pip --version

# Check MongoDB (if running locally)
mongod --version
```

---

## 🚀 INSTALLATION STEPS

### Step 1: Clone/Download Project

```bash
# Clone repository (if using Git)
git clone https://github.com/yourusername/ForenShield.git
cd ForenShield

# OR extract the downloaded ZIP file
unzip ForenShield.zip
cd ForenShield
```

### Step 2: Create Virtual Environment

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` in your terminal.

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs all required packages:
- Flask & Flask-CORS
- TensorFlow & Keras
- MongoDB driver (PyMongo)
- Image processing libraries (OpenCV, Pillow)
- And more...

**Note**: This may take 5-10 minutes depending on your internet speed.

### Step 4: Setup MongoDB

#### Option A: MongoDB Cloud (Recommended for Beginners)

1. Go to **https://www.mongodb.com/cloud/atlas**
2. Create a free account
3. Create a new cluster
4. Get your connection string:
   - Click "Connect"
   - Choose "Connect Your Application"
   - Copy the connection string

#### Option B: Local MongoDB

**Windows:**
1. Download MongoDB Community Edition
2. Follow the installation wizard
3. MongoDB runs on `mongodb://localhost:27017`

**macOS (using Homebrew):**
```bash
brew tap mongodb/brew
brew install mongodb-community
brew services start mongodb-community
```

**Linux (Ubuntu):**
```bash
sudo apt-get install mongodb
sudo systemctl start mongodb
```

### Step 5: Configure Environment

Create a `.env` file in the root directory:

```bash
cp .env.example .env
```

Edit `.env` with your settings:

```env
# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-change-this

# MongoDB Configuration
MONGO_URI=mongodb+srv://username:password@cluster.mongodb.net/forenshield?retryWrites=true&w=majority

# Admin Credentials (CHANGE THESE!)
ADMIN_USERNAME=admin
ADMIN_PASSWORD=your-secure-password

# Upload Settings
UPLOAD_FOLDER=uploads/
MAX_UPLOAD_SIZE=52428800  # 50MB in bytes

# Model Settings
MODEL_PATH=ai_model/model/forenshield_model.h5

# Confidence Thresholds
CONFIDENCE_THRESHOLD_LOW=60
CONFIDENCE_THRESHOLD_HIGH=85
```

### Step 6: Create Necessary Directories

```bash
# Create directories for uploads and logs
mkdir -p uploads
mkdir -p logs
mkdir -p ai_model/model
mkdir -p ai_model/dataset
```

### Step 7: Setup MongoDB Database

Run this Python script to initialize the database:

```python
from flask_pymongo import PyMongo
from config import CONFIG

# This creates indexes and collections
# The app will do this automatically on first run
```

---

## 🤖 AI MODEL SETUP

### Option A: Use Pre-trained Model (Quick Start)

1. Download the pre-trained model (if provided)
2. Place it in `ai_model/model/forenshield_model.h5`
3. Skip to "Run the Application"

### Option B: Train Your Own Model

#### Dataset Preparation

Create a dataset folder structure:

```
ai_model/dataset/
├── real/
│   ├── image1.jpg
│   ├── image2.jpg
│   └── ...
├── ai_manipulated/
│   ├── image1.jpg
│   ├── image2.jpg
│   └── ...
└── manually_morphed/
    ├── image1.jpg
    ├── image2.jpg
    └── ...
```

**Dataset Requirements:**
- At least 50 images per class (100+ recommended)
- Balanced dataset (roughly equal samples per class)
- High-quality images
- Various image dimensions (preprocessed to 224x224)

#### Train the Model

```bash
# Run training script
python ai_model/train_model.py
```

The script will:
1. Load images from dataset folder
2. Split into train/validation/test sets
3. Build CNN model
4. Train for 50 epochs
5. Save model to `ai_model/model/forenshield_model.h5`
6. Save training history

**Training Time:**
- With 300 images: ~10-15 minutes
- With 1000 images: ~1 hour
- Depends on your CPU/GPU

#### Monitor Training

```bash
# View training logs
tail -f logs/training.log

# Optional: Use TensorBoard
tensorboard --logdir=logs
```

---

## ▶️ RUN THE APPLICATION

### Start the Flask Backend

```bash
# Activate virtual environment (if not already activated)
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate     # Windows

# Run the application
python backend/app.py
```

You should see:
```
 * Running on http://0.0.0.0:5000
 * Debug mode: on
```

### Access the Application

Open your browser and go to:

```
http://localhost:5000
```

You should see the ForenShield home page.

---

## 🧪 TEST THE SYSTEM

### 1. Upload a Test Image

1. Go to **http://localhost:5000/upload**
2. Select or drag an image
3. Click "Analyze Image"
4. Wait for analysis (30-60 seconds)
5. View results

### 2. Access Admin Dashboard

1. Go to **http://localhost:5000/admin-login**
2. Login with credentials from `.env`:
   - Username: `admin`
   - Password: Your configured password
3. View statistics and analysis history

### 3. API Testing

Test API endpoints using curl or Postman:

```bash
# Health check
curl http://localhost:5000/api/health

# Get dashboard data
curl http://localhost:5000/api/admin/dashboard
```

---

## 🐛 TROUBLESHOOTING

### Issue: "ModuleNotFoundError"

**Solution:**
```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

### Issue: MongoDB Connection Error

**Solution:**
1. Check MongoDB is running
2. Verify `MONGO_URI` in `.env`
3. Check network connectivity (for cloud)
4. Check MongoDB credentials
5. Check MongoDB whitelist (if using Atlas)

```bash
# Test connection
python -c "from pymongo import MongoClient; print(MongoClient('your-connection-string'))"
```

### Issue: Model Not Found

**Solution:**
```bash
# Check if model exists
ls -la ai_model/model/

# If missing, train a new model
python ai_model/train_model.py
```

### Issue: Upload Fails / File Too Large

**Solution:**
1. Check file size (max 50MB)
2. Verify upload folder exists and has write permissions
3. Check `UPLOAD_FOLDER` setting in `.env`
4. Increase `MAX_UPLOAD_SIZE` if needed

### Issue: TensorFlow/GPU Issues

**Solution:**
```bash
# Reinstall TensorFlow CPU version
pip uninstall tensorflow
pip install tensorflow-cpu

# Or GPU version (requires CUDA)
pip install tensorflow[and-cuda]
```

### Issue: Port Already in Use

**Solution:**
```bash
# Change port in app.py (last line)
app.run(host='0.0.0.0', port=5001)  # Use 5001 instead
```

---

## 📦 DEPLOYMENT

### Production Deployment

For production deployment:

1. **Use a production WSGI server:**
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 backend.app:app
   ```

2. **Set environment to production:**
   ```env
   FLASK_ENV=production
   FLASK_DEBUG=False
   ```

3. **Use a reverse proxy (Nginx/Apache)**
   
4. **Enable HTTPS/SSL**
   
5. **Setup database backups**

### Docker Deployment

Create `Dockerfile`:

```dockerfile
FROM python:3.9

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "backend/app.py"]
```

Build and run:

```bash
docker build -t forenshield .
docker run -p 5000:5000 forenshield
```

### Cloud Deployment

**Heroku:**
```bash
heroku create forenshield
git push heroku main
```

**AWS:**
1. Create EC2 instance
2. Install Python & MongoDB
3. Clone repository
4. Run setup
5. Deploy with Gunicorn

---

## 📊 DATA MANAGEMENT

### Backup Database

```bash
# MongoDB backup
mongodump --uri "your-connection-string" --out ./backup

# Restore
mongorestore --uri "your-connection-string" ./backup
```

### Export Analysis Results

```python
# Python script to export results
from pymongo import MongoClient
import json

client = MongoClient('your-connection-string')
db = client.forenshield
results = list(db.images_analysis.find())

# Convert ObjectId to string
for r in results:
    r['_id'] = str(r['_id'])

with open('analysis_results.json', 'w') as f:
    json.dump(results, f, indent=4)
```

---

## 🔒 SECURITY

### Production Security Checklist

- [ ] Change admin username and password
- [ ] Use strong `SECRET_KEY` (generate with `python -c "import secrets; print(secrets.token_hex(32))"`)
- [ ] Enable HTTPS
- [ ] Use environment variables for sensitive data
- [ ] Setup firewall rules
- [ ] Enable MongoDB authentication
- [ ] Setup CORS properly
- [ ] Use rate limiting
- [ ] Enable logging
- [ ] Regular security updates

---

## 📈 PERFORMANCE OPTIMIZATION

### Speed Up Image Analysis

1. **Use GPU:**
   ```bash
   pip install tensorflow[and-cuda]
   ```

2. **Reduce image size:**
   - Modify model input size in `config.py`

3. **Cache model:**
   - Model is already cached after first load

4. **Optimize database:**
   - Add indexes to MongoDB
   - Regular cleanup of old records

---

## 📞 SUPPORT & ISSUES

### Getting Help

1. Check this setup guide
2. Review error logs: `logs/forenshield.log`
3. Check GitHub issues
4. Review code comments
5. Consult documentation

### Useful Commands

```bash
# View logs in real-time
tail -f logs/forenshield.log

# Test API endpoint
curl -X GET http://localhost:5000/api/health | python -m json.tool

# Check open ports
lsof -i :5000

# Kill process on port
lsof -ti:5000 | xargs kill -9
```

---

## ✅ VERIFICATION CHECKLIST

After setup, verify everything works:

- [ ] Virtual environment activated
- [ ] All dependencies installed
- [ ] `.env` configured
- [ ] MongoDB connected
- [ ] AI model loaded
- [ ] Flask app running
- [ ] Home page accessible
- [ ] Upload page working
- [ ] Admin dashboard accessible
- [ ] Test image analysis successful

---

## 🎉 YOU'RE READY!

Once everything is set up, ForenShield is ready to analyze images for manipulation detection.

For advanced usage, check the API documentation and code comments.

---

**Last Updated**: 2025
**Version**: 1.0.0