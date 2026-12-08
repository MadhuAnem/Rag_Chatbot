from typing import Dict, Any, List
from database.db_manager import DatabaseManager
from vectorstore.vector_manager import VectorStoreManager
from retrieval.query_parser import QueryParser
from retrieval.reranker import ResultsReranker

class HybridRetriever:
    """
    Hybrid Retrieval Engine combining SQL metadata filtering, dense vector search, and reranking.
    """

    def __init__(self):
        self.db = DatabaseManager()
        self.vector_store = VectorStoreManager()
        self.query_parser = QueryParser()
        self.reranker = ResultsReranker()

    def retrieve(self, query: str, top_k: int = 5) -> Dict[str, Any]:
        # Step 1: Parse Query
        parsed = self.query_parser.parse_query(query)

        # Step 2: SQL Structured Retrieval
        sql_products = self.db.query_products(
            category=parsed.get("category") if parsed.get("category") != "all" else None,
            brand=parsed.get("target_brands")[0] if parsed.get("target_brands") else None,
            max_price=parsed.get("max_price"),
            min_price=parsed.get("min_price"),
            min_star=parsed.get("min_energy_star"),
            limit=10
        )

        # Step 3: Payload Filter for Vector Store
        where_filter = None
        if parsed.get("category") and parsed["category"] != "all":
            where_filter = {"category": parsed["category"]}

        # Step 4: Vector Search
        vector_results = self.vector_store.search(
            query=query,
            top_k=top_k * 2,
            where_filter=where_filter
        )

        # Step 5: Reranking
        reranked_docs = self.reranker.rerank(query, vector_results, parsed, top_k=top_k)

        return {
            "query": query,
            "parsed_query": parsed,
            "structured_products": sql_products,
            "retrieved_documents": reranked_docs
        }
