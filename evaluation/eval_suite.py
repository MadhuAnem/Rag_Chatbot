import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import time
from typing import List, Dict, Any
from retrieval.hybrid_retriever import HybridRetriever
from scoring.tco_calculator import TCOCalculator
from database.db_manager import DatabaseManager

# Fix stdout encoding for Windows console
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

TEST_BENCHMARK_SET = [
    {
        "query": "Which AC is best under INR 50,000 with 5-star energy rating?",
        "expected_category": "air_conditioner",
        "expected_max_price": 50000.0,
        "expected_min_star": 5
    },
    {
        "query": "Compare LG and Samsung refrigerators.",
        "expected_category": "refrigerator",
        "expected_brands": ["LG", "Samsung"]
    },
    {
        "query": "Which washing machine consumes less electricity?",
        "expected_category": "washing_machine"
    }
]

def run_rag_evaluation():
    print("==================================================")
    print("    RAG SYSTEM ACCURACY & FAITHFULNESS BENCHMARK  ")
    print("==================================================")

    retriever = HybridRetriever()
    db = DatabaseManager()

    total_tests = len(TEST_BENCHMARK_SET)
    passed_intent = 0
    passed_numerical = 0
    latencies = []

    for idx, item in enumerate(TEST_BENCHMARK_SET, 1):
        q = item["query"]
        t0 = time.time()
        res = retriever.retrieve(q, top_k=5)
        latency = time.time() - t0
        latencies.append(latency)

        parsed = res["parsed_query"]
        prods = res["structured_products"]

        # Intent & Entity Evaluation
        category_match = (parsed.get("category") == item.get("expected_category"))
        if category_match:
            passed_intent += 1

        # Numerical Bounds Evaluation
        num_ok = True
        if item.get("expected_max_price"):
            for p in prods:
                if p.get("price_inr", 0) > item["expected_max_price"]:
                    num_ok = False
        if num_ok:
            passed_numerical += 1

        print(f"Test [{idx}/{total_tests}]: '{q}'")
        print(f"  -> Category Intent Match: {'PASS' if category_match else 'FAIL'} ({parsed.get('category')})")
        print(f"  -> Numerical Bounds Check: {'PASS' if num_ok else 'FAIL'}")
        print(f"  -> Products Returned: {len(prods)} | Documents Chunks: {len(res['retrieved_documents'])}")
        print(f"  -> Latency: {latency:.3f}s\n")

    avg_latency = sum(latencies) / len(latencies)
    print("--------------------------------------------------")
    print(f"BENCHMARK SUMMARY RESULTS:")
    print(f"  -> Intent Classification Precision: {(passed_intent / total_tests) * 100:.1f}%")
    print(f"  -> Numerical Bounds Faithfulness:  {(passed_numerical / total_tests) * 100:.1f}%")
    print(f"  -> Average Retrieval Latency:       {avg_latency:.3f} seconds")
    print("==================================================")

if __name__ == "__main__":
    run_rag_evaluation()
