from typing import List, Dict, Any, Optional

try:
    from pydantic import BaseModel, Field
    HAS_PYDANTIC = True
except ImportError:
    HAS_PYDANTIC = False
    class BaseModel:
        def __init__(self, **kwargs):
            for k, v in kwargs.items():
                setattr(self, k, v)
        def dict(self):
            return self.__dict__

    def Field(default=None, **kwargs):
        return default

class ProductSchema(BaseModel):
    id: str
    brand: str
    model: str
    product_name: str
    category: str
    price_inr: float
    capacity: Optional[str] = None
    annual_power_kwh: Optional[float] = None
    energy_rating_stars: Optional[int] = None
    features: Optional[str] = None
    warranty_terms: Optional[str] = None
    customer_rating: Optional[float] = None

class SearchRequest(BaseModel):
    query: str
    top_k: int = 5
    category: Optional[str] = None

class CompareRequest(BaseModel):
    product_ids: List[str]

class RecommendRequest(BaseModel):
    category: str
    max_price: Optional[float] = None
    min_energy_star: Optional[int] = None
    weights: Optional[Dict[str, float]] = None

class TCORequest(BaseModel):
    product_id: str
    ownership_years: int = 5
    installation_cost: float = 1500.0
    annual_maintenance: float = 1000.0

class ChatRequest(BaseModel):
    query: str
    session_id: Optional[str] = "default_session"
