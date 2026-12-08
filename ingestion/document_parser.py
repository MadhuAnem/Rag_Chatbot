import os
from typing import Dict, Any
from ingestion.extractor import DocumentExtractor

class DocumentParser:
    """
    Main manager for parsing any document file path into clean text, extracted tables, and metadata.
    """

    def __init__(self):
        self.extractor = DocumentExtractor()

    def parse_document(self, file_path: str, custom_metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Parses document at file_path, returning clean text, tables, and auto-detected metadata.
        """
        extracted = self.extractor.extract(file_path)
        
        # Auto-detect folder context metadata
        path_parts = os.path.normpath(file_path).split(os.sep)
        file_name = os.path.basename(file_path)

        metadata = {
            "source_path": file_path,
            "filename": file_name,
            "format": extracted["format"],
            "file_size": os.path.getsize(file_path) if os.path.exists(file_path) else 0
        }

        if custom_metadata:
            metadata.update(custom_metadata)

        return {
            "content": extracted["text"],
            "tables": extracted["tables"],
            "metadata": metadata
        }
