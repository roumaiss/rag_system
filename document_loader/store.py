import hashlib
import json
import shutil
from dataclasses import asdict
from pathlib import Path

from classes.LoadedDocumentClass import LoadedDocument

from document_loader.dispatch import load_document

DEFAULT_STORAGE_DIR = Path(__file__).resolve().parent.parent / 'storage'


class DocumentStore:
    """
    Persists raw uploads alongside their processed LoadedDocument, so a
    document can be re-parsed (e.g. after a loader change) without asking
    the user to re-upload the original file.
    """

    def __init__(self, base_dir: str | Path = DEFAULT_STORAGE_DIR):
        self.base_dir = Path(base_dir)
        self.raw_dir = self.base_dir / 'raw'
        self.processed_dir = self.base_dir / 'processed'
        self.index_path = self.base_dir / 'index.json'

        self.raw_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)
        if not self.index_path.exists():
            self.index_path.write_text('{}', encoding='utf-8')

    def ingest(self, file_path: str) -> LoadedDocument:
        """Copy file_path into raw storage, process it, and persist both."""
        source_path = Path(file_path)
        doc_id = self._hash_file(source_path)

        raw_path = self.raw_dir / f'{doc_id}{source_path.suffix.lower()}'
        if not raw_path.exists():
            shutil.copyfile(source_path, raw_path)

        return self.reprocess(doc_id, raw_path=raw_path, source_file=source_path.name)

    def reprocess(self, doc_id: str, raw_path: Path = None, source_file: str = None) -> LoadedDocument:
        """Re-run the loader on an already-stored raw file and overwrite the processed version."""
        index = self._read_index()

        if raw_path is None:
            entry = index.get(doc_id)
            if entry is None:
                raise KeyError(f'No stored document with id {doc_id!r}')
            raw_path = self.base_dir / entry['raw_path']
            source_file = entry['source_file']

        document = load_document(str(raw_path))
        document.source_file = source_file or document.source_file
        document.doc_id = doc_id

        processed_path = self.processed_dir / f'{doc_id}.json'
        processed_path.write_text(json.dumps(asdict(document), indent=2), encoding='utf-8')

        index[doc_id] = {
            'source_file': document.source_file,
            'file_type': document.file_type,
            'raw_path': str(raw_path.relative_to(self.base_dir)),
            'processed_path': str(processed_path.relative_to(self.base_dir)),
        }
        self._write_index(index)

        return document

    def load_processed(self, doc_id: str) -> LoadedDocument:
        """Read back an already-processed document without touching the raw file."""
        processed_path = self.processed_dir / f'{doc_id}.json'
        data = json.loads(processed_path.read_text(encoding='utf-8'))
        return LoadedDocument(**data)

    def list_documents(self) -> dict:
        return self._read_index()

    def _read_index(self) -> dict:
        return json.loads(self.index_path.read_text(encoding='utf-8'))

    def _write_index(self, index: dict) -> None:
        self.index_path.write_text(json.dumps(index, indent=2), encoding='utf-8')

    @staticmethod
    def _hash_file(file_path: Path) -> str:
        digest = hashlib.sha256()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(65536), b''):
                digest.update(chunk)
        return digest.hexdigest()[:16]
