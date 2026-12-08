from typing import List, Dict, Any

class ProductComparisonEngine:
    """
    Builds structured side-by-side product comparison matrix with calculated delta metrics.
    """

    @classmethod
    def compare_products(cls, products: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not products:
            return {"matrix": {}, "deltas": {}, "summary": "No products provided for comparison."}

        keys_to_compare = [
            "brand", "model", "price_inr", "category", "capacity",
            "energy_rating_stars", "annual_power_kwh", "warranty_terms",
            "comprehensive_warranty_years", "compressor_motor_warranty_years",
            "customer_rating", "features"
        ]

        matrix = {key: {} for key in keys_to_compare}

        for prod in products:
            p_name = prod.get("product_name", prod.get("id", "Product"))
            for key in keys_to_compare:
                matrix[key][p_name] = prod.get(key, "N/A")

        # Calculate Deltas if 2 products
        deltas = {}
        if len(products) >= 2:
            p1, p2 = products[0], products[1]
            n1 = p1.get("product_name", "Product 1")
            n2 = p2.get("product_name", "Product 2")

            p1_price = float(p1.get("price_inr", 0) or 0)
            p2_price = float(p2.get("price_inr", 0) or 0)
            price_diff = p1_price - p2_price

            p1_kwh = float(p1.get("annual_power_kwh", 0) or 0)
            p2_kwh = float(p2.get("annual_power_kwh", 0) or 0)
            kwh_diff = p1_kwh - p2_kwh

            # Assuming standard ₹8.0 per kWh power tariff in India
            annual_power_cost_diff = kwh_diff * 8.0

            deltas = {
                "comparison_pair": f"{n1} vs {n2}",
                "price_difference_inr": round(abs(price_diff), 2),
                "cheaper_product": n1 if price_diff < 0 else n2,
                "annual_power_kwh_difference": round(abs(kwh_diff), 2),
                "more_energy_efficient_product": n1 if kwh_diff < 0 else n2,
                "estimated_annual_electricity_cost_savings_inr": round(abs(annual_power_cost_diff), 2)
            }

        return {
            "products_count": len(products),
            "matrix": matrix,
            "deltas": deltas
        }
