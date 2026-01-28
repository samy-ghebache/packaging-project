"""Unit tests for fetch_ng20 module."""

import tempfile
from pathlib import Path

import pytest

from src.tp_packaging_ng20.fetch_ng20 import fetch_documents, save_documents

class TestFetchDocuments:
    """Test suite for fetch_documents function."""

    def test_fetch_valid_category(self):
        """Test fetching documents from a valid category."""
        docs = fetch_documents('sci.space', 5)
        assert isinstance(docs, list)
        assert len(docs) <= 5
        assert all(isinstance(doc, str) for doc in docs)

    def test_fetch_different_counts(self):
        """Test fetching different numbers of documents."""
        docs_5 = fetch_documents('sci.space', 5)
        docs_10 = fetch_documents('sci.space', 10)

        assert len(docs_5) <= 5
        assert len(docs_10) <= 10

    def test_fetch_invalid_count(self):
        """Test that ValueError is raised for invalid document count."""
        with pytest.raises(ValueError):
            fetch_documents('sci.space', 0)

        with pytest.raises(ValueError):
            fetch_documents('sci.space', -1)

    def test_fetch_all_documents(self):
        """Test fetching all available documents."""
        docs = fetch_documents('sci.space', 1)
        assert len(docs) >= 1


class TestSaveDocuments:
    """Test suite for save_documents function."""

    def test_save_single_document(self):
        """Test saving a single document."""
        with tempfile.TemporaryDirectory() as tmpdir:
            docs = ["This is a test document"]
            output_path = Path(tmpdir)
            category = "test.category"

            save_documents(docs, output_path, category)

            # Check directory was created
            category_dir = output_path / category
            assert category_dir.exists()
            assert category_dir.is_dir()

            # Check file was created
            doc_file = category_dir / "0.txt"
            assert doc_file.exists()
            assert doc_file.read_text() == "This is a test document"

    def test_save_multiple_documents(self):
        """Test saving multiple documents."""
        with tempfile.TemporaryDirectory() as tmpdir:
            docs = ["Document 1", "Document 2", "Document 3"]
            output_path = Path(tmpdir)
            category = "test.category"

            save_documents(docs, output_path, category)

            category_dir = output_path / category

            # Check all files were created
            for i, expected_content in enumerate(docs):
                doc_file = category_dir / f"{i}.txt"
                assert doc_file.exists()
                assert doc_file.read_text() == expected_content

    def test_save_creates_nested_directories(self):
        """Test that save creates nested directory structure."""
        with tempfile.TemporaryDirectory() as tmpdir:
            docs = ["Test"]
            output_path = Path(tmpdir) / "nested" / "path"
            category = "test.category"

            save_documents(docs, output_path, category)

            assert (output_path / category / "0.txt").exists()

    def test_save_unicode_documents(self):
        """Test saving documents with Unicode content."""
        with tempfile.TemporaryDirectory() as tmpdir:
            docs = ["Hello 世界", "Héllo wörld"]
            output_path = Path(tmpdir)
            category = "test.unicode"

            save_documents(docs, output_path, category)

            doc_file = output_path / category / "0.txt"
            assert doc_file.read_text(encoding='utf-8') == "Hello 世界"


class TestIntegration:
    """Integration tests for fetch and save workflow."""

    def test_fetch_and_save_workflow(self):
        """Test complete workflow of fetching and saving documents."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Fetch documents
            category = 'sci.space'
            n_docs = 3
            docs = fetch_documents(category, n_docs)

            # Save documents
            output_path = Path(tmpdir)
            save_documents(docs, output_path, category)

            # Verify results
            category_dir = output_path / category
            assert category_dir.exists()

            saved_files = list(category_dir.glob("*.txt"))
            assert len(saved_files) == len(docs)

            # Verify content
            for i, doc in enumerate(docs):
                doc_file = category_dir / f"{i}.txt"
                assert doc_file.exists()
                saved_content = doc_file.read_text()
                assert saved_content == doc
