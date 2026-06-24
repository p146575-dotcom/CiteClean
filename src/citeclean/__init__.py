"""CiteClean public package interface."""

from .pipeline import analyze_file, load_document

__all__ = ["analyze_file", "load_document"]
__version__ = "0.1.0"
