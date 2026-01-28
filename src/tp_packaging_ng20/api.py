"""FastAPI HTTP API for LDA topic modeling.

This module provides a REST API for:
- Training LDA models
- Describing documents
- Visualizing document topics
"""

import logging
import pickle
import tempfile
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, Field

from tp_packaging_ng20.lda_utils.trainer import train_lda_model, save_model
from tp_packaging_ng20.lda_utils.describer import (
    load_model,
    get_top_words_per_topic,
    describe_document as describe_doc_func,
)

logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="TP Packaging NG20 API",
    description="REST API for LDA topic modeling on text documents",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)


# Pydantic models for request/response
class TrainRequest(BaseModel):
    """Request model for training LDA."""

    documents: List[str] = Field(..., min_length=2, description="List of document texts")
    n_topics: int = Field(10, ge=1, le=100, description="Number of topics")
    max_features: int = Field(1000, ge=10, description="Maximum number of features")
    random_state: int = Field(42, description="Random seed")


class TrainResponse(BaseModel):
    """Response model for training."""

    message: str
    n_documents: int
    n_topics: int
    max_features: int
    model_id: str


class DescribeRequest(BaseModel):
    """Request model for describing a document."""

    document: str = Field(..., min_length=1, description="Document text to describe")
    model_id: str = Field(..., description="Model identifier")
    n_topics: int = Field(3, ge=1, le=20, description="Number of top topics")
    n_words: int = Field(5, ge=1, le=20, description="Number of top words per topic")


class TopicInfo(BaseModel):
    """Information about a single topic."""

    topic_id: int
    weight: float
    top_words: List[str]


class DescribeResponse(BaseModel):
    """Response model for document description."""

    document_preview: str
    topics: List[TopicInfo]


class VisualizationRequest(BaseModel):
    """Request model for visualization."""

    document: str = Field(..., description="Document text to visualize")
    model_id: str = Field(..., description="Model identifier")
    n_topics: Optional[int] = Field(None, description="Number of topics to show (None = all)")


# In-memory storage for models (in production, use a database or file storage)
models_storage: Dict[str, Dict] = {}


@app.get("/", response_class=HTMLResponse)
async def root():
    """Root endpoint with API information."""
    html_content = """
    <html>
        <head>
            <title>TP Packaging NG20 API</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; }
                h1 { color: #333; }
                a { color: #0066cc; text-decoration: none; }
                a:hover { text-decoration: underline; }
                .endpoint { margin: 20px 0; padding: 15px; background: #f5f5f5; border-radius: 5px; }
            </style>
        </head>
        <body>
            <h1>TP Packaging NG20 API</h1>
            <p>REST API for LDA topic modeling on text documents</p>

            <div class="endpoint">
                <h2>Available Endpoints:</h2>
                <ul>
                    <li><a href="/docs">📚 Interactive API Documentation (Swagger UI)</a></li>
                    <li><a href="/redoc">📖 Alternative Documentation (ReDoc)</a></li>
                    <li><strong>POST /train</strong> - Train a new LDA model</li>
                    <li><strong>POST /describe</strong> - Describe a document using a trained model</li>
                    <li><strong>POST /visualize</strong> - Generate topic visualization for a document</li>
                    <li><strong>GET /health</strong> - API health check</li>
                </ul>
            </div>

            <p><strong>Version:</strong> 0.1.0</p>
        </body>
    </html>
    """
    return HTMLResponse(content=html_content)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "models_loaded": len(models_storage),
        "version": "0.1.0"
    }


@app.post("/train", response_model=TrainResponse)
async def train_model(request: TrainRequest):
    """Train a new LDA model on provided documents.

    Args:
        request: Training parameters and documents

    Returns:
        Training results with model ID

    Example:
        ```
        POST /train
        {
            "documents": ["doc1 text", "doc2 text"],
            "n_topics": 10,
            "max_features": 1000
        }
        ```
    """
    logger.info(f"Training model: {len(request.documents)} docs, "
                f"{request.n_topics} topics")

    try:
        # Train the model
        lda_model, vectorizer = train_lda_model(
            request.documents,
            n_topics=request.n_topics,
            max_features=request.max_features,
            random_state=request.random_state
        )

        # Generate model ID
        import uuid
        model_id = str(uuid.uuid4())

        # Store model
        models_storage[model_id] = {
            'lda_model': lda_model,
            'vectorizer': vectorizer,
            'n_documents': len(request.documents),
            'n_topics': request.n_topics,
            'max_features': request.max_features,
        }

        logger.info(f"Model trained successfully: {model_id}")

        return TrainResponse(
            message="Model trained successfully",
            n_documents=len(request.documents),
            n_topics=request.n_topics,
            max_features=request.max_features,
            model_id=model_id
        )

    except Exception as e:
        logger.error(f"Training failed: {e}")
        raise HTTPException(status_code=500, detail=f"Training failed: {str(e)}")


