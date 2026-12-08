import os
from typing import Dict, Any, List
from config.settings import GEMINI_API_KEY, DEFAULT_MODEL
from llm.prompt_templates import PromptTemplates

class LLMClient:
    """
    LLM Client supporting Google Gemini API via google-genai SDK, OpenAI, or factual rule-based fallback generator.
    """

    def __init__(self, api_key: str = GEMINI_API_KEY, model_name: str = DEFAULT_MODEL):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY", "")
        self.model_name = model_name
        self.gemini_client = None

        if self.api_key:
            try:
                from google import genai
                self.gemini_client = genai.Client(api_key=self.api_key)
            except Exception as e:
                print(f"Gemini Client Init Warning: {e}")
                self.gemini_client = None

    def generate_response(
        self,
        query: str,
        structured_products: List[Dict[str, Any]],
        retrieved_chunks: List[Dict[str, Any]],
        comparison_data: Dict[str, Any] = None
    ) -> str:
        prompt = PromptTemplates.USER_QUERY_PROMPT.format(
            query=query,
            structured_products=str(structured_products),
            retrieved_chunks=str([c.get('text') for c in retrieved_chunks]),
            comparison_data=str(comparison_data or {})
        )

        if self.gemini_client:
            try:
                response = self.gemini_client.models.generate_content(
                    model=self.model_name,
                    contents=f"{PromptTemplates.SYSTEM_PROMPT}\n\n{prompt}"
                )
                return response.text
            except Exception as e:
                print(f"LLM Generation Exception: {e}")

        # Rule-Based Factual Fallback Generator when offline or no API key present
        return self._generate_fallback(query, structured_products, retrieved_chunks, comparison_data)

    def _generate_fallback(
        self,
        query: str,
        structured_products: List[Dict[str, Any]],
        retrieved_chunks: List[Dict[str, Any]],
        comparison_data: Dict[str, Any] = None
    ) -> str:
        if not structured_products and not retrieved_chunks:
            return "I could not find reliable information about this product specification in the available sources."

        q_lower = query.lower()
        is_comparison = any(w in q_lower for w in ["compare", "versus", " vs ", "vs.", "difference", "between"]) or len(structured_products) >= 2

        # Specific attribute extraction for single-product or specific attribute queries
        if not is_comparison and structured_products:
            p = structured_products[0]
            prod_name = p.get('product_name') or f"{p.get('brand', '')} {p.get('model', '')}".strip()

            # Check for specific attribute questions
            if any(w in q_lower for w in ["warranty", "guarantee"]):
                warr = p.get('warranty_terms')
                if warr and warr != "None":
                    return f"The warranty period for **{prod_name}** is **{warr}**."

            if any(w in q_lower for w in ["price", "cost", "how much", "rate", "budget"]):
                price = p.get('price_inr')
                if price:
                    return f"The price of **{prod_name}** is **₹{price:,.2f}**."

            if any(w in q_lower for w in ["energy", "star", "power", "electricity", "kwh", "consumption"]):
                star = p.get('energy_rating_stars')
                kwh = p.get('annual_power_kwh')
                details = []
                if star:
                    details.append(f"{star}-Star energy rating")
                if kwh:
                    details.append(f"annual power consumption of {kwh} kWh")
                if details:
                    return f"**{prod_name}** features a " + " with an ".join(details) + "."

            if any(w in q_lower for w in ["capacity", "ton", "litre", "liter", "storage", "gb", "ram"]):
                cap = p.get('capacity')
                if cap:
                    return f"The capacity/spec of **{prod_name}** is **{cap}**."

            if any(w in q_lower for w in ["feature", "specs", "specification", "compressor", "motor"]):
                feat = p.get('features')
                if feat:
                    return f"Key features of **{prod_name}**: {feat}"

            # Check retrieved chunks for specific answer line if attribute wasn't directly matched
            if retrieved_chunks:
                query_words = [kw for kw in q_lower.split() if len(kw) > 3 and kw not in ["what", "which", "where", "tell", "about", "show"]]
                for chunk in retrieved_chunks:
                    text = chunk.get("text", "")
                    for line in text.split("\n"):
                        line_clean = line.strip(" -*#")
                        if line_clean and any(kw in line_clean.lower() for kw in query_words):
                            return f"Based on the documentation for **{prod_name}**:\n{line_clean}"

            # Default concise summary for single product without raw paragraph chunk dumping
            return (
                f"**{prod_name}** ({p.get('brand')})\n"
                f"- **Price**: ₹{p.get('price_inr'):,.2f}\n"
                f"- **Capacity**: {p.get('capacity')}\n"
                f"- **Energy Rating**: {p.get('energy_rating_stars')} Star (Annual Power: {p.get('annual_power_kwh')} kWh)\n"
                f"- **Warranty**: {p.get('warranty_terms')}"
            )

        # Multi-product comparison query response
        if structured_products:
            output = [f"### Side-by-Side Product Comparison for: '{query}'\n"]
            output.append("| Metric | " + " | ".join([p.get('product_name', 'Product') for p in structured_products]) + " |")
            output.append("|---" * (len(structured_products) + 1) + "|")
            output.append("| **Price** | " + " | ".join([f"₹{p.get('price_inr'):,.2f}" if p.get('price_inr') else 'N/A' for p in structured_products]) + " |")
            output.append("| **Capacity** | " + " | ".join([str(p.get('capacity', 'N/A')) for p in structured_products]) + " |")
            output.append("| **Energy Rating** | " + " | ".join([f"{p.get('energy_rating_stars')} Star" if p.get('energy_rating_stars') else 'N/A' for p in structured_products]) + " |")
            output.append("| **Annual Power (kWh)** | " + " | ".join([f"{p.get('annual_power_kwh')} kWh" if p.get('annual_power_kwh') else 'N/A' for p in structured_products]) + " |")
            output.append("| **Warranty** | " + " | ".join([str(p.get('warranty_terms', 'N/A')) for p in structured_products]) + " |")
            return "\n".join(output)

        return "I could not find reliable information matching your query."

