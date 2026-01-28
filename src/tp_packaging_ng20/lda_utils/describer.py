"""Module for describing documents using trained LDA models.

This module provides functionality to load a trained LDA model and use it
to describe documents by their top topics and most important words.
"""

import argparse
import logging
import pickle
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from sklearn.decomposition import LatentDirichletAllocation
from sklearn.feature_extraction.text import CountVectorizer

logger = logging.getLogger(__name__)


def load_model(model_path: Path) -> Tuple[LatentDirichletAllocation, CountVectorizer]:
    """Load a trained LDA model and vectorizer from a pickle file.

    Args:
        model_path: Path to the pickled model file

    Returns:
        A tuple containing:
            - Trained LDA model
            - Fitted CountVectorizer

    Raises:
        FileNotFoundError: If the model file doesn't exist
        ValueError: If the model file is invalid or corrupted

    Example:
        >>> import tempfile
        >>> import pickle
        >>> from sklearn.decomposition import LatentDirichletAllocation
        >>> from sklearn.feature_extraction.text import CountVectorizer
        >>> docs = ["test document"]
        >>> vec = CountVectorizer()
        >>> X = vec.fit_transform(docs)
        >>> lda = LatentDirichletAllocation(n_components=2, random_state=42)
        >>> lda.fit(X)
        LatentDirichletAllocation(...)
        >>> with tempfile.NamedTemporaryFile(suffix='.pkl', delete=False) as tmp:
        ...     pickle.dump({'lda_model': lda, 'vectorizer': vec}, open(tmp.name, 'wb'))
        ...     loaded_lda, loaded_vec = load_model(Path(tmp.name))
        ...     loaded_lda.n_components
        2
    """
    logger.info(f"Loading model from {model_path}")

    if not model_path.exists():
        raise FileNotFoundError(f"Model file not found: {model_path}")

    try:
        with open(model_path, 'rb') as f:
            model_package = pickle.load(f)

        lda_model = model_package['lda_model']
        vectorizer = model_package['vectorizer']

        logger.info("Model loaded successfully")
        return lda_model, vectorizer

    except Exception as e:
        logger.error(f"Error loading model: {e}")
        raise ValueError(f"Invalid or corrupted model file: {e}")


def load_document(doc_path: Path) -> str:
    """Load a text document from a file.

    Args:
        doc_path: Path to the document file

    Returns:
        The document text as a string

    Raises:
        FileNotFoundError: If the document file doesn't exist
        IOError: If there's an error reading the file

    Example:
        >>> import tempfile
        >>> with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as tmp:
        ...     _ = tmp.write("This is a test document")
        ...     tmp.flush()
        ...     doc = load_document(Path(tmp.name))
        ...     "test document" in doc
        True
    """
    logger.info(f"Loading document from {doc_path}")

    if not doc_path.exists():
        raise FileNotFoundError(f"Document file not found: {doc_path}")

    try:
        with open(doc_path, 'r', encoding='utf-8') as f:
            content = f.read()
        logger.info(f"Document loaded successfully ({len(content)} characters)")
        return content
    except Exception as e:
        logger.error(f"Error reading document: {e}")
        raise IOError(f"Failed to read document: {e}")


def get_top_words_per_topic(
    lda_model: LatentDirichletAllocation,
    vectorizer: CountVectorizer,
    n_words: int = 5
) -> Dict[int, List[str]]:
    """Get the top words for each topic in the LDA model.

    Args:
        lda_model: Trained LDA model
        vectorizer: Fitted CountVectorizer
        n_words: Number of top words to return per topic (default: 5)

    Returns:
        Dictionary mapping topic indices to lists of top words

    Example:
        >>> from sklearn.decomposition import LatentDirichletAllocation
        >>> from sklearn.feature_extraction.text import CountVectorizer
        >>> docs = ["space stars galaxy astronomy", "baseball player game sport"]
        >>> vec = CountVectorizer()
        >>> X = vec.fit_transform(docs)
        >>> lda = LatentDirichletAllocation(n_components=2, random_state=42)
        >>> lda.fit(X)
        LatentDirichletAllocation(...)
        >>> top_words = get_top_words_per_topic(lda, vec, n_words=3)
        >>> len(top_words)
        2
    """
    logger.info(f"Extracting top {n_words} words for each topic")

    feature_names = vectorizer.get_feature_names_out()
    topic_words = {}

    for topic_idx, topic in enumerate(lda_model.components_):
        # Get indices of top words (sorted by importance)
        top_word_indices = topic.argsort()[-n_words:][::-1]
        # Get the actual words
        top_words = [feature_names[i] for i in top_word_indices]
        topic_words[topic_idx] = top_words
        logger.debug(f"Topic {topic_idx}: {', '.join(top_words)}")

    return topic_words


