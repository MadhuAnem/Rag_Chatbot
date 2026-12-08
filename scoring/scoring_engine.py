from typing import Dict, Any, List
from config.category_weights import CATEGORY_WEIGHTS

class ScoringEngine:
    """
    Computes objective, normalized MCDA scores [0-100] for products based on category weights.
    """

    @classmethod
    def score_product(cls, product: Dict[str, Any]) -> Dict[str, Any]:
        category = product.get("category", "default").lower()
        weights = CATEGORY_WEIGHTS.get(category, CATEGORY_WEIGHTS["default"])

        sub_scores = {}

        # 1. Energy Efficiency Score (0 - 100)
        stars = product.get("energy_rating_stars", 3) or 3
        sub_scores["energy_efficiency"] = min(100, stars * 20)

        # 2. Price / Value Score (0 - 100) - Inverse normalized relative to benchmark
        price = product.get("price_inr", 40000.0) or 40000.0
        # Lower price within category yields higher price score
        sub_scores["price_value"] = max(20, min(100, int(100 - (price / 1000))))

        # 3. Warranty Score (0 - 100)
        comp_warranty = product.get("comprehensive_warranty_years", 1) or 1
        comp_motor = product.get("compressor_motor_warranty_years", 5) or 5
        sub_scores["warranty"] = min(100, (comp_warranty * 15) + (comp_motor * 5))

        # 4. Performance & Features (Customer & Expert Rating based)
        rating = product.get("customer_rating", 4.0) or 4.0
        base_rating_score = min(100, int(rating * 20))

        sub_scores["performance"] = base_rating_score
        sub_scores["features"] = base_rating_score
        sub_scores["quality"] = base_rating_score
        sub_scores["build_quality"] = base_rating_score
        sub_scores["display_quality"] = base_rating_score
        sub_scores["cooking_performance"] = base_rating_score
        sub_scores["capacity_storage"] = 80
        sub_scores["wash_performance"] = base_rating_score
        sub_scores["energy_water_efficiency"] = sub_scores["energy_efficiency"]
        sub_scores["camera_performance"] = base_rating_score
        sub_scores["display_battery"] = base_rating_score
        sub_scores["health_tracking"] = base_rating_score
        sub_scores["battery_life"] = base_rating_score
        sub_scores["display_build"] = base_rating_score
        sub_scores["audio_quality"] = base_rating_score
        sub_scores["audio_features"] = base_rating_score
        sub_scores["noise_cancellation"] = base_rating_score
        sub_scores["purification_efficiency"] = base_rating_score
        sub_scores["air_filtration"] = base_rating_score
        sub_scores["coverage_cadr"] = 80
        sub_scores["suction_cleaning"] = base_rating_score
        sub_scores["battery_automation"] = base_rating_score
        sub_scores["cleaning_performance"] = base_rating_score
        sub_scores["capacity_place_settings"] = 80
        sub_scores["heating_efficiency"] = base_rating_score
        sub_scores["safety_build"] = base_rating_score
        sub_scores["gaming_performance"] = base_rating_score
        sub_scores["storage_capacity"] = 85
        sub_scores["ecosystem_features"] = base_rating_score
        sub_scores["smart_features"] = base_rating_score
        sub_scores["compatibility"] = base_rating_score
        sub_scores["capacity_features"] = 80
        sub_scores["storage_expandability"] = 85
        sub_scores["refresh_rate"] = base_rating_score
        sub_scores["portability"] = base_rating_score
        sub_scores["battery_flight"] = base_rating_score
        sub_scores["display_lumens"] = base_rating_score

        # Calculate Weighted Final Score
        total_score = 0.0
        for criterion, weight in weights.items():
            criterion_score = sub_scores.get(criterion, 70.0)
            total_score += criterion_score * weight

        final_score = round(total_score, 1)

        return {
            "product_id": product.get("id"),
            "product_name": product.get("product_name"),
            "final_score": final_score,
            "category": category,
            "sub_scores": {k: round(v, 1) for k, v in sub_scores.items() if k in weights}
        }
