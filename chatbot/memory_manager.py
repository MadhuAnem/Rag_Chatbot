from typing import List, Dict, Any, Optional

class MemoryManager:
    """
    Manages session-based conversation context, message history, and entity tracking across turns.
    """

    def __init__(self, max_history_turns: int = 5):
        self.max_history_turns = max_history_turns
        self.sessions: Dict[str, Dict[str, Any]] = {}

    def get_or_create_session(self, session_id: str) -> Dict[str, Any]:
        if session_id not in self.sessions:
            self.sessions[session_id] = {
                "history": [],
                "active_products": [],
                "active_category": None
            }
        return self.sessions[session_id]

    def add_turn(self, session_id: str, user_query: str, assistant_response: str, products_context: List[Dict[str, Any]] = None):
        session = self.get_or_create_session(session_id)
        session["history"].append({
            "user": user_query,
            "assistant": assistant_response
        })
        
        # Keep window
        if len(session["history"]) > self.max_history_turns:
            session["history"] = session["history"][-self.max_history_turns:]

        if products_context:
            session["active_products"] = products_context
            if len(products_context) > 0 and products_context[0].get("category"):
                session["active_category"] = products_context[0]["category"]

    def resolve_followup_query(self, session_id: str, current_query: str) -> str:
        session = self.get_or_create_session(session_id)
        active_prods = session.get("active_products", [])
        
        q_lower = current_query.lower()

        # Followup pronoun resolution (e.g., "Which one consumes less power?", "What about warranty?")
        if any(w in q_lower for w in ["which one", "them", "those", "what about warranty", "what about price", "it"]):
            if active_prods:
                prod_names = ", ".join([p.get("product_name", "") for p in active_prods])
                return f"{current_query} (Context Products: {prod_names})"

        return current_query

    def clear_session(self, session_id: str):
        if session_id in self.sessions:
            del self.sessions[session_id]
