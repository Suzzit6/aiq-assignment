from flask import Flask, request, jsonify
import os
import sys
from typing import Optional, Dict, Any

# Add the current directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core import initialize_system
from services import RAGService
from generators import VideoGenerator

app = Flask(__name__)

# Global variables to store initialized components
config = None
model_manager = None
rag_service = None
video_generator = None

def initialize_app():
    """Initialize the AI video generation system"""
    global config, model_manager, rag_service, video_generator
    
    try:
        print("Initializing AI Video Generation System...")
        config, model_manager = initialize_system()
        
        rag_service = RAGService(
            embedder=model_manager.get_embedder(),
            llm=model_manager.get_llm(),
            config=config
        )
        
        video_generator = VideoGenerator(config)
        print("✅ System initialized successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Failed to initialize system: {e}")
        return False

@app.route('/query', methods=['POST'])
def query_endpoint():
    """
    Single endpoint to generate educational videos from concepts
    
    Expected JSON payload:
    {
        "concept": "Gradient Descent",
        "custom_documents": ["optional", "additional", "context"],
        "generate_video": true
    }
    """
    try:
        # Get request data
        data = request.get_json()
        
        if not data or 'concept' not in data:
            return jsonify({
                "error": "Missing required field 'concept' in request body"
            }), 400
        
        concept = data['concept']
        custom_documents = data.get('custom_documents', [])
        generate_video = data.get('generate_video', True)
        
        print(f"Processing query for concept: {concept}")
        
        # Add custom documents if provided
        if custom_documents:
            rag_service.add_documents(custom_documents)
            print(f"Added {len(custom_documents)} custom documents")
        
        # Generate slide content using RAG
        print("Generating slide content...")
        slide_json = rag_service.generate_slide_json(concept)
        
        if not slide_json:
            return jsonify({
                "error": "Failed to generate slide content",
                "concept": concept
            }), 500
        
        response_data = {
            "concept": concept,
            "slides_generated": len(slide_json.get('slides', [])),
            "slide_content": slide_json,
            "video_generated": False,
            "video_path": None
        }
        
        # Generate video if requested
        if generate_video:
            print("Generating video...")
            success = video_generator.generate_video_from_json(slide_json, concept)
            
            response_data["video_generated"] = success
            if success:
                response_data["video_path"] = f"media/videos/{concept.replace(' ', '_')}.mp4"
                response_data["message"] = f"✅ Video generated successfully for '{concept}'"
            else:
                response_data["message"] = f"❌ Video generation failed for '{concept}'"
        else:
            response_data["message"] = f"✅ Slide content generated for '{concept}'"
        
        return jsonify(response_data), 200
        
    except Exception as e:
        return jsonify({
            "error": f"Internal server error: {str(e)}",
            "concept": data.get('concept', 'unknown') if 'data' in locals() else 'unknown'
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "system_initialized": rag_service is not None,
        "timestamp": "2025-09-15"
    }), 200

@app.route('/documents', methods=['GET'])
def get_documents():
    """Get information about loaded documents"""
    try:
        if not rag_service:
            return jsonify({"error": "System not initialized"}), 500
        
        return jsonify({
            "document_count": rag_service.get_document_count(),
            "status": "Documents loaded successfully"
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/search', methods=['POST'])
def search_documents():
    """Search through the document corpus"""
    try:
        data = request.get_json()
        
        if not data or 'query' not in data:
            return jsonify({"error": "Missing 'query' field"}), 400
        
        query = data['query']
        top_k = data.get('top_k', 5)
        
        results = rag_service.search_documents(query, top_k)
        
        formatted_results = []
        for doc, score, idx in results:
            formatted_results.append({
                "document": doc,
                "similarity_score": float(score),
                "index": int(idx)
            })
        
        return jsonify({
            "query": query,
            "results": formatted_results,
            "total_results": len(formatted_results)
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    # Initialize the system when the app starts
    if initialize_app():
        print("🚀 Starting AI Video Generation API server...")
        print("📍 Main endpoint: POST /query")
        print("📍 Health check: GET /health")
        print("📍 Document search: POST /search")
        print("📍 Document info: GET /documents")
        app.run(host="0.0.0.0", port=8000, debug=True)
    else:
        print("❌ Failed to start server - initialization failed")