from typing import Dict, Any, List

class TCOCalculator:
    """
    Total Cost of Ownership (TCO) Calculator over 1, 3, 5, and 10 year projection horizons.
    """

    ELECTRICITY_TARIFF_PER_KWH = 8.0 # Standard INR per kWh in India

    @classmethod
    def calculate_tco(
        cls,
        product: Dict[str, Any],
        ownership_years: int = 5,
        installation_cost: float = 1500.0,
        annual_maintenance: float = 1000.0,
        salvage_rate_pct: float = 15.0
    ) -> Dict[str, Any]:
        purchase_price = float(product.get("price_inr", 0) or 0)
        annual_kwh = float(product.get("annual_power_kwh", 0) or 0)

        annual_electricity_cost = annual_kwh * cls.ELECTRICITY_TARIFF_PER_KWH
        total_electricity_cost = annual_electricity_cost * ownership_years
        total_maintenance_cost = annual_maintenance * ownership_years
        estimated_salvage_value = purchase_price * (salvage_rate_pct / 100.0)

        total_cost_of_ownership = (
            purchase_price +
            installation_cost +
            total_electricity_cost +
            total_maintenance_cost -
            estimated_salvage_value
        )

        return {
            "product_id": product.get("id"),
            "product_name": product.get("product_name"),
            "ownership_years": ownership_years,
            "breakdown": {
                "purchase_price_inr": round(purchase_price, 2),
                "installation_cost_inr": round(installation_cost, 2),
                "annual_electricity_cost_inr": round(annual_electricity_cost, 2),
                "total_electricity_cost_inr": round(total_electricity_cost, 2),
                "total_maintenance_cost_inr": round(total_maintenance_cost, 2),
                "estimated_salvage_value_inr": round(estimated_salvage_value, 2)
            },
            "total_cost_of_ownership_inr": round(total_cost_of_ownership, 2),
            "effective_monthly_cost_inr": round(total_cost_of_ownership / (ownership_years * 12), 2)
        }
