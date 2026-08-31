from dataclasses import dataclass


@dataclass
class LoadedDocument:
    source_file: str
    file_type: str
    raw_text: str
    sections: list
    char_count: int
    doc_id: str = None