"""Unified CLI using Typer with subcommands.

This module provides a single command-line interface with subcommands for all
package functionality, using Typer for automatic documentation, type checking,
and autocompletion.
"""

import logging
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from tp_packaging_ng20.fetch_ng20 import fetch_documents, save_documents
from tp_packaging_ng20.line_counter import count_lines_in_file
from tp_packaging_ng20.lda_utils.trainer import load_text_files, train_lda_model, save_model
from tp_packaging_ng20.lda_utils.describer import load_model, load_document, describe_document

logger = logging.getLogger(__name__)
console = Console()

# Create the main Typer app
app = typer.Typer(
    name="ng20",
    help="TP Packaging NG20 - Tools for 20 Newsgroups dataset and LDA topic modeling",
    add_completion=True,
    rich_markup_mode="rich",
)


@app.command(name="fetch")
def fetch_command(
    category: str = typer.Argument(
        ...,
        help="Category name from 20 Newsgroups (e.g., sci.space, rec.sport.baseball)"
    ),
    n_documents: int = typer.Argument(
        ...,
        help="Number of documents to fetch",
        min=1
    ),
    output_dir: Path = typer.Argument(
        ...,
        help="Output directory path",
        file_okay=False,
        dir_okay=True,
    ),
) -> None:
    """Fetch documents from 20 Newsgroups dataset.

    Downloads N documents from a specific category and saves them as text files
    in OUTPUT_DIR/CATEGORY/.

    Example:
        ng20 fetch sci.space 10 ./data
    """
    logger.info(f"Fetch command: category={category}, n_documents={n_documents}, "
                f"output_dir={output_dir}")

    try:
        with console.status(f"[bold green]Fetching {n_documents} documents from {category}..."):
            documents = fetch_documents(category, n_documents)

        console.print(f"✓ Fetched {len(documents)} documents", style="bold green")

        with console.status(f"[bold blue]Saving documents to {output_dir / category}..."):
            save_documents(documents, output_dir, category)

        console.print(f"✓ Successfully saved documents to {output_dir / category}",
                     style="bold green")

    except Exception as e:
        console.print(f"✗ Error: {e}", style="bold red")
        logger.error(f"Fetch command failed: {e}")
        raise typer.Exit(code=1)


@app.command(name="train")
def train_command(
    input_dir: Path = typer.Argument(
        ...,
        help="Path to directory containing text files",
        exists=True,
        file_okay=False,
        dir_okay=True,
    ),
    output_model: Path = typer.Argument(
        ...,
        help="Path where the trained model (pickle) will be saved",
        dir_okay=False,
    ),
    n_topics: int = typer.Option(
        10,
        "--n-topics", "-t",
        help="Number of topics to discover",
        min=1,
        max=100,
    ),
    max_features: int = typer.Option(
        1000,
        "--max-features", "-f",
        help="Maximum number of features for vectorizer",
        min=10,
    ),
) -> None:
    """Train an LDA topic model on text documents.

    Loads all .txt files recursively from INPUT_DIR, trains an LDA model,
    and saves it as a pickle file to OUTPUT_MODEL.

    Example:
        ng20 train ./data ./models/model.pkl --n-topics 10 --max-features 1000
    """
    logger.info(f"Train command: input_dir={input_dir}, output_model={output_model}, "
                f"n_topics={n_topics}, max_features={max_features}")

    try:
        with console.status(f"[bold blue]Loading text files from {input_dir}..."):
            documents, _ = load_text_files(input_dir)

        console.print(f"✓ Loaded {len(documents)} documents", style="bold green")

        with console.status(f"[bold blue]Training LDA model with {n_topics} topics..."):
            lda_model, vectorizer = train_lda_model(
                documents,
                n_topics=n_topics,
                max_features=max_features
            )

        console.print(f"✓ Model trained successfully", style="bold green")

        with console.status(f"[bold blue]Saving model to {output_model}..."):
            save_model(lda_model, vectorizer, output_model)

        console.print(f"✓ Model saved to {output_model}", style="bold green")

        # Display summary table
        table = Table(title="Training Summary", show_header=True)
        table.add_column("Parameter", style="cyan")
        table.add_column("Value", style="magenta")
        table.add_row("Documents", str(len(documents)))
        table.add_row("Topics", str(n_topics))
        table.add_row("Max Features", str(max_features))
        table.add_row("Model Path", str(output_model))
        console.print(table)

    except Exception as e:
        console.print(f"✗ Error: {e}", style="bold red")
        logger.error(f"Train command failed: {e}")
        raise typer.Exit(code=1)


@app.command(name="describe")
def describe_command(
    document_path: Path = typer.Argument(
        ...,
        help="Path to the document to describe",
        exists=True,
        file_okay=True,
        dir_okay=False,
    ),
    model_path: Path = typer.Argument(
        ...,
        help="Path to the trained model (pickle file)",
        exists=True,
        file_okay=True,
        dir_okay=False,
    ),
    n_topics: int = typer.Option(
        3,
        "--n-topics", "-t",
        help="Number of top topics to display",
        min=1,
        max=20,
    ),
    n_words: int = typer.Option(
        5,
        "--n-words", "-w",
        help="Number of top words per topic",
        min=1,
        max=20,
    ),
) -> None:
    """Describe a document using a trained LDA model.

    Analyzes a document and displays its top topics with the most important words.

    Example:
        ng20 describe ./data/sci.space/0.txt ./models/model.pkl -t 3 -w 5
    """
    logger.info(f"Describe command: document_path={document_path}, model_path={model_path}, "
                f"n_topics={n_topics}, n_words={n_words}")

    try:
        with console.status(f"[bold blue]Loading model from {model_path}..."):
            lda_model, vectorizer = load_model(model_path)

        with console.status(f"[bold blue]Loading document from {document_path}..."):
            document = load_document(document_path)

        console.print(f"✓ Model and document loaded", style="bold green")

        description = describe_document(
            document,
            lda_model,
            vectorizer,
            n_topics=n_topics,
            n_words=n_words
        )

        console.print("\n" + description + "\n", style="bold")

    except Exception as e:
        console.print(f"✗ Error: {e}", style="bold red")
        logger.error(f"Describe command failed: {e}")
        raise typer.Exit(code=1)


@app.command(name="count")
def count_command(
    file_path: Path = typer.Argument(
        ...,
        help="Path to the file",
        exists=True,
        file_okay=True,
        dir_okay=False,
    ),
    verbose: bool = typer.Option(
        False,
        "--verbose", "-v",
        help="Show detailed output"
    ),
) -> None:
    """Count the number of lines in a file.

    Counts and displays the total number of lines in the specified file.

    Example:
        ng20 count ./data/sci.space/0.txt
        ng20 count ./data/sci.space/0.txt --verbose
    """
    logger.info(f"Count command: file_path={file_path}")

    try:
        line_count = count_lines_in_file(file_path)

        if verbose:
            console.print(f"File: {file_path}", style="cyan")
            console.print(f"Lines: {line_count}", style="bold green")
        else:
            console.print(str(line_count))

    except Exception as e:
        console.print(f"✗ Error: {e}", style="bold red")
        logger.error(f"Count command failed: {e}")
        raise typer.Exit(code=1)


@app.command(name="version")
def version_command() -> None:
    """Display version information."""
    from tp_packaging_ng20 import __version__, __author__

    console.print(f"[bold cyan]TP Packaging NG20[/bold cyan] version [bold green]{__version__}[/bold green]")
    console.print(f"Author: {__author__}")


def main() -> None:
    """Entry point for the unified CLI."""
    logger.info("Starting unified CLI")
    app()


if __name__ == "__main__":
    main()
