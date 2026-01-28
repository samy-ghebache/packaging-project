"""Module for counting lines in text.

This module provides functions to count lines in strings and files,
with comprehensive doctests.
"""

import argparse
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def count_lines_in_string(text: str) -> int:
    """Count the number of lines in a string.

    A line is defined as any sequence of characters ending with a newline
    character, or the final sequence of characters if it doesn't end with
    a newline.

    Args:
        text: The string to count lines in

    Returns:
        The number of lines in the string

    Example:
        >>> count_lines_in_string("hello")
        1
        >>> count_lines_in_string("hello\\nworld")
        2
        >>> count_lines_in_string("hello\\nworld\\n")
        2
        >>> count_lines_in_string("")
        0
        >>> count_lines_in_string("\\n\\n\\n")
        3
        >>> count_lines_in_string("line1\\nline2\\nline3")
        3
    """
    logger.debug(f"Counting lines in string of length {len(text)}")

    if not text:
        return 0

    # Split by newlines and count non-empty result or all lines
    lines = text.split('\n')

    # If the text ends with a newline, the last element will be empty
    # We don't count that as a line
    if lines and lines[-1] == '':
        return len(lines) - 1
    else:
        return len(lines)


def count_lines_in_file(file_path: Path) -> int:
    """Count the number of lines in a file.

    Args:
        file_path: Path to the file

    Returns:
        The number of lines in the file

    Raises:
        FileNotFoundError: If the file doesn't exist
        IOError: If there's an error reading the file

    Example:
        >>> import tempfile
        >>> with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as tmp:
        ...     _ = tmp.write("hello")
        ...     tmp.flush()
        ...     count_lines_in_file(Path(tmp.name))
        1

        >>> with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as tmp:
        ...     _ = tmp.write("line1\\nline2\\nline3")
        ...     tmp.flush()
        ...     count_lines_in_file(Path(tmp.name))
        3

        >>> with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as tmp:
        ...     _ = tmp.write("line1\\nline2\\n")
        ...     tmp.flush()
        ...     count_lines_in_file(Path(tmp.name))
        2

        >>> with tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix='.txt') as tmp:
        ...     _ = tmp.write(b"hello")
        ...     tmp.flush()
        ...     count_lines_in_file(Path(tmp.name))
        1

        >>> with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as tmp:
        ...     tmp.flush()
        ...     count_lines_in_file(Path(tmp.name))
        0
    """
    logger.info(f"Counting lines in file: {file_path}")

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        line_count = count_lines_in_string(content)
        logger.info(f"File {file_path} has {line_count} lines")

        return line_count

    except Exception as e:
        logger.error(f"Error reading file {file_path}: {e}")
        raise IOError(f"Failed to read file: {e}")


def main() -> None:
    """Main entry point for the count-lines command-line tool.

    This function parses command-line arguments and counts the number
    of lines in the specified file.
    """
    logger.info("Starting count-lines command")

    parser = argparse.ArgumentParser(
        description='Count the number of lines in a file'
    )
    parser.add_argument(
        'file_path',
        type=str,
        help='Path to the file'
    )

    args = parser.parse_args()
    logger.info(f"Arguments: file_path={args.file_path}")

    try:
        file_path = Path(args.file_path)
        line_count = count_lines_in_file(file_path)

        print(f"{line_count}")
        logger.info("count-lines command completed successfully")

    except Exception as e:
        logger.error(f"Command failed: {e}")
        print(f"Error: {e}")
        raise


if __name__ == '__main__':
    # Run doctests when module is run directly
    import doctest
    doctest.testmod()

    # Run main command if not in doctest mode
    import sys
    if len(sys.argv) > 1:
        main()
