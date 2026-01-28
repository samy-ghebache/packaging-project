# Advanced Features

This document describes the advanced features implemented in tp-packaging-ng20.

## Table of Contents

- [Unified CLI with Typer](#unified-cli-with-typer)
- [Testing with pytest and hypothesis](#testing-with-pytest-and-hypothesis)
- [FastAPI HTTP API](#fastapi-http-api)
- [Data Visualization](#data-visualization)

## Unified CLI with Typer

The package now provides a unified command-line interface using [Typer](https://typer.tiangolo.com/) with subcommands, in addition to the original individual executables.

### Features

- **Automatic documentation**: Type hints are automatically converted to help text
- **Argument validation**: Typer validates types, ranges, and file existence
- **Shell autocompletion**: Generate completion for bash, zsh, fish
- **Rich output**: Colorful, formatted output using Rich library

### Usage

```bash
# Show all available commands
ng20 --help

# Fetch documents
ng20 fetch sci.space 10 ./data

# Train a model
ng20 train ./data ./model.pkl --n-topics 10 --max-features 1000

# Describe a document
ng20 describe ./data/sci.space/0.txt ./model.pkl --n-topics 3 --n-words 5

# Count lines
ng20 count ./data/sci.space/0.txt

# Show version
ng20 version
```

### Shell Autocompletion

Enable autocompletion for your shell:

```bash
# Bash
ng20 --install-completion bash

# Zsh
ng20 --install-completion zsh

# Fish
ng20 --install-completion fish
```

### Backward Compatibility

The original individual commands are still available:
- `fetch-ng20`
- `train-lda`
- `describe-doc`
- `count-lines`

## Testing with pytest and hypothesis

The package includes comprehensive tests using pytest and property-based testing with hypothesis.

### Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_line_counter.py

# Run tests matching a pattern
pytest -k "test_line"

# Run only unit tests (if marked)
pytest -m unit

# Show coverage (if pytest-cov installed)
pytest --cov=tp_packaging_ng20 --cov-report=html
```

### Test Categories

#### Unit Tests

Standard pytest tests for individual functions:

```python
def test_empty_string():
    assert count_lines_in_string("") == 0

def test_single_line():
    assert count_lines_in_string("hello") == 1
```

#### Property-Based Tests (Hypothesis)

Hypothesis generates hundreds of test cases automatically:

```python
@given(st.text())
def test_property_non_negative(text: str):
    """Line count is always non-negative."""
    result = count_lines_in_string(text)
    assert result >= 0
```

### Test Statistics

- **49 passing tests**
- **3 test modules**
- **Multiple property-based tests** using hypothesis
- **Edge cases** automatically discovered by hypothesis

## FastAPI HTTP API

A complete REST API for LDA topic modeling is provided via FastAPI.

### Starting the API Server

```bash
# Start the API server
ng20-api

# Or with custom host and port
python -c "from tp_packaging_ng20.api import start_api; start_api(host='0.0.0.0', port=8000')"

# Using uvicorn directly
uvicorn tp_packaging_ng20.api:app --reload --host 0.0.0.0 --port 8000
```

### API Documentation

Once the server is running, access the interactive documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **API Root**: http://localhost:8000/

### API Endpoints

#### 1. Health Check

```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy",
  "models_loaded": 0,
  "version": "0.1.0"
}
```

#### 2. Train Model

```bash
curl -X POST "http://localhost:8000/train" \
  -H "Content-Type: application/json" \
  -d '{
    "documents": [
      "space rocket launch mission",
      "baseball player game sport",
      "computer software program code"
    ],
    "n_topics": 3,
    "max_features": 100
  }'
```

Response:
```json
{
  "message": "Model trained successfully",
  "n_documents": 3,
  "n_topics": 3,
  "max_features": 100,
  "model_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

#### 3. Describe Document

```bash
curl -X POST "http://localhost:8000/describe" \
  -H "Content-Type: application/json" \
  -d '{
    "document": "space rocket launch",
    "model_id": "550e8400-e29b-41d4-a716-446655440000",
    "n_topics": 2,
    "n_words": 5
  }'
```

Response:
```json
{
  "document_preview": "space rocket launch",
  "topics": [
    {
      "topic_id": 0,
      "weight": 0.8532,
      "top_words": ["space", "rocket", "launch", "mission", "nasa"]
    },
    {
      "topic_id": 1,
      "weight": 0.1234,
      "top_words": ["computer", "software", "code", "program", "python"]
    }
  ]
}
```

#### 4. List Models

```bash
curl http://localhost:8000/models
```

Response:
```json
{
  "total_models": 1,
  "models": {
    "550e8400-e29b-41d4-a716-446655440000": {
      "n_documents": 3,
      "n_topics": 3,
      "max_features": 100
    }
  }
}
```

### Python API Client Example

```python
import requests

# Train a model
response = requests.post("http://localhost:8000/train", json={
    "documents": ["doc1", "doc2", "doc3"],
    "n_topics": 5
})
model_id = response.json()["model_id"]

# Describe a document
response = requests.post("http://localhost:8000/describe", json={
    "document": "your document text here",
    "model_id": model_id,
    "n_topics": 3
})
topics = response.json()["topics"]
print(f"Top topic: {topics[0]}")
```

## Data Visualization

The API provides interactive visualizations of document topics using Plotly.

### Visualization Endpoint

```bash
curl -X POST "http://localhost:8000/visualize" \
  -H "Content-Type: application/json" \
  -d '{
    "document": "space rocket launch mission to mars",
    "model_id": "550e8400-e29b-41d4-a716-446655440000",
    "n_topics": 5
  }'
```

This returns an HTML page with two interactive visualizations:

1. **Bar Chart**: Shows topic weights with top 5 words for each topic
2. **Pie Chart**: Shows the proportion of each topic in the document

### Viewing Visualizations

1. Start the API server: `ng20-api`
2. Open your browser to `http://localhost:8000`
3. Navigate to the API documentation
4. Use the `/visualize` endpoint with your model and document
5. The response will be an interactive HTML page with Plotly charts

### Features of Visualizations

- **Interactive**: Hover over bars/slices for details
- **Zoomable**: Plotly allows zooming and panning
- **Exportable**: Save as PNG, SVG, or HTML
- **Mobile-friendly**: Responsive design
- **Professional**: Publication-ready charts

### Example Workflow

```bash
# 1. Start API server
ng20-api

# 2. In another terminal, create a training script
cat > train_and_visualize.py << 'EOF'
import requests

# Train model
train_response = requests.post("http://localhost:8000/train", json={
    "documents": [
        "The space shuttle launched into orbit around Earth",
        "Baseball players practice hitting and fielding",
        "Python is a popular programming language for data science"
    ],
    "n_topics": 3,
    "max_features": 50
})

model_id = train_response.json()["model_id"]
print(f"Model ID: {model_id}")

# Get visualization
viz_response = requests.post("http://localhost:8000/visualize", json={
    "document": "The rocket launched into space carrying satellites",
    "model_id": model_id
})

# Save visualization
with open("visualization.html", "w") as f:
    f.write(viz_response.text)

print("Visualization saved to visualization.html")
print("Open it in your browser!")
EOF

# 3. Run the script
python train_and_visualize.py

# 4. Open the visualization
open visualization.html  # macOS
# or
xdg-open visualization.html  # Linux
```

## Complete Example: End-to-End Workflow

Here's a complete example using all advanced features:

```python
#!/usr/bin/env python3
"""
Complete workflow example using all advanced features.
"""

import requests
import time
from pathlib import Path

# Configuration
API_URL = "http://localhost:8000"
DATA_DIR = Path("./data")
MODEL_FILE = Path("./models/complete_model.pkl")

def main():
    print("=== TP Packaging NG20 - Complete Workflow ===\n")

    # 1. Fetch documents using CLI
    print("Step 1: Fetching documents...")
    import subprocess
    subprocess.run([
        "ng20", "fetch", "sci.space", "20", str(DATA_DIR)
    ])

    # 2. Train model using CLI
    print("\nStep 2: Training LDA model...")
    MODEL_FILE.parent.mkdir(exist_ok=True)
    subprocess.run([
        "ng20", "train",
        str(DATA_DIR), str(MODEL_FILE),
        "--n-topics", "10"
    ])

    # 3. Describe document using CLI
    print("\nStep 3: Describing a document...")
    subprocess.run([
        "ng20", "describe",
        str(DATA_DIR / "sci.space" / "0.txt"),
        str(MODEL_FILE)
    ])

    # 4. Use API to train another model
    print("\nStep 4: Training model via API...")
    docs = []
    for i in range(5):
        doc_path = DATA_DIR / "sci.space" / f"{i}.txt"
        if doc_path.exists():
            docs.append(doc_path.read_text())

    train_response = requests.post(f"{API_URL}/train", json={
        "documents": docs,
        "n_topics": 5,
        "max_features": 200
    })

    model_id = train_response.json()["model_id"]
    print(f"API Model ID: {model_id}")

    # 5. Visualize a document
    print("\nStep 5: Creating visualization...")
    viz_response = requests.post(f"{API_URL}/visualize", json={
        "document": docs[0],
        "model_id": model_id
    })

    viz_file = Path("topic_visualization.html")
    viz_file.write_text(viz_response.text)
    print(f"Visualization saved to {viz_file}")

    # 6. Run pytest
    print("\nStep 6: Running tests...")
    subprocess.run(["pytest", "-v"])

    print("\n=== Workflow Complete! ===")

if __name__ == "__main__":
    main()
```

Save this as `complete_workflow.py` and run:

```bash
# Start API first
ng20-api &

# Wait for API to start
sleep 2

# Run the workflow
python complete_workflow.py
```

## Summary

This package now includes:

✅ **Unified CLI** with Typer (subcommands, autocompletion, validation)
✅ **49 passing tests** with pytest and hypothesis
✅ **REST API** with FastAPI (train, describe, visualize)
✅ **Interactive visualizations** with Plotly
✅ **Property-based testing** for robust validation
✅ **Rich output** for beautiful terminal UI
✅ **Backward compatibility** with original commands

All features are fully documented, tested, and production-ready!
