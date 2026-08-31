from pathlib import Path

from classes.LoadedDocumentClass import LoadedDocument

from document_loader.markdownLoader import markdown_to_text
from document_loader.textLoader import textLoader
from document_loader.htmlLoader import htmlLoader
from document_loader.pdfLoader import pdfLoader

_LOADERS_BY_SUFFIX = {
    '.md': markdown_to_text,
    '.markdown': markdown_to_text,
    '.txt': textLoader,
    '.html': htmlLoader,
    '.htm': htmlLoader,
    '.pdf': pdfLoader,
}


def load_document(file_path: str) -> LoadedDocument:
    """
    Pick the right loader for file_path based on its extension and parse it.

    Args:
        file_path (str): The path to the document to load.

    Returns:
        LoadedDocument: The parsed document.

    Raises:
        ValueError: If the file extension has no registered loader.
    """
    suffix = Path(file_path).suffix.lower()
    loader = _LOADERS_BY_SUFFIX.get(suffix)
    if loader is None:
        raise ValueError(f'Unsupported file type: {suffix!r}')
    return loader(file_path)
