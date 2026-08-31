from pathlib import Path

from classes.LoadedDocumentClass import LoadedDocument

from pypdf import PdfReader


def pdfLoader(file_path: str) -> LoadedDocument:
    """
    Load a PDF file and return a LoadedDocument object containing the raw text and metadata.

    Args:
        file_path (str): The path to the PDF file.

    Returns:
        LoadedDocument: The loaded document, with one section per page.
    """
    reader = PdfReader(file_path)

    sections = []
    pages_text = []

    for i, page in enumerate(reader.pages):
        page_text = page.extract_text() or ''
        pages_text.append(page_text)
        sections.append({
            'heading': f'Page {i + 1}',
            'level': i,
            'text': page_text.strip()
        })

    raw_text = '\n'.join(pages_text)

    return LoadedDocument(
        source_file=Path(file_path).name,
        file_type='pdf',
        raw_text=raw_text,
        sections=sections,
        char_count=len(raw_text)
    )
