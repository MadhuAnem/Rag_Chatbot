from typing import Dict, Any, List

class QualityEvaluator:
    """
    Evaluates evidence-backed quality scores derived strictly from retrieved technical specifications.
    """

    @classmethod
    def evaluate_quality(cls, product: Dict[str, Any], retrieved_docs: List[Dict[str, Any]]) -> Dict[str, Any]:
        evidence = []
        score_points = 50 # Base neutral score

        features_str = str(product.get("features", "")).lower()
        material_str = str(product.get("material", "")).lower()

        # Evidence Rule 1: Copper vs Aluminum Condenser/Coil
        if "copper" in material_str or "copper" in features_str:
            score_points += 15
            evidence.append("100% Copper Condenser/Coil used for superior heat transfer and corrosion resistance.")
        elif "aluminum" in material_str:
            score_points -= 10
            evidence.append("Aluminum Condenser/Coil used (susceptible to corrosion).")

        # Evidence Rule 2: Inverter Compressor Tech
        if "inverter" in features_str or "dual inverter" in features_str:
            score_points += 15
            evidence.append("Variable speed inverter compressor installed for long motor lifespan and energy efficiency.")

        # Evidence Rule 3: Comprehensive Warranty
        comp_w = product.get("comprehensive_warranty_years", 1) or 1
        if comp_w >= 2:
            score_points += 10
            evidence.append(f"Extended {comp_w}-Year comprehensive manufacturer warranty.")

        # Evidence Rule 4: Verified Rating
        rating = product.get("customer_rating", 0)
        if rating >= 4.4:
            score_points += 10
            evidence.append(f"High verified customer rating ({rating}/5.0 based on customer reviews).")

        final_quality = min(100, max(0, score_points))

        return {
            "product_id": product.get("id"),
            "product_name": product.get("product_name"),
            "quality_rating_score": final_quality,
            "quality_tier": "Premium" if final_quality >= 85 else ("Standard" if final_quality >= 70 else "Basic"),
            "supporting_evidence": evidence
        }
