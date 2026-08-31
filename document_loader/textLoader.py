from pathlib import Path

from classes.LoadedDocumentClass import LoadedDocument


def textLoader(file_path: str) -> LoadedDocument:
    """
    Load a text file and return a LoadedDocument object.

    Args:
        file_path (str): The path to the text file.

    Returns:
        LoadedDocument: The loaded document.
    """
    with open(file_path, 'r') as f:
        text = f.read()

    return LoadedDocument(
        source_file=Path(file_path).name,
        file_type='text',
        raw_text=text,
        sections=[{'heading': None, 'level': 0, 'text': text}],
        char_count=len(text)
    )