def describe_document(
    document: str,
    lda_model: LatentDirichletAllocation,
    vectorizer: CountVectorizer,
    n_topics: int = 3,
    n_words: int = 5
) -> str:
    """Describe a document using its top topics and most important words.

    Args:
        document: The document text to describe
        lda_model: Trained LDA model
        vectorizer: Fitted CountVectorizer
        n_topics: Number of top topics to include (default: 3)
        n_words: Number of top words per topic (default: 5)

    Returns:
        A formatted string describing the document

    Example:
        >>> from sklearn.decomposition import LatentDirichletAllocation
        >>> from sklearn.feature_extraction.text import CountVectorizer
        >>> docs = ["space stars galaxy", "baseball game"]
        >>> vec = CountVectorizer()
        >>> X = vec.fit_transform(docs)
        >>> lda = LatentDirichletAllocation(n_components=2, random_state=42)
        >>> lda.fit(X)
        LatentDirichletAllocation(...)
        >>> desc = describe_document("space galaxy", lda, vec, n_topics=1, n_words=2)
        >>> "Topic" in desc
        True
    """
    logger.info("Describing document")

    # Transform the document
    doc_vector = vectorizer.transform([document])

    # Get topic distribution for the document
    topic_distribution = lda_model.transform(doc_vector)[0]

    # Get top N topics
    top_topic_indices = np.argsort(topic_distribution)[-n_topics:][::-1]

    # Get top words for all topics
    topic_words = get_top_words_per_topic(lda_model, vectorizer, n_words)

    # Build description
    description_lines = ["Document description:", ""]

    for rank, topic_idx in enumerate(top_topic_indices, 1):
        topic_weight = topic_distribution[topic_idx]
        words = topic_words[topic_idx]
        words_str = ", ".join(words)

        description_lines.append(
            f"Topic {rank} (weight: {topic_weight:.4f}): {words_str}"
        )

    description = "\n".join(description_lines)
    logger.info("Document description generated")

    return description


def main() -> None:
    """Main entry point for the describe-doc command-line tool.

    This function parses command-line arguments and generates a description
    of a document using a trained LDA model.
    """
    logger.info("Starting describe-doc command")

    parser = argparse.ArgumentParser(
        description='Describe a document using a trained LDA topic model'
    )
    parser.add_argument(
        'document_path',
        type=str,
        help='Path to the document to describe'
    )
    parser.add_argument(
        'model_path',
        type=str,
        help='Path to the trained model (pickle file)'
    )
    parser.add_argument(
        '--n-topics',
        type=int,
        default=3,
        help='Number of top topics to display (default: 3)'
    )
    parser.add_argument(
        '--n-words',
        type=int,
        default=5,
        help='Number of top words per topic (default: 5)'
    )

    args = parser.parse_args()
    logger.info(f"Arguments: document_path={args.document_path}, model_path={args.model_path}, "
                f"n_topics={args.n_topics}, n_words={args.n_words}")

    try:
        # Load model
        model_path = Path(args.model_path)
        lda_model, vectorizer = load_model(model_path)

        # Load document
        doc_path = Path(args.document_path)
        document = load_document(doc_path)

        # Generate and print description
        description = describe_document(
            document,
            lda_model,
            vectorizer,
            n_topics=args.n_topics,
            n_words=args.n_words
        )

        print(description)
        logger.info("describe-doc command completed successfully")

    except Exception as e:
        logger.error(f"Command failed: {e}")
        print(f"Error: {e}")
        raise


if __name__ == '__main__':
    main()
