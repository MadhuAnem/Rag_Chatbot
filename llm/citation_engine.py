from typing import List, Dict, Any

class CitationEngine:
    """
    Tracks and formats inline citations and references from retrieved documents.
    """

    @classmethod
    def format_citations(cls, retrieved_docs: List[Dict[str, Any]]) -> Dict[str, Any]:
        citations = []
        seen = set()

        for idx, doc in enumerate(retrieved_docs, 1):
            meta = doc.get("metadata", {})
            doc_name = meta.get("filename", meta.get("source_path", f"Document_{idx}"))
            section = meta.get("section_title", "General")
            brand = meta.get("brand", "Unknown")
            model = meta.get("model", "")
            
            cite_key = f"{doc_name}_{section}"
            if cite_key not in seen:
                seen.add(cite_key)
                citations.append({
                    "id": idx,
                    "document": doc_name,
                    "section": section,
                    "product": f"{brand} {model}".strip(),
                    "source_type": meta.get("document_type", "official_spec"),
                    "similarity": doc.get("similarity_score", 0.0)
                })

        return {
            "citations_list": citations,
            "footnote_markdown": "\n".join([
                f"- **[{c['id']}]** `{c['document']}` ({c['product']}) - Section: *{c['section']}*"
                for c in citations
            ])
        }
