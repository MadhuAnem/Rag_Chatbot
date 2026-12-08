import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import time
from typing import Dict, Any, List

try:
    from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
    from fastapi.middleware.cors import CORSMiddleware
    HAS_FASTAPI = True
except ImportError:
    HAS_FASTAPI = False
    class FastAPI:
        def __init__(self, **kwargs):
            pass
        def get(self, path):
            def decorator(func): return func
            return decorator
        def post(self, path):
            def decorator(func): return func
            return decorator
        def add_middleware(self, *args, **kwargs):
            pass

from api.schemas import SearchRequest, CompareRequest, RecommendRequest, TCORequest, ChatRequest
from database.db_manager import DatabaseManager
from database.seed_data import seed_database
from retrieval.hybrid_retriever import HybridRetriever
from comparison.comparison_engine import ProductComparisonEngine
from scoring.scoring_engine import ScoringEngine
from scoring.quality_evaluator import QualityEvaluator
from scoring.tco_calculator import TCOCalculator
from llm.llm_client import LLMClient
from llm.citation_engine import CitationEngine
from chatbot.memory_manager import MemoryManager
from ingestion.document_parser import DocumentParser
from chunking.intelligent_chunker import IntelligentChunker
from vectorstore.vector_manager import VectorStoreManager
from metadata.metadata_extractor import MetadataExtractor

app = FastAPI(
    title="Production RAG Chatbot API for Appliances & Electronics",
    version="1.0.0",
    description="End-to-End RAG system providing product search, comparison, weighted scoring, TCO analysis, and citation-backed recommendations."
)

if HAS_FASTAPI:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# Services Singleton Initialization
db = DatabaseManager()
seed_database()
retriever = HybridRetriever()
llm = LLMClient()
memory = MemoryManager()
parser = DocumentParser()
chunker = IntelligentChunker()
vector_store = VectorStoreManager()

@app.get("/")
def read_root():
    return {"status": "online", "message": "Production RAG Chatbot Backend API Service running."}

@app.post("/api/v1/search")
def search_products(req: SearchRequest):
    start_time = time.time()
    results = retriever.retrieve(req.query, top_k=req.top_k)
    citations = CitationEngine.format_citations(results["retrieved_documents"])
    
    return {
        "latency_sec": round(time.time() - start_time, 3),
        "parsed_query": results["parsed_query"],
        "structured_products": results["structured_products"],
        "retrieved_documents": results["retrieved_documents"],
        "citations": citations
    }

@app.post("/api/v1/compare")
def compare_products(req: CompareRequest):
    if not req.product_ids:
        return {"error": "Provide at least one product ID."}

    products = []
    for pid in req.product_ids:
        p = db.get_product_by_id(pid)
        if p:
            products.append(p)

    if not products:
        return {"error": "No matching products found for given IDs."}

    comp_result = ProductComparisonEngine.compare_products(products)
    scores = [ScoringEngine.score_product(p) for p in products]

    return {
        "comparison_matrix": comp_result["matrix"],
        "deltas": comp_result["deltas"],
        "scores": scores
    }

@app.post("/api/v1/recommend")
def recommend_products(req: RecommendRequest):
    products = db.query_products(
        category=req.category,
        max_price=req.max_price,
        min_star=req.min_energy_star,
        limit=10
    )

    scored_products = []
    for p in products:
        score_info = ScoringEngine.score_product(p)
        quality_info = QualityEvaluator.evaluate_quality(p, [])
        scored_products.append({
            "product": p,
            "score": score_info["final_score"],
            "sub_scores": score_info["sub_scores"],
            "quality_tier": quality_info["quality_tier"],
            "evidence": quality_info["supporting_evidence"]
        })

    scored_products.sort(key=lambda x: x["score"], reverse=True)

    return {
        "category": req.category,
        "recommendations_count": len(scored_products),
        "recommendations": scored_products
    }

@app.post("/api/v1/tco")
def calculate_tco(req: TCORequest):
    product = db.get_product_by_id(req.product_id)
    if not product:
        return {"error": f"Product {req.product_id} not found."}

    tco_res = TCOCalculator.calculate_tco(
        product=product,
        ownership_years=req.ownership_years,
        installation_cost=req.installation_cost,
        annual_maintenance=req.annual_maintenance
    )
    return tco_res

@app.post("/api/v1/chat")
def chat_endpoint(req: ChatRequest):
    session_id = req.session_id or "default"
    resolved_query = memory.resolve_followup_query(session_id, req.query)
    
    retrieval_res = retriever.retrieve(resolved_query, top_k=5)
    struct_prods = retrieval_res["structured_products"]
    docs = retrieval_res["retrieved_documents"]

    comp_data = None
    if len(struct_prods) >= 2:
        comp_data = ProductComparisonEngine.compare_products(struct_prods)

    llm_answer = llm.generate_response(
        query=resolved_query,
        structured_products=struct_prods,
        retrieved_chunks=docs,
        comparison_data=comp_data
    )

    citations = CitationEngine.format_citations(docs)
    memory.add_turn(session_id, req.query, llm_answer, struct_prods)

    return {
        "session_id": session_id,
        "resolved_query": resolved_query,
        "answer": llm_answer,
        "structured_products": struct_prods,
        "citations": citations
    }
