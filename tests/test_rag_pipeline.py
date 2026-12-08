import os
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

try:
    import pytest  # type: ignore
except ImportError:
    pytest = None
from preprocessing.normalizer import DataNormalizer
from database.db_manager import DatabaseManager
from database.seed_data import seed_database
from chunking.intelligent_chunker import IntelligentChunker
from retrieval.query_parser import QueryParser
from retrieval.hybrid_retriever import HybridRetriever
from comparison.comparison_engine import ProductComparisonEngine
from scoring.scoring_engine import ScoringEngine
from scoring.quality_evaluator import QualityEvaluator
from scoring.tco_calculator import TCOCalculator
from llm.llm_client import LLMClient

def test_expanded_gadget_categories():
    # Test query parser on smartphone query
    sp_parsed = QueryParser.parse_query("Recommend best 5G Apple iPhone under ₹140,000")
    assert sp_parsed["category"] == "smartphone"
    assert "Apple" in sp_parsed["target_brands"]
    assert sp_parsed["max_price"] == 140000.0

    # Test query parser on audio device query
    aud_parsed = QueryParser.parse_query("Compare Sony WH-1000XM5 and Apple AirPods Pro headphones")
    assert aud_parsed["category"] == "audio_device"
    assert "Sony" in aud_parsed["target_brands"]
    assert "Apple" in aud_parsed["target_brands"]

    # Test query parser on robot vacuum query
    vc_parsed = QueryParser.parse_query("Best Roborock vacuum cleaner with 6000 Pa suction")
    assert vc_parsed["category"] == "vacuum_cleaner"
    assert "Roborock" in vc_parsed["target_brands"]
    assert vc_parsed["capacity"] == "6000 PA"

    # Test normalizers for storage & battery
    assert DataNormalizer.normalize_capacity("256 GB") == "256 GB"
    assert DataNormalizer.normalize_capacity("1 TB") == "1 TB"
    assert DataNormalizer.normalize_capacity("5000 mAh") == "5000 mAh"
    assert DataNormalizer.normalize_capacity("6000 Pa") == "6000 Pa"

    # Test query parser on drone and monitor queries
    drone_parsed = QueryParser.parse_query("Compare DJI Mini 4 Pro drone and GoPro camera")
    assert drone_parsed["category"] == "camera_drone"
    assert "DJI" in drone_parsed["target_brands"]
    assert "GoPro" in drone_parsed["target_brands"]

    mon_parsed = QueryParser.parse_query("Samsung 240Hz OLED gaming monitor under ₹130,000")
    assert mon_parsed["category"] == "monitor"
    assert "Samsung" in mon_parsed["target_brands"]
    assert mon_parsed["capacity"] == "240 HZ"

    # Test normalizers for Hz, Lumens, Mins
    assert DataNormalizer.normalize_capacity("240 Hz") == "240 Hz"
    assert DataNormalizer.normalize_capacity("2300 ANSI Lumens") == "2300 ANSI Lumens"
    assert DataNormalizer.normalize_capacity("34 Mins") == "34 Mins"

    # Test database seeding for new brands & categories
    db = DatabaseManager()
    seed_database()
    drones = db.query_products(category="camera_drone")
    assert len(drones) >= 2

    desktops = db.query_products(category="desktop_pc")
    assert len(desktops) >= 2

    nothing_phones = db.query_products(brand="Nothing")
    assert len(nothing_phones) >= 1

    # Test MCDA scoring for drones & monitors
    drone_score = ScoringEngine.score_product(drones[0])
    assert drone_score["final_score"] > 50.0


def test_database_and_seed():
    db = DatabaseManager()
    seed_database()
    products = db.query_products(category="air_conditioner")
    assert len(products) >= 1
    ac = products[0]
    assert ac["brand"] in ["LG", "Samsung", "Daikin"]

def test_intelligent_chunker():
    chunker = IntelligentChunker(target_chunk_size=300)
    sample_text = """
    ## Specifications
    Capacity: 1.5 Ton
    Power: 1450 W
    Energy Star: 5 Star

    ## Features
    Dual Inverter Compressor with 100% Copper condenser coil.
    """
    meta = {"brand": "LG", "model": "TS-Q19YNZE", "filename": "lg_ac.pdf"}
    chunks = chunker.chunk_document(sample_text, meta)
    assert len(chunks) >= 1
    assert "Section: Specifications" in chunks[0]["text"] or "Section: Features" in chunks[0]["text"]

def test_query_parser():
    parsed = QueryParser.parse_query("Which 5-star AC under ₹50,000 consumes less electricity?")
    assert parsed["intent"] in ["RECOMMEND", "SEARCH_SPECS", "BEST_VALUE"]
    assert parsed["category"] == "air_conditioner"
    assert parsed["max_price"] == 50000.0
    assert parsed["min_energy_star"] == 5

def test_comparison_engine():
    p1 = {
        "id": "AC1", "product_name": "LG AC", "price_inr": 45000.0,
        "annual_power_kwh": 750.0, "energy_rating_stars": 5
    }
    p2 = {
        "id": "AC2", "product_name": "Samsung AC", "price_inr": 48000.0,
        "annual_power_kwh": 800.0, "energy_rating_stars": 5
    }
    comp = ProductComparisonEngine.compare_products([p1, p2])
    assert comp["products_count"] == 2
    assert "deltas" in comp
    assert comp["deltas"]["price_difference_inr"] == 3000.0
    assert comp["deltas"]["cheaper_product"] == "LG AC"

def test_mcda_scoring_engine():
    p = {
        "id": "AC1", "product_name": "LG AC", "category": "air_conditioner",
        "price_inr": 45000.0, "annual_power_kwh": 744.0, "energy_rating_stars": 5,
        "customer_rating": 4.5
    }
    score_info = ScoringEngine.score_product(p)
    assert score_info["final_score"] > 50.0

def test_tco_calculator():
    p = {
        "id": "AC1", "product_name": "LG AC", "price_inr": 45000.0, "annual_power_kwh": 744.0
    }
    tco = TCOCalculator.calculate_tco(p, ownership_years=5, installation_cost=1500.0, annual_maintenance=1000.0)
    assert tco["ownership_years"] == 5
    assert tco["total_cost_of_ownership_inr"] > 45000.0

def test_llm_fallback():
    llm = LLMClient()
    # Test multi-product comparison query
    resp = llm.generate_response(
        query="Compare LG and Samsung ACs",
        structured_products=[
            {"product_name": "LG AC", "brand": "LG", "price_inr": 45000.0, "capacity": "1.5 Ton", "energy_rating_stars": 5, "annual_power_kwh": 744.0, "warranty_terms": "10 Yrs"},
            {"product_name": "Samsung AC", "brand": "Samsung", "price_inr": 48000.0, "capacity": "1.5 Ton", "energy_rating_stars": 5, "annual_power_kwh": 758.0, "warranty_terms": "10 Yrs"}
        ],
        retrieved_chunks=[]
    )
    assert "LG AC" in resp
    assert "Samsung AC" in resp

    # Test single attribute question (warranty)
    warr_resp = llm.generate_response(
        query="What is the warranty of Philips Mixer Grinder?",
        structured_products=[
            {"product_name": "Philips 750W Mixer Grinder", "brand": "Philips", "price_inr": 4299.0, "warranty_terms": "2 Years Product, 5 Years Motor"}
        ],
        retrieved_chunks=[{"text": "Full document chunk text paragraph that should not be dumped.", "metadata": {}}]
    )
    assert "warranty" in warr_resp.lower()
    assert "2 Years Product" in warr_resp
    assert "Verified Documentation Context" not in warr_resp

