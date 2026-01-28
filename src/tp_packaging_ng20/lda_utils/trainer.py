"""Module for training LDA topic models.

This module provides functionality to train Latent Dirichlet Allocation (LDA)
models on text documents and save them as pickle files.
"""

import argparse
import logging
import pickle
from pathlib import Path
from typing import List, Tuple

from sklearn.decomposition import LatentDirichletAllocation
from sklearn.feature_extraction.text import CountVectorizer

logger = logging.getLogger(__name__)


def load_text_files(input_dir: Path) -> Tuple[List[str], List[Path]]:
    """Load all text files recursively from a directory.

    Args:
        input_dir: Path to the directory containing text files

    Returns:
        A tuple containing:
            - List of document texts (strings)
            - List of corresponding file paths

    Raises:
        ValueError: If no text files are found in the directory

    Example:
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmpdir:
        ...     tmppath = Path(tmpdir)
        ...     (tmppath / "test.txt").write_text("Hello world")
        ...     docs, paths = load_text_files(tmppath)
        ...     len(docs)
        11
        1
    """
    logger.info(f"Loading text files from {input_dir}")

    documents = []
    file_paths = []

    # Recursively find all .txt files
    txt_files = list(input_dir.rglob("*.txt"))

    if not txt_files:
        raise ValueError(f"No .txt files found in {input_dir}")

    logger.info(f"Found {len(txt_files)} text files")

    for file_path in txt_files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                documents.append(content)
                file_paths.append(file_path)
                logger.debug(f"Loaded {file_path}")
        except Exception as e:
            logger.warning(f"Error reading {file_path}: {e}")
            continue

    logger.info(f"Successfully loaded {len(documents)} documents")
    return documents, file_paths


def train_lda_model(
    documents: List[str],
    n_topics: int = 10,
    max_features: int = 1000,
    random_state: int = 42
) -> Tuple[LatentDirichletAllocation, CountVectorizer]:
    """Train an LDA topic model on the provided documents.

    Args:
        documents: List of document texts to train on
        n_topics: Number of topics to discover (default: 10)
        max_features: Maximum number of features for the vectorizer (default: 1000)
        random_state: Random seed for reproducibility (default: 42)

    Returns:
        A tuple containing:
            - Trained LDA model
            - Fitted CountVectorizer

    Example:
        >>> docs = ["This is about space and astronomy",
        ...         "Baseball is a great sport",
        ...         "The stars and planets are fascinating"]
        >>> lda, vectorizer = train_lda_model(docs, n_topics=2, max_features=50)
        >>> lda.n_components
        2
    """
    logger.info(f"Training LDA model with {n_topics} topics on {len(documents)} documents")

    # Create a CountVectorizer to convert text to term-document matrix
    vectorizer = CountVectorizer(
        max_features=max_features,
        stop_words='english',
        min_df=1  # Changed from 2 to 1 to allow single documents
    )

    # Transform documents to term-document matrix
    logger.info("Vectorizing documents")
    doc_term_matrix = vectorizer.fit_transform(documents)
    logger.info(f"Created term-document matrix with shape {doc_term_matrix.shape}")

    # Train LDA model
    logger.info("Training LDA model")
    lda = LatentDirichletAllocation(
        n_components=n_topics,
        random_state=random_state,
        max_iter=10,
        learning_method='online'
    )

    lda.fit(doc_term_matrix)
    logger.info("LDA model training completed")

    return lda, vectorizer


def save_model(
    lda_model: LatentDirichletAllocation,
    vectorizer: CountVectorizer,
    output_path: Path
) -> None:
    """Save the trained LDA model and vectorizer as a pickle file.

    Args:
        lda_model: Trained LDA model
        vectorizer: Fitted CountVectorizer
        output_path: Path where the model should be saved

    Raises:
        IOError: If there's an error saving the model

    Example:
        >>> import tempfile
        >>> from sklearn.decomposition import LatentDirichletAllocation
        >>> from sklearn.feature_extraction.text import CountVectorizer
        >>> docs = ["test document one", "test document two"]
        >>> vec = CountVectorizer()
        >>> X = vec.fit_transform(docs)
        >>> lda = LatentDirichletAllocation(n_components=2, random_state=42)
        >>> lda.fit(X)
        LatentDirichletAllocation(...)
        >>> with tempfile.NamedTemporaryFile(suffix='.pkl', delete=False) as tmp:
        ...     save_model(lda, vec, Path(tmp.name))
        ...     Path(tmp.name).exists()
        True
    """
    logger.info(f"Saving model to {output_path}")

    # Create output directory if it doesn't exist
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Package both model and vectorizer together
    model_package = {
        'lda_model': lda_model,
        'vectorizer': vectorizer
    }

    try:
        with open(output_path, 'wb') as f:
            pickle.dump(model_package, f)
        logger.info(f"Model successfully saved to {output_path}")
    except Exception as e:
        logger.error(f"Error saving model: {e}")
        raise IOError(f"Failed to save model: {e}")


def main() -> None:
    """Main entry point for the train-lda command-line tool.

    This function parses command-line arguments and orchestrates the
    training of an LDA model on text documents.
    """
    logger.info("Starting train-lda command")

    parser = argparse.ArgumentParser(
        description='Train an LDA topic model on text documents'
    )
    parser.add_argument(
        'input_dir',
        type=str,
        help='Path to directory containing text files'
    )
    parser.add_argument(
        'output_model',
        type=str,
        help='Path where the trained model (pickle) will be saved'
    )
    parser.add_argument(
        '--n-topics',
        type=int,
        default=10,
        help='Number of topics to discover (default: 10)'
    )
    parser.add_argument(
        '--max-features',
        type=int,
        default=1000,
        help='Maximum number of features for vectorizer (default: 1000)'
    )

    args = parser.parse_args()
    logger.info(f"Arguments: input_dir={args.input_dir}, output_model={args.output_model}, "
                f"n_topics={args.n_topics}, max_features={args.max_features}")

    try:
        # Load documents
        input_path = Path(args.input_dir)
        documents, _ = load_text_files(input_path)

        # Train model
        lda_model, vectorizer = train_lda_model(
            documents,
            n_topics=args.n_topics,
            max_features=args.max_features
        )

        # Save model
        output_path = Path(args.output_model)
        save_model(lda_model, vectorizer, output_path)

        print(f"Successfully trained LDA model with {args.n_topics} topics on "
              f"{len(documents)} documents")
        print(f"Model saved to {output_path}")
        logger.info("train-lda command completed successfully")

    except Exception as e:
        logger.error(f"Command failed: {e}")
        print(f"Error: {e}")
        raise


if __name__ == '__main__':
    main()
