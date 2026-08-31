from pathlib import Path

from classes.LoadedDocumentClass import LoadedDocument


def markdown_to_text(file_path) -> LoadedDocument:
    """
    Convert Markdown text to plain text.

    Args:
        file_path (str): The path to the Markdown file.

    Returns:
        LoadedDocument: The parsed document, with sections split by heading.
    """
    path = Path(file_path)

    with open(path, 'r') as f:
        markdown_text = f.read()

    sections = []
    current = {'heading': None, 'level': 0, 'text': []}
    in_code_block = False

    for line in markdown_text.splitlines():
        if line.startswith('```'):
            # Toggle code-block state instead of just skipping the fence line
            in_code_block = not in_code_block
            continue

        if in_code_block:
            # Everything inside a code block is left untouched and can't
            # start a new section, even if it contains a '#' comment
            current['text'].append(line)
            continue

        if line.startswith('#'):
            # Real markdown depth = number of leading '#' characters
            level = len(line) - len(line.lstrip('#'))
            heading = line.lstrip('#').strip()

            if current['heading'] is not None or current['text']:
                sections.append({
                    'heading': current['heading'],
                    'level': current['level'],
                    'text': '\n'.join(current['text']).strip()
                })
            current = {'heading': heading, 'level': level, 'text': []}
            continue
        elif line.startswith('- '):
            line = line[2:].strip()
        elif line.startswith('>'):
            line = line[1:].strip()
        elif line.startswith('[') and ']' in line and '(' in line and ')' in line:
            start = line.index('[')
            end = line.index(')', start)
            link_text = line[start + 1:line.index(']', start)]
            line = link_text + ' ' + line[end + 1:].strip()

        current['text'].append(line)

    sections.append({
        'heading': current['heading'],
        'level': current['level'],
        'text': '\n'.join(current['text']).strip()
    })

    return LoadedDocument(
        source_file=path.name,
        file_type='markdown',
        raw_text=markdown_text,
        sections=sections,
        char_count=len(markdown_text)
    )