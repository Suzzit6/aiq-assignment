# AI Video Generation System

A modular system for generating educational videos using RAG (Retrieval-Augmented Generation) and Manim for mathematical animations.

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Environment

Create a `.env` file with your Google API key:
```
GOOGLE_API_KEY=your_google_api_key_here
```

### 3. Start the API Server

```bash
python api.py
```

The server will start on `http://localhost:8000`

## 📡 API Endpoints

### Main Endpoint: `/query` (POST)

Generate educational videos from concepts:

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "concept": "Gradient Descent",
    "custom_documents": ["Optional additional context"],
    "generate_video": true
  }'
```

**Request Body:**
- `concept` (required): The educational concept to create a video for
- `custom_documents` (optional): Additional context documents
- `generate_video` (optional): Whether to generate video (default: true)

**Response:**
```json
{
  "concept": "Gradient Descent",
  "slides_generated": 4,
  "slide_content": {...},
  "video_generated": true,
  "video_path": "media/videos/Gradient_Descent.mp4",
  "message": "✅ Video generated successfully for 'Gradient Descent'"
}
```

### Other Endpoints

- `GET /health` - Health check
- `GET /documents` - Get document count info
- `POST /search` - Search through document corpus

## 🧪 Testing

Run the test suite:

```bash
python test_api.py
```

## 🏗️ Architecture

```
aiq-test/
├── api.py                          # Flask API server
├── test.py                         # Standalone orchestrator
├── test_api.py                     # API test suite
│
├── core/                           # Core configuration & setup
│   ├── setup.py                    # Environment setup, model initialization
│   └── __init__.py
│
├── services/                       # Business logic services
│   ├── rag_service.py             # RAG functionality, document indexing
│   └── __init__.py
│
├── generators/                     # Content generation
│   ├── video_generator.py         # Manim code generation, video rendering
│   └── __init__.py
│
└── ingestion/                      # Data ingestion (expandable)
    └── __init__.py
```

## 📝 Usage Examples

### Generate Video with Custom Context

```python
import requests

response = requests.post('http://localhost:8000/query', json={
    "concept": "Neural Networks",
    "custom_documents": [
        "Neural networks consist of interconnected layers",
        "Activation functions introduce non-linearity"
    ],
    "generate_video": True
})

print(response.json())
```

### Search Documents

```python
import requests

response = requests.post('http://localhost:8000/search', json={
    "query": "optimization algorithms",
    "top_k": 5
})

print(response.json())
```

## 🎯 Features

- **Modular Architecture**: Clean separation of concerns
- **RAG Integration**: Retrieval-augmented generation for accurate content
- **Manim Integration**: Beautiful mathematical animations
- **REST API**: Simple HTTP interface
- **Extensible**: Easy to add new document sources and generation methods

## 🔧 Requirements

- Python 3.8+
- Google Generative AI API key
- Manim (for video generation)
- Flask (for API server)

See `requirements.txt` for full dependencies.