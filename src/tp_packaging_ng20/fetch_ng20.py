"""Module for fetching documents from the 20 Newsgroups dataset.

This module provides functionality to download and save documents from
specific categories of the 20 Newsgroups dataset.
"""

import argparse
import logging
from pathlib import Path
from typing import List

from sklearn.datasets import fetch_20newsgroups

logger = logging.getLogger(__name__)


def fetch_documents(category: str, n_documents: int) -> List[str]:
    """Fetch documents from a specific category of the 20 Newsgroups dataset.

    Args:
        category: The category name from 20 Newsgroups dataset
                 (e.g., 'sci.space', 'rec.sport.baseball')
        n_documents: Number of documents to fetch from the category

    Returns:
        A list of document texts (strings)

    Raises:
        ValueError: If the category is not found or n_documents is invalid

    Example:
        >>> docs = fetch_documents('sci.space', 5)
        >>> len(docs) <= 5
        True
    """
    logger.info(f"Fetching documents from category: {category}, count: {n_documents}")

    if n_documents <= 0:
        raise ValueError("n_documents must be positive")

    try:
        # Fetch data for the specific category
        newsgroups = fetch_20newsgroups(
            subset='all',
            categories=[category],
            remove=('headers', 'footers', 'quotes')
        )

        # Get the first N documents
        documents = newsgroups.data[:n_documents]
        logger.info(f"Successfully fetched {len(documents)} documents")

        return documents

    except Exception as e:
        logger.error(f"Error fetching documents: {e}")
        raise


def save_documents(documents: List[str], output_dir: Path, category: str) -> None:
    """Save documents to individual text files.

    Args:
        documents: List of document texts to save
        output_dir: Base output directory path
        category: Category name (used to create subdirectory)

    Raises:
        IOError: If there's an error creating directories or writing files

    Example:
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as tmpdir:
        ...     docs = ["Hello world", "Second document"]
        ...     save_documents(docs, Path(tmpdir), "test.category")
        ...     len(list(Path(tmpdir).glob("test.category/*.txt")))
        2
    """
    logger.info(f"Saving documents to {output_dir}/{category}")

    # Create the category subdirectory
    category_dir = output_dir / category
    category_dir.mkdir(parents=True, exist_ok=True)

    # Save each document as i.txt
    for i, doc in enumerate(documents):
        file_path = category_dir / f"{i}.txt"
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(doc)
            logger.debug(f"Saved document {i} to {file_path}")
        except IOError as e:
            logger.error(f"Error saving document {i}: {e}")
            raise

    logger.info(f"Successfully saved {len(documents)} documents to {category_dir}")


def main() -> None:
    """Main entry point for the fetch-ng20 command-line tool.

    This function parses command-line arguments and orchestrates the
    fetching and saving of documents from the 20 Newsgroups dataset.
    """
    logger.info("Starting fetch-ng20 command")

    parser = argparse.ArgumentParser(
        description='Fetch documents from 20 Newsgroups dataset and save them to files'
    )
    parser.add_argument(
        'category',
        type=str,
        help='Category name from 20 Newsgroups (e.g., sci.space, rec.sport.baseball)'
    )
    parser.add_argument(
        'n_documents',
        type=int,
        help='Number of documents to fetch'
    )
    parser.add_argument(
        'output_dir',
        type=str,
        help='Output directory path'
    )

    args = parser.parse_args()
    logger.info(f"Arguments: category={args.category}, n_documents={args.n_documents}, "
                f"output_dir={args.output_dir}")

    try:
        # Fetch documents
        documents = fetch_documents(args.category, args.n_documents)

        # Save documents
        output_path = Path(args.output_dir)
        save_documents(documents, output_path, args.category)

        print(f"Successfully fetched and saved {len(documents)} documents to "
              f"{output_path / args.category}")
        logger.info("fetch-ng20 command completed successfully")

    except Exception as e:
        logger.error(f"Command failed: {e}")
        print(f"Error: {e}")
        raise


if __name__ == '__main__':
    main()
