from pathlib import Path

from classes.LoadedDocumentClass import LoadedDocument

from bs4 import BeautifulSoup, NavigableString


def htmlLoader(file_path: str) -> LoadedDocument:
    """
    Load an HTML file and return a LoadedDocument object.

    Args:
        file_path (str): The path to the HTML file.
    Returns:
        LoadedDocument: The loaded document, with one section per heading.
    """
    path = Path(file_path)

    with open(path, 'r', encoding='utf-8') as f:
        html_text = f.read()

    soup = BeautifulSoup(html_text, 'html.parser')

    # Drop non-content tags before extracting anything, so their text
    # never leaks into raw_text or sections
    for tag in soup.find_all(['script', 'style']):
        tag.decompose()

    sections = []
    current = {'heading': None, 'level': 0, 'text': []}

    for node in soup.descendants:
        if getattr(node, 'name', None) in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
            # Real heading depth comes straight from the tag name
            level = int(node.name[1])
            if current['heading'] is not None or current['text']:
                sections.append({
                    'heading': current['heading'],
                    'level': current['level'],
                    'text': '\n'.join(current['text']).strip()
                })
            current = {'heading': node.get_text(strip=True), 'level': level, 'text': []}
        elif isinstance(node, NavigableString):
            # NavigableStrings inside a heading tag are the heading's own
            # text — skip them here, they were already captured above
            parent_name = getattr(node.parent, 'name', None)
            if parent_name in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
                continue
            text = node.strip()
            if text:
                current['text'].append(text)

    sections.append({
        'heading': current['heading'],
        'level': current['level'],
        'text': '\n'.join(current['text']).strip()
    })

    raw_text = soup.get_text(separator='\n')

    return LoadedDocument(
        source_file=path.name,
        file_type='html',
        raw_text=raw_text,
        sections=sections,
        char_count=len(raw_text)
    )