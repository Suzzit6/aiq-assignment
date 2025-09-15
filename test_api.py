"""
Test script for the AI Video Generation API
"""
import requests
import json

API_BASE_URL = "http://localhost:8000"

def test_health_check():
    """Test the health check endpoint"""
    print("🔍 Testing health check...")
    try:
        response = requests.get(f"{API_BASE_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_query_endpoint(concept, custom_docs=None, generate_video=True):
    """Test the main query endpoint"""
    print(f"\n🎯 Testing query endpoint for concept: '{concept}'")
    
    payload = {
        "concept": concept,
        "generate_video": generate_video
    }
    
    if custom_docs:
        payload["custom_documents"] = custom_docs
    
    try:
        print("Sending request...")
        response = requests.post(
            f"{API_BASE_URL}/query",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status: {response.status_code}")
        result = response.json()
        
        if response.status_code == 200:
            print("✅ Success!")
            print(f"Slides generated: {result.get('slides_generated', 0)}")
            print(f"Video generated: {result.get('video_generated', False)}")
            print(f"Message: {result.get('message', 'No message')}")
            
            # Show slide titles if available
            slides = result.get('slide_content', {}).get('slides', [])
            if slides:
                print("\n📝 Generated slides:")
                for i, slide in enumerate(slides, 1):
                    print(f"  {i}. {slide.get('title', 'Untitled')}")
        else:
            print("❌ Failed!")
            print(f"Error: {result.get('error', 'Unknown error')}")
        
        return response.status_code == 200
        
    except Exception as e:
        print(f"❌ Query test failed: {e}")
        return False

def test_search_endpoint(query):
    """Test the document search endpoint"""
    print(f"\n🔍 Testing search endpoint for: '{query}'")
    
    payload = {"query": query, "top_k": 3}
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/search",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status: {response.status_code}")
        result = response.json()
        
        if response.status_code == 200:
            print("✅ Search successful!")
            print(f"Found {result.get('total_results', 0)} results:")
            for i, doc in enumerate(result.get('results', []), 1):
                print(f"  {i}. (Score: {doc.get('similarity_score', 0):.3f}) {doc.get('document', '')[:100]}...")
        else:
            print("❌ Search failed!")
            print(f"Error: {result.get('error', 'Unknown error')}")
        
        return response.status_code == 200
        
    except Exception as e:
        print(f"❌ Search test failed: {e}")
        return False

def test_documents_endpoint():
    """Test the documents info endpoint"""
    print(f"\n📚 Testing documents endpoint...")
    
    try:
        response = requests.get(f"{API_BASE_URL}/documents")
        print(f"Status: {response.status_code}")
        result = response.json()
        
        if response.status_code == 200:
            print("✅ Success!")
            print(f"Document count: {result.get('document_count', 0)}")
        else:
            print("❌ Failed!")
            print(f"Error: {result.get('error', 'Unknown error')}")
        
        return response.status_code == 200
        
    except Exception as e:
        print(f"❌ Documents test failed: {e}")
        return False

def main():
    """Run all API tests"""
    print("🚀 AI Video Generation API Test Suite")
    print("=" * 50)
    
    # Test 1: Health check
    if not test_health_check():
        print("❌ Server not responding. Make sure the API is running!")
        return
    
    # Test 2: Document info
    test_documents_endpoint()
    
    # Test 3: Search functionality
    test_search_endpoint("gradient descent optimization")
    
    # Test 4: Generate slides only (faster)
    test_query_endpoint("Neural Networks", generate_video=False)
    
    # Test 5: Full pipeline with custom documents
    custom_docs = [
        "Deep learning models require large amounts of data for training",
        "Transfer learning allows models to leverage pre-trained knowledge"
    ]
    test_query_endpoint("Deep Learning", custom_docs, generate_video=False)
    
    print("\n✅ API test suite completed!")
    print("\nTo test video generation (slower), run:")
    print('test_query_endpoint("Gradient Descent", generate_video=True)')

if __name__ == "__main__":
    main()