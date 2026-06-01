"""
Text cleaning and normalization module.
Removes noise, normalizes Unicode, collapses whitespace, and strips
unwanted characters from raw Mahabharat text files.
"""

import re
import unicodedata

from src.utils.logger import setup_logger

logger = setup_logger(__name__)


def normalize_unicode(text: str) -> str:
    """Normalize Unicode characters to their canonical form."""
    return unicodedata.normalize("NFKD", text)


def remove_headers_footers(text: str) -> str:
    """Remove common header/footer patterns from the text."""
    # Remove page numbers, chapter markers, etc.
    text = re.sub(r"(?i)^(page|chapter|section)\s*\d+.*$", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*[-=]{3,}\s*$", "", text, flags=re.MULTILINE)
    return text


def remove_special_characters(text: str) -> str:
    """Remove special characters but keep punctuation useful for meaning."""
    # Keep letters, digits, basic punctuation, and spaces
    text = re.sub(r"[^\w\s.,;:!?'\"-]", " ", text)
    return text


def collapse_whitespace(text: str) -> str:
    """Collapse multiple whitespace characters into single spaces."""
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def clean_text(text: str) -> str:
    """
    Full cleaning pipeline for raw Mahabharat text.

    Args:
        text: Raw text content from a .txt file.

    Returns:
        Cleaned and normalized text.
    """
    text = normalize_unicode(text)
    text = remove_headers_footers(text)
    text = remove_special_characters(text)
    text = collapse_whitespace(text)

    logger.info(f"Cleaned text: {len(text)} characters")
    return text
