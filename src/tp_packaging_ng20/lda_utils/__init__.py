"""LDA utilities subpackage.

This subpackage provides utilities for training and using LDA topic models.
"""

import logging

logger = logging.getLogger(__name__)
logger.info("lda_utils subpackage loaded")

__all__ = ['trainer', 'describer']
