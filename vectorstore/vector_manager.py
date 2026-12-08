import os
import math
from typing import List, Dict, Any, Optional
from config.settings import CHROMA_PERSIST_DIR
from embeddings.embedding_service import EmbeddingService

class VectorStoreManager:
    """
    Manages vector indexing, persistent storage in ChromaDB (with in-memory fallback), payload filtering, and similarity search.
    """

    def __init__(self, collection_name: str = "appliance_docs", persist_dir: str = CHROMA_PERSIST_DIR):
        self.persist_dir = persist_dir
        os.makedirs(self.persist_dir, exist_ok=True)
        self.embedding_service = EmbeddingService()
        self.chroma_available = False
        
        try:
            import chromadb
            self.client = chromadb.PersistentClient(path=self.persist_dir)
            self.collection = self.client.get_or_create_collection(
                name=collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            self.chroma_available = True
        except Exception:
            self.memory_store = []

    def add_chunks(self, chunks: List[Dict[str, Any]]) -> int:
        if not chunks:
            return 0

        ids = []
        documents = []
        metadatas = []

        for idx, chunk in enumerate(chunks):
            chunk_meta = chunk["metadata"]
            cid = str(chunk_meta.get("chunk_id", f"chunk_{idx}_{hash(chunk['text'])}"))
            
            clean_meta = {}
            for k, v in chunk_meta.items():
                if isinstance(v, (str, int, float, bool)):
                    clean_meta[k] = v
                else:
                    clean_meta[k] = str(v)

            ids.append(cid)
            documents.append(chunk["text"])
            metadatas.append(clean_meta)

        embeddings = self.embedding_service.embed_texts(documents)

        if self.chroma_available:
            self.collection.upsert(
                ids=ids,
                embeddings=embeddings,
                documents=documents,
                metadatas=metadatas
            )
        else:
            for cid, doc, meta, vec in zip(ids, documents, metadatas, embeddings):
                self.memory_store.append({
                    "id": cid,
                    "text": doc,
                    "metadata": meta,
                    "embedding": vec
                })

        return len(ids)

    def search(
        self,
        query: str,
        top_k: int = 5,
        where_filter: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        query_vector = self.embedding_service.embed_query(query)
        
        if self.chroma_available:
            kwargs = {
                "query_embeddings": [query_vector],
                "n_results": top_k,
                "include": ["documents", "metadatas", "distances"]
            }

            if where_filter:
                kwargs["where"] = where_filter

            results = self.collection.query(**kwargs)

            search_results = []
            if results and results.get("documents"):
                docs = results["documents"][0]
                metas = results["metadatas"][0]
                dists = results["distances"][0]

                for d, m, dist in zip(docs, metas, dists):
                    similarity = round(max(0.0, 1.0 - float(dist)), 4)
                    search_results.append({
                        "text": d,
                        "metadata": m,
                        "similarity_score": similarity
                    })

            return search_results
        else:
            scored = []
            q_norm = math.sqrt(sum(x*x for x in query_vector)) or 1.0
            
            for item in self.memory_store:
                if where_filter:
                    match = True
                    for fk, fv in where_filter.items():
                        if item["metadata"].get(fk) != fv:
                            match = False
                            break
                    if not match:
                        continue

                i_vec = item["embedding"]
                dot = sum(q * i for q, i in zip(query_vector, i_vec))
                i_norm = math.sqrt(sum(x*x for x in i_vec)) or 1.0
                sim = dot / (q_norm * i_norm + 1e-9)

                scored.append({
                    "text": item["text"],
                    "metadata": item["metadata"],
                    "similarity_score": round(max(0.0, sim), 4)
                })

            scored.sort(key=lambda x: x["similarity_score"], reverse=True)
            return scored[:top_k]

    def delete_product_documents(self, product_id: str):
        if self.chroma_available:
            self.collection.delete(where={"product_id": product_id})
        else:
            self.memory_store = [i for i in self.memory_store if i["metadata"].get("product_id") != product_id]
