# Backend File Structure Documentation

## 🎯 Core Application Files

### **app.py**
Streamlit web interface for testing sign language recognition. Provides 3 tabs: Video upload, Image upload, and Webcam capture for real-time testing.

### **main.py**
FastAPI production server with REST API endpoints for mobile app integration. Includes image/video recognition, phrase library, TTS, WebSocket support, and health checks.

---

## 🔧 Core Modules

### **recognizer.py**
Main sign language recognition engine using Gemini AI. Handles frame processing, video analysis, and AI model integration.

### **config.py**
Configuration management using Pydantic. Loads environment variables, validates settings, and provides centralized configuration.

### **models.py**
Pydantic data models for API requests/responses. Defines schemas for recognition results, TTS requests, and phrase library items.

### **utils.py**
Utility functions for frame extraction, image preprocessing, file validation, and common helper operations.

---

## 📚 Feature Modules

### **phrase_library.py**
Manages common sign language phrases database. Provides phrase suggestions, categorization, and contextual recommendations.

### **phrases.json**
JSON database storing pre-defined sign language phrases with categories and confidence scores.

### **tts_service.py**
Text-to-Speech integration using ElevenLabs API. Converts recognized sign language text to natural speech audio.

### **rate_limiter.py**
API rate limiting and quota management to prevent abuse and control API costs.

---

## 🐳 Deployment Files

### **Dockerfile**
Docker container configuration for containerized deployment of the FastAPI backend.

### **docker-compose.yml**
Docker Compose orchestration file for multi-container setup and easy deployment.

---

## ⚙️ Configuration Files

### **.env**
Environment variables (API keys, model settings, server config). **Keep this file secret!**

### **.env.example**
Template for environment variables. Copy this to `.env` and fill in your actual values.

### **requirements.txt**
Python package dependencies. Install with `pip install -r requirements.txt`.

---

## 📖 Documentation Files

### **README.md**
Main project documentation with setup instructions, API usage, and deployment guide.

### **RATE_LIMITING_SOLUTION.md**
Technical documentation explaining the rate limiting implementation and quota management strategy.

---

## 🗂️ Directories

### **__pycache__/**
Python bytecode cache (auto-generated). Can be safely deleted.

### **.venv/**
Python virtual environment (if you're using one). Contains isolated Python packages.

---

## 🚀 How to Run

### For Testing (Streamlit):
```bash
streamlit run app.py
```

### For Production (FastAPI):
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Using Docker:
```bash
docker-compose up --build
```

---

## 📝 Files Removed (Unnecessary for Streamlit Testing)

- ❌ `test_api.py` - API testing script (removed)
- ❌ `test_tts.py` - TTS testing script (removed)
- ❌ `demo.py` - API demo script (removed)
- ❌ `setup.py` - Installation setup script (removed)
- ❌ `start_server.py` - Server startup script (removed)
- ❌ `sign_language_api.log` - Log file (removed)
- ❌ `api_quota.json` - Quota tracking file (removed)

These files were for testing the FastAPI server separately. Since you're testing via Streamlit (`app.py`), they're not needed.
