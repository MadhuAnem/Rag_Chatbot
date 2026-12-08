import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import glob
from database.db_manager import DatabaseManager
from database.seed_data import seed_database
from ingestion.document_parser import DocumentParser
from metadata.metadata_extractor import MetadataExtractor
from chunking.intelligent_chunker import IntelligentChunker
from vectorstore.vector_manager import VectorStoreManager

def run_batch_ingestion():
    print("--- Starting Batch Ingestion & Indexing Pipeline ---")
    db = DatabaseManager()
    seed_database()

    parser = DocumentParser()
    chunker = IntelligentChunker()
    vector_store = VectorStoreManager()

    data_files = glob.glob("data/**/*.*", recursive=True)
    indexed_total = 0

    for file_path in data_files:
        if os.path.isfile(file_path):
            try:
                doc_res = parser.parse_document(file_path)
                meta = MetadataExtractor.extract_metadata(doc_res["content"], os.path.basename(file_path))
                doc_res["metadata"].update(meta)

                chunks = chunker.chunk_document(doc_res["content"], doc_res["metadata"])
                count = vector_store.add_chunks(chunks)
                indexed_total += count
                print(f"[SUCCESS] Indexed {count} chunks from {file_path}")
            except Exception as e:
                print(f"[ERROR] Failed to ingest {file_path}: {e}")

    print(f"--- Batch Ingestion Complete! Total Chunks Indexed: {indexed_total} ---")

if __name__ == "__main__":
    run_batch_ingestion()
