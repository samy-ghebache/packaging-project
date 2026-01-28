"""TP Packaging NG20 - A package for working with 20 Newsgroups dataset and LDA topic modeling.

This package provides command-line tools for:
- Fetching documents from the 20 Newsgroups dataset
- Training LDA topic models
- Describing documents using trained models
- Counting lines in files

Author: TP Student
Version: 0.1.0
"""

__version__ = "0.1.0"
__author__ = "TP Student"

import logging

# Configure logging for the package
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)
logger.info(f"tp_packaging_ng20 version {__version__} loaded")
