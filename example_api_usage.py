#!/usr/bin/env python3
"""
Example script demonstrating FastAPI usage.

Run this script while the API server is running (ng20-api).
"""

import requests
import json
from pathlib import Path


def main():
    API_URL = "http://localhost:8000"

    print("=" * 60)
    print("TP Packaging NG20 - API Usage Example")
    print("=" * 60)

    # 1. Health check
    print("\n1. Checking API health...")
    response = requests.get(f"{API_URL}/health")
    print(f"   Status: {response.json()['status']}")

    # 2. Train a model
    print("\n2. Training LDA model...")
    train_data = {
        "documents": [
            "The space shuttle launched into orbit carrying scientific equipment for astronomy research",
            "Baseball team wins championship with amazing home run in final inning of the game",
            "Python programming language is widely used for machine learning and data science applications",
            "NASA announces new mission to explore Mars surface and search for signs of life",
            "Soccer match ends in dramatic penalty shootout during world cup tournament",
            "JavaScript frameworks like React and Vue are popular for web development projects",
        ],
        "n_topics": 3,
        "max_features": 100,
        "random_state": 42
    }

    response = requests.post(f"{API_URL}/train", json=train_data)
    result = response.json()

    model_id = result["model_id"]
    print(f"   Model trained successfully!")
    print(f"   Model ID: {model_id}")
    print(f"   Documents: {result['n_documents']}")
    print(f"   Topics: {result['n_topics']}")

    # 3. Describe a document
    print("\n3. Describing a space-related document...")
    describe_data = {
        "document": "The rocket launched into space carrying satellites for communication",
        "model_id": model_id,
        "n_topics": 3,
        "n_words": 5
    }

    response = requests.post(f"{API_URL}/describe", json=describe_data)
    result = response.json()

    print(f"   Document: {result['document_preview']}")
    print(f"   \n   Top Topics:")
    for topic in result['topics']:
        print(f"   - Topic {topic['topic_id']}: {', '.join(topic['top_words'])} (weight: {topic['weight']:.4f})")

    # 4. Describe a sports document
    print("\n4. Describing a sports-related document...")
    describe_data = {
        "document": "The football team scored three goals in the championship match",
        "model_id": model_id,
        "n_topics": 3,
        "n_words": 5
    }

    response = requests.post(f"{API_URL}/describe", json=describe_data)
    result = response.json()

    print(f"   Document: {result['document_preview']}")
    print(f"   \n   Top Topics:")
    for topic in result['topics']:
        print(f"   - Topic {topic['topic_id']}: {', '.join(topic['top_words'])} (weight: {topic['weight']:.4f})")

    # 5. Create visualization
    print("\n5. Creating visualization...")
    viz_data = {
        "document": "The space shuttle launched into orbit around Earth",
        "model_id": model_id,
        "n_topics": 3
    }

    response = requests.post(f"{API_URL}/visualize", json=viz_data)

    # Save visualization
    output_file = Path("topic_visualization.html")
    output_file.write_text(response.text)
    print(f"   Visualization saved to: {output_file}")
    print(f"   Open it in your browser to see interactive charts!")

    # 6. List all models
    print("\n6. Listing all models...")
    response = requests.get(f"{API_URL}/models")
    result = response.json()

    print(f"   Total models: {result['total_models']}")
    for mid, info in result['models'].items():
        print(f"   - {mid[:8]}...: {info['n_topics']} topics, {info['n_documents']} docs")

    print("\n" + "=" * 60)
    print("Example completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("ERROR: Could not connect to API server.")
        print("Please start the server first with: ng20-api")
        print("Then run this script again.")
    except Exception as e:
        print(f"ERROR: {e}")
