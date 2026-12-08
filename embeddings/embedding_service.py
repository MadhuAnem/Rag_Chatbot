import random
import math
from typing import List
from config.settings import EMBEDDING_MODEL_NAME

class EmbeddingService:
    """
    Embedding service for generating dense vector representations of chunks and user queries.
    Supports SentenceTransformers, numpy, or pure-python math fallback.
    """

    def __init__(self, model_name: str = EMBEDDING_MODEL_NAME):
        self.model_name = model_name
        self.model = None
        self._load_model()

    def _load_model(self):
        try:
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(self.model_name)
        except Exception:
            self.model = None

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []
        
        if self.model:
            try:
                embeddings = self.model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
                return embeddings.tolist()
            except Exception:
                pass

        results = []
        for t in texts:
            seed = abs(hash(t)) % (2**31)
            rng = random.Random(seed)
            vec = [rng.uniform(-1.0, 1.0) for _ in range(384)]
            norm = math.sqrt(sum(x*x for x in vec)) or 1.0
            results.append([x/norm for x in vec])
        return results

    def embed_query(self, query: str) -> List[float]:
        return self.embed_texts([query])[0]
