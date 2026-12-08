from typing import List, Dict, Any

class ResultsReranker:
    """
    Reranks search results by blending vector similarity scores, keyword matching, and metadata spec priority.
    """

    @classmethod
    def rerank(
        cls,
        query: str,
        results: List[Dict[str, Any]],
        parsed_query: Dict[str, Any],
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        if not results:
            return []

        q_terms = set(query.lower().split())

        scored_results = []
        for res in results:
            base_score = res.get("similarity_score", 0.5)
            text = res.get("text", "").lower()
            meta = res.get("metadata", {})

            # Keyword match boost
            kw_match_count = sum(1 for term in q_terms if term in text)
            kw_boost = min(0.2, (kw_match_count / max(1, len(q_terms))) * 0.2)

            # Metadata exact spec boost
            meta_boost = 0.0
            if parsed_query.get("category") and meta.get("category") == parsed_query["category"]:
                meta_boost += 0.1
            if parsed_query.get("target_brands") and meta.get("brand") in parsed_query["target_brands"]:
                meta_boost += 0.15

            final_score = round(base_score + kw_boost + meta_boost, 4)
            res_copy = res.copy()
            res_copy["reranked_score"] = final_score
            scored_results.append(res_copy)

        scored_results.sort(key=lambda x: x["reranked_score"], reverse=True)
        return scored_results[:top_k]
