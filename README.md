# AI Resume Screening & Ranking System

Production-grade resume ranking system with React frontend and FastAPI backend, powered by hybrid AI models (SBERT + ColBERT) with Gemini-powered personalized feedback.

## Architecture

```
irs/
├── frontend/                   # React frontend
│   ├── src/
│   │   ├── components/         # React components
│   │   ├── App.js             # Main app
│   │   └── index.js           # Entry point
│   └── package.json
├── backend/                    # FastAPI backend
│   ├── api/
│   │   └── routes/
│   │       └── screening.py   # API endpoints
│   └── main.py                # FastAPI app
├── src/
│   ├── core/
│   │   └── pipeline.py        # Main orchestration
│   ├── models/
│   │   ├── model_loader.py    # Model loading
│   │   └── colbert_reranker.py
│   ├── services/
│   │   ├── pdf_extractor.py
│   │   ├── classifier.py
│   │   └── gemini_service.py  # Gemini AI
│   └── utils/
├── config/
│   └── settings.py
└── data/

```

## Features

✨ **Modern React UI** - Dynamic, responsive interface with drag-and-drop
🚀 **FastAPI Backend** - High-performance async API
🤖 **Hybrid AI Ranking** - SBERT + ColBERT scoring
💬 **Gemini Feedback** - AI-generated personalized assessments
📧 **Smart Emails** - Auto-generated recruitment messages
🎨 **Rich UX** - Animations, progress indicators, modal views

## Quick Start

### 1. Backend Setup
```bash
# Install Python dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add GEMINI_API_KEY

# Start backend
python backend/main.py
```

Backend runs at: http://localhost:8000

### 2. Frontend Setup
```bash
cd frontend

# Install Node dependencies
npm install

# Start development server
npm start
```

Frontend runs at: http://localhost:3000

### 3. Prepare Data
- Place training CSV: `data/UpdatedResumeDataSet.csv`
- Resumes will be uploaded via UI

## Usage

1. Open http://localhost:3000
2. Paste job description
3. Drag & drop resume PDFs
4. Click "Run AI Screening"
5. View ranked results with AI feedback
6. Download CSV report

## API Endpoints

- `POST /api/screen` - Screen resumes
- `POST /api/initialize` - Initialize models
- `GET /health` - Health check

## Technology Stack

**Frontend:**
- React 18
- Axios for API calls
- React Dropzone for file uploads
- Lucide React for icons
- Custom CSS with gradients

**Backend:**
- FastAPI
- Uvicorn ASGI server
- Python 3.10+

**AI/ML:**
- SBERT (Sentence Transformers)
- ColBERT v2.0
- Google Gemini Pro
- TF-IDF + Logistic Regression

## Configuration

Edit `.env`:
```env
GEMINI_API_KEY=your_key_here
TRAINING_CSV_PATH=data/UpdatedResumeDataSet.csv
ALPHA=0.6
```

## Production Deployment

### Docker
```bash
docker-compose up -d
```

### Manual
```bash
# Backend
uvicorn backend.main:app --host 0.0.0.0 --port 8000

# Frontend
cd frontend && npm run build
# Serve build/ with nginx or similar
```

## API Keys

Get Gemini API key: https://makersuite.google.com/app/apikey