@app.post("/describe", response_model=DescribeResponse)
async def describe_document(request: DescribeRequest):
    """Describe a document using a trained LDA model.

    Args:
        request: Document text and model parameters

    Returns:
        Document description with topics and weights

    Example:
        ```
        POST /describe
        {
            "document": "space rocket launch",
            "model_id": "uuid-here",
            "n_topics": 3,
            "n_words": 5
        }
        ```
    """
    logger.info(f"Describing document with model: {request.model_id}")

    # Check if model exists
    if request.model_id not in models_storage:
        raise HTTPException(status_code=404, detail="Model not found")

    try:
        model_data = models_storage[request.model_id]
        lda_model = model_data['lda_model']
        vectorizer = model_data['vectorizer']

        # Transform document
        doc_vector = vectorizer.transform([request.document])
        topic_distribution = lda_model.transform(doc_vector)[0]

        # Get top N topics
        top_topic_indices = np.argsort(topic_distribution)[-request.n_topics:][::-1]

        # Get top words for all topics
        topic_words_dict = get_top_words_per_topic(lda_model, vectorizer, request.n_words)

        # Build response
        topics = []
        for topic_idx in top_topic_indices:
            topics.append(TopicInfo(
                topic_id=int(topic_idx),
                weight=float(topic_distribution[topic_idx]),
                top_words=topic_words_dict[topic_idx]
            ))

        # Document preview (first 100 chars)
        preview = request.document[:100]
        if len(request.document) > 100:
            preview += "..."

        return DescribeResponse(
            document_preview=preview,
            topics=topics
        )

    except Exception as e:
        logger.error(f"Description failed: {e}")
        raise HTTPException(status_code=500, detail=f"Description failed: {str(e)}")


@app.post("/visualize", response_class=HTMLResponse)
async def visualize_document(request: VisualizationRequest):
    """Generate an interactive visualization of document topics.

    Args:
        request: Document text and model ID

    Returns:
        HTML page with interactive Plotly visualization

    Example:
        ```
        POST /visualize
        {
            "document": "space rocket launch mission",
            "model_id": "uuid-here",
            "n_topics": 5
        }
        ```
    """
    logger.info(f"Visualizing document with model: {request.model_id}")

    # Check if model exists
    if request.model_id not in models_storage:
        raise HTTPException(status_code=404, detail="Model not found")

    try:
        model_data = models_storage[request.model_id]
        lda_model = model_data['lda_model']
        vectorizer = model_data['vectorizer']

        # Transform document
        doc_vector = vectorizer.transform([request.document])
        topic_distribution = lda_model.transform(doc_vector)[0]

        # Get number of topics to show
        n_topics_to_show = request.n_topics if request.n_topics else len(topic_distribution)
        top_topic_indices = np.argsort(topic_distribution)[-n_topics_to_show:][::-1]

        # Get top words for topics
        topic_words_dict = get_top_words_per_topic(lda_model, vectorizer, n_words=5)

        # Prepare data for visualization
        topic_labels = []
        weights = []

        for topic_idx in top_topic_indices:
            words = ", ".join(topic_words_dict[topic_idx])
            topic_labels.append(f"Topic {topic_idx}<br>{words}")
            weights.append(topic_distribution[topic_idx])

        # Create bar chart
        fig = go.Figure(data=[
            go.Bar(
                x=topic_labels,
                y=weights,
                marker_color='lightblue',
                text=[f"{w:.4f}" for w in weights],
                textposition='auto',
            )
        ])

        fig.update_layout(
            title="Document Topic Distribution",
            xaxis_title="Topics (with top 5 words)",
            yaxis_title="Topic Weight",
            height=500,
            template="plotly_white"
        )

        # Create pie chart
        fig_pie = go.Figure(data=[
            go.Pie(
                labels=topic_labels,
                values=weights,
                textinfo='label+percent',
            )
        ])

        fig_pie.update_layout(
            title="Topic Proportions",
            height=500
        )

        # Generate HTML with both visualizations
        html_content = f"""
        <html>
            <head>
                <title>Document Topic Visualization</title>
                <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
                <style>
                    body {{ font-family: Arial, sans-serif; margin: 20px; }}
                    h1 {{ color: #333; }}
                    .chart-container {{ margin: 30px 0; }}
                    .document-preview {{
                        background: #f5f5f5;
                        padding: 15px;
                        border-radius: 5px;
                        margin: 20px 0;
                        max-height: 200px;
                        overflow-y: auto;
                    }}
                </style>
            </head>
            <body>
                <h1>Document Topic Visualization</h1>

                <div class="document-preview">
                    <h3>Document Preview:</h3>
                    <p>{request.document[:500]}{"..." if len(request.document) > 500 else ""}</p>
                </div>

                <div class="chart-container">
                    <h2>Bar Chart</h2>
                    {fig.to_html(include_plotlyjs=False, div_id="bar-chart")}
                </div>

                <div class="chart-container">
                    <h2>Pie Chart</h2>
                    {fig_pie.to_html(include_plotlyjs=False, div_id="pie-chart")}
                </div>
            </body>
        </html>
        """

        return HTMLResponse(content=html_content)

    except Exception as e:
        logger.error(f"Visualization failed: {e}")
        raise HTTPException(status_code=500, detail=f"Visualization failed: {str(e)}")


@app.get("/models")
async def list_models():
    """List all trained models in memory.

    Returns:
        Dictionary of model IDs and their metadata
    """
    models_info = {}
    for model_id, model_data in models_storage.items():
        models_info[model_id] = {
            'n_documents': model_data['n_documents'],
            'n_topics': model_data['n_topics'],
            'max_features': model_data['max_features'],
        }

    return {
        "total_models": len(models_storage),
        "models": models_info
    }


def start_api(host: str = "0.0.0.0", port: int = 8000):
    """Start the FastAPI server.

    Args:
        host: Host to bind to (default: 0.0.0.0)
        port: Port to bind to (default: 8000)
    """
    import uvicorn
    logger.info(f"Starting API server on {host}:{port}")
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    start_api()
