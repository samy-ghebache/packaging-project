"""Unit tests for line_counter module using pytest and hypothesis."""

import tempfile
from pathlib import Path

import pytest
from hypothesis import given, strategies as st

from src.tp_packaging_ng20.line_counter import count_lines_in_string, count_lines_in_file


class TestCountLinesInString:
    """Test suite for count_lines_in_string function."""

    def test_empty_string(self):
        """Test counting lines in an empty string."""
        assert count_lines_in_string("") == 0

    def test_single_line_no_newline(self):
        """Test counting a single line without newline."""
        assert count_lines_in_string("hello") == 1

    def test_single_line_with_newline(self):
        """Test counting a single line with trailing newline."""
        assert count_lines_in_string("hello\n") == 1

    def test_multiple_lines(self):
        """Test counting multiple lines."""
        assert count_lines_in_string("hello\nworld") == 2
        assert count_lines_in_string("hello\nworld\n") == 2
        assert count_lines_in_string("line1\nline2\nline3") == 3

    def test_only_newlines(self):
        """Test counting only newline characters."""
        assert count_lines_in_string("\n") == 1
        assert count_lines_in_string("\n\n") == 2
        assert count_lines_in_string("\n\n\n") == 3

    def test_lines_with_spaces(self):
        """Test counting lines with various whitespace."""
        assert count_lines_in_string("  hello  \n  world  ") == 2
        assert count_lines_in_string("\t\tline1\n\t\tline2\n") == 2

    @given(st.text())
    def test_property_non_negative(self, text: str):
        """Property test: line count is always non-negative."""
        result = count_lines_in_string(text)
        assert result >= 0

    @given(st.text(min_size=1))
    def test_property_at_least_one_line(self, text: str):
        """Property test: non-empty text has at least one line."""
        result = count_lines_in_string(text)
        assert result >= 1

    @given(st.text())
    def test_property_newlines_count(self, text: str):
        """Property test: line count relates to newline count."""
        newline_count = text.count('\n')
        line_count = count_lines_in_string(text)

        if not text:
            assert line_count == 0
        elif text.endswith('\n'):
            # If text ends with newline, line count equals newline count
            assert line_count == newline_count
        else:
            # Otherwise, line count is newline count + 1
            assert line_count == newline_count + 1

    @given(st.lists(st.text(alphabet=st.characters(blacklist_characters='\n'), min_size=1), min_size=1))
    def test_property_join_lines(self, lines: list):
        """Property test: joining N non-empty lines gives N lines."""
        text = '\n'.join(lines)
        result = count_lines_in_string(text)
        assert result == len(lines)


class TestCountLinesInFile:
    """Test suite for count_lines_in_file function."""

    def test_empty_file(self):
        """Test counting lines in an empty file."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as tmp:
            tmp.flush()
            result = count_lines_in_file(Path(tmp.name))
            assert result == 0

    def test_single_line_file(self):
        """Test counting lines in a single-line file."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as tmp:
            tmp.write("hello world")
            tmp.flush()
            result = count_lines_in_file(Path(tmp.name))
            assert result == 1

    def test_multiple_lines_file(self):
        """Test counting lines in a multi-line file."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as tmp:
            tmp.write("line1\nline2\nline3")
            tmp.flush()
            result = count_lines_in_file(Path(tmp.name))
            assert result == 3

    def test_file_with_trailing_newline(self):
        """Test counting lines when file ends with newline."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as tmp:
            tmp.write("line1\nline2\n")
            tmp.flush()
            result = count_lines_in_file(Path(tmp.name))
            assert result == 2

    def test_binary_file(self):
        """Test counting lines in a binary file."""
        with tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix='.txt') as tmp:
            tmp.write(b"hello\nworld")
            tmp.flush()
            result = count_lines_in_file(Path(tmp.name))
            assert result == 2

    def test_nonexistent_file(self):
        """Test that FileNotFoundError is raised for nonexistent file."""
        with pytest.raises(FileNotFoundError):
            count_lines_in_file(Path("/nonexistent/file.txt"))

    @given(st.lists(
        st.text(
            alphabet=st.characters(
                blacklist_characters='\r\n',
                blacklist_categories=('Cs',)  # Exclude surrogate characters
            )
        ),
        min_size=0,
        max_size=100
    ))
    def test_property_file_consistency(self, lines: list):
        """Property test: file line count matches content."""
        content = '\n'.join(lines)

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt', newline='') as tmp:
            try:
                tmp.write(content)
                tmp.flush()

                file_count = count_lines_in_file(Path(tmp.name))
                string_count = count_lines_in_string(content)

                assert file_count == string_count
            except UnicodeEncodeError:
                # Skip if content contains unencodable characters
                pass

    @given(st.text(
        alphabet=st.characters(
            blacklist_characters='\r',
            blacklist_categories=('Cs',)  # Exclude surrogate characters
        ),
        min_size=0,
        max_size=1000
    ))
    def test_property_roundtrip(self, text: str):
        """Property test: writing and reading preserves line count (excluding \\r and surrogates)."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt', newline='') as tmp:
            try:
                tmp.write(text)
                tmp.flush()

                string_count = count_lines_in_string(text)
                file_count = count_lines_in_file(Path(tmp.name))

                assert file_count == string_count
            except UnicodeEncodeError:
                # Skip if text contains unencodable characters
                pass


class TestEdgeCases:
    """Test edge cases and special scenarios."""

    def test_very_long_line(self):
        """Test counting with a very long line."""
        long_line = "a" * 10000
        assert count_lines_in_string(long_line) == 1

    def test_many_empty_lines(self):
        """Test counting many empty lines."""
        text = "\n" * 100
        assert count_lines_in_string(text) == 100

    def test_unicode_content(self):
        """Test counting lines with Unicode characters."""
        text = "héllo\nwörld\n日本語"
        assert count_lines_in_string(text) == 3

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt', encoding='utf-8') as tmp:
            tmp.write(text)
            tmp.flush()
            assert count_lines_in_file(Path(tmp.name)) == 3

    def test_mixed_line_endings(self):
        """Test with different line endings (Unix style)."""
        text = "line1\nline2\nline3"
        assert count_lines_in_string(text) == 3
