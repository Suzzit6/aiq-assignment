"""
Main orchestrator for the AI Video Generation system.
Demonstrates the complete pipeline from concept to video.
"""

# Import the modular components
from core import initialize_system
from services import RAGService  
from generators import VideoGenerator

def concept_to_video(concept: str, custom_documents: list = None):
    """
    Complete pipeline: Convert a concept into an educational video
    
    Args:
        concept (str): The educational concept to create a video for
        custom_documents (list, optional): Custom documents to add to the knowledge base
    """
    try:
        # 1. Initialize the system
        print("Initializing AI Video Generation System...")
        config, model_manager = initialize_system()
        
        # 2. Setup RAG service
        print("Setting up RAG service...")
        rag_service = RAGService(
            embedder=model_manager.get_embedder(),
            llm=model_manager.get_llm(),
            config=config
        )
        
        # Add custom documents if provided
        if custom_documents:
            rag_service.add_documents(custom_documents)
            print(f"Added {len(custom_documents)} custom documents to knowledge base")
        
        # 3. Generate slide content using RAG
        print(f"Generating slide content for concept: {concept}")
        slide_json = rag_service.generate_slide_json(concept)
        
        if not slide_json:
            print("Failed to generate slide content")
            return False
        
        print(f"Generated {len(slide_json.get('slides', []))} slides")
        
        # 4. Generate video
        print("Generating video...")
        video_generator = VideoGenerator(config)
        success = video_generator.generate_video_from_json(slide_json, concept)
        
        if success:
            print(f"✅ Video generation completed successfully for '{concept}'!")
            print("Check the media/videos directory for your generated video.")
        else:
            print("❌ Video generation failed")
            
        return success
        
    except Exception as e:
        print(f"❌ Error in concept_to_video pipeline: {e}")
        return False

def demo_rag_search(query: str):
    """
    Demonstrate RAG search functionality
    
    Args:
        query (str): Search query
    """
    try:
        print(f"\n=== RAG Search Demo for: '{query}' ===")
        
        # Initialize system
        config, model_manager = initialize_system()
        
        # Setup RAG service
        rag_service = RAGService(
            embedder=model_manager.get_embedder(),
            llm=model_manager.get_llm(),
            config=config
        )
        
        # Search documents
        results = rag_service.search_documents(query, top_k=3)
        
        print(f"Found {len(results)} relevant documents:")
        for i, (doc, score, idx) in enumerate(results, 1):
            print(f"{i}. (Score: {score:.3f}) {doc}")
        
        # Get context
        context = rag_service.retrieve_context(query)
        print(f"\nRetrieved context:\n{context}")
        
    except Exception as e:
        print(f"Error in RAG search demo: {e}")

def demo_pipeline():
    """Run multiple demonstrations of the system"""
    
    print("🚀 AI Video Generation System Demo")
    print("=" * 50)
    
    # Demo 1: Basic concept
    print("\n📚 Demo 1: Gradient Descent")
    concept_to_video("Gradient Descent")
    
    # Demo 2: Search functionality  
    demo_rag_search("neural networks")
    
    # Demo 3: Custom concept with additional context
    print("\n📚 Demo 2: Neural Networks with Custom Context")
    custom_docs = [
        "Deep learning uses multiple layers to learn hierarchical representations",
        "Convolutional neural networks are particularly effective for image processing",
        "Recurrent neural networks can handle sequential data like text and time series"
    ]
    concept_to_video("Neural Network Architecture", custom_docs)

if __name__ == "__main__":
    # Run the demo
    demo_pipeline()