"""Unit tests for LDA utilities modules."""

import pickle
import tempfile
from pathlib import Path

import pytest
from sklearn.decomposition import LatentDirichletAllocation
from sklearn.feature_extraction.text import CountVectorizer

from src.tp_packaging_ng20.lda_utils.trainer import (
    load_text_files,
    train_lda_model,
    save_model,
)
from src.tp_packaging_ng20.lda_utils.describer import (
    load_model,
    load_document,
    get_top_words_per_topic,
    describe_document,
)


class TestLoadTextFiles:
    """Test suite for load_text_files function."""

    def test_load_single_file(self):
        """Test loading a single text file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a test file
            test_file = Path(tmpdir) / "test.txt"
            test_file.write_text("This is a test document")

            docs, paths = load_text_files(Path(tmpdir))

            assert len(docs) == 1
            assert len(paths) == 1
            assert docs[0] == "This is a test document"
            assert paths[0] == test_file

    def test_load_multiple_files(self):
        """Test loading multiple text files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create test files
            for i in range(3):
                test_file = Path(tmpdir) / f"test{i}.txt"
                test_file.write_text(f"Document {i}")

            docs, paths = load_text_files(Path(tmpdir))

            assert len(docs) == 3
            assert len(paths) == 3

    def test_load_recursive(self):
        """Test recursive loading from subdirectories."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create nested structure
            subdir = Path(tmpdir) / "subdir"
            subdir.mkdir()

            (Path(tmpdir) / "file1.txt").write_text("Doc 1")
            (subdir / "file2.txt").write_text("Doc 2")

            docs, paths = load_text_files(Path(tmpdir))

            assert len(docs) == 2
            assert len(paths) == 2

    def test_no_txt_files(self):
        """Test that ValueError is raised when no .txt files found."""
        with tempfile.TemporaryDirectory() as tmpdir:
            with pytest.raises(ValueError, match="No .txt files found"):
                load_text_files(Path(tmpdir))


class TestTrainLDAModel:
    """Test suite for train_lda_model function."""

    def test_train_simple_model(self):
        """Test training a simple LDA model."""
        docs = [
            "space rocket launch mission",
            "baseball player game sport",
            "computer software program code",
        ]

        lda, vectorizer = train_lda_model(docs, n_topics=2, max_features=50)

        assert isinstance(lda, LatentDirichletAllocation)
        assert isinstance(vectorizer, CountVectorizer)
        assert lda.n_components == 2

    def test_model_parameters(self):
        """Test that model parameters are correctly set."""
        docs = ["document one", "document two"]

        lda, _ = train_lda_model(docs, n_topics=5, max_features=100, random_state=42)

        assert lda.n_components == 5
        assert lda.random_state == 42

    def test_vectorizer_output(self):
        """Test that vectorizer processes documents correctly."""
        docs = ["hello world", "test document"]

        lda, vectorizer = train_lda_model(docs, n_topics=2, max_features=50)

        # Vectorizer should have vocabulary
        assert len(vectorizer.get_feature_names_out()) > 0


class TestSaveAndLoadModel:
    """Test suite for save_model and load_model functions."""

    def test_save_and_load_roundtrip(self):
        """Test saving and loading a model preserves it."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Train a simple model
            docs = ["space mission", "baseball game"]
            lda, vectorizer = train_lda_model(docs, n_topics=2, max_features=50)

            # Save model
            model_path = Path(tmpdir) / "model.pkl"
            save_model(lda, vectorizer, model_path)

            # Load model
            loaded_lda, loaded_vectorizer = load_model(model_path)

            # Verify
            assert loaded_lda.n_components == lda.n_components
            assert len(loaded_vectorizer.get_feature_names_out()) == len(
                vectorizer.get_feature_names_out()
            )

    def test_load_nonexistent_model(self):
        """Test that FileNotFoundError is raised for nonexistent model."""
        with pytest.raises(FileNotFoundError):
            load_model(Path("/nonexistent/model.pkl"))


class TestLoadDocument:
    """Test suite for load_document function."""

    def test_load_simple_document(self):
        """Test loading a simple text document."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as tmp:
            tmp.write("This is a test document")
            tmp.flush()

            doc = load_document(Path(tmp.name))
            assert doc == "This is a test document"

    def test_load_multiline_document(self):
        """Test loading a multi-line document."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as tmp:
            tmp.write("Line 1\nLine 2\nLine 3")
            tmp.flush()

            doc = load_document(Path(tmp.name))
            assert "Line 1" in doc
            assert "Line 2" in doc
            assert "Line 3" in doc

    def test_load_nonexistent_document(self):
        """Test that FileNotFoundError is raised for nonexistent document."""
        with pytest.raises(FileNotFoundError):
            load_document(Path("/nonexistent/doc.txt"))


class TestGetTopWordsPerTopic:
    """Test suite for get_top_words_per_topic function."""

    def test_get_top_words(self):
        """Test extracting top words from topics."""
        docs = ["space rocket launch", "baseball player game"]
        lda, vectorizer = train_lda_model(docs, n_topics=2, max_features=50)

        top_words = get_top_words_per_topic(lda, vectorizer, n_words=3)

        assert len(top_words) == 2  # 2 topics
        assert all(len(words) == 3 for words in top_words.values())

    def test_top_words_are_strings(self):
        """Test that top words are strings."""
        docs = ["test document one", "test document two"]
        lda, vectorizer = train_lda_model(docs, n_topics=2, max_features=50)

        top_words = get_top_words_per_topic(lda, vectorizer, n_words=2)

        for topic_words in top_words.values():
            assert all(isinstance(word, str) for word in topic_words)


class TestDescribeDocument:
    """Test suite for describe_document function."""

    def test_describe_returns_string(self):
        """Test that describe_document returns a string."""
        docs = ["space rocket mission", "baseball player sport"]
        lda, vectorizer = train_lda_model(docs, n_topics=2, max_features=50)

        description = describe_document(
            "space mission", lda, vectorizer, n_topics=1, n_words=3
        )

        assert isinstance(description, str)
        assert len(description) > 0

    def test_describe_contains_topics(self):
        """Test that description contains topic information."""
        docs = ["space rocket mission", "baseball player sport"]
        lda, vectorizer = train_lda_model(docs, n_topics=2, max_features=50)

        description = describe_document(
            "space mission", lda, vectorizer, n_topics=2, n_words=3
        )

        assert "Topic" in description
        assert "weight" in description

    def test_describe_respects_n_topics(self):
        """Test that description includes requested number of topics."""
        docs = ["space rocket", "baseball player", "computer software"]
        lda, vectorizer = train_lda_model(docs, n_topics=3, max_features=50)

        description = describe_document(
            "test document", lda, vectorizer, n_topics=2, n_words=3
        )

        # Should have exactly 2 topic descriptions
        topic_count = description.count("Topic ")
        assert topic_count == 2


class TestIntegration:
    """Integration tests for complete LDA workflow."""

    def test_complete_workflow(self):
        """Test complete workflow: load, train, save, load, describe."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create test documents
            for i, content in enumerate([
                "space rocket launch mission",
                "baseball player game sport",
                "computer software program code"
            ]):
                (Path(tmpdir) / f"doc{i}.txt").write_text(content)

            # Load documents
            docs, _ = load_text_files(Path(tmpdir))
            assert len(docs) == 3

            # Train model
            lda, vectorizer = train_lda_model(docs, n_topics=2, max_features=50)

            # Save model
            model_path = Path(tmpdir) / "model.pkl"
            save_model(lda, vectorizer, model_path)
            assert model_path.exists()

            # Load model
            loaded_lda, loaded_vectorizer = load_model(model_path)

            # Describe a document
            description = describe_document(
                "space mission launch",
                loaded_lda,
                loaded_vectorizer,
                n_topics=2,
                n_words=3
            )

            assert isinstance(description, str)
            assert "Topic" in description
