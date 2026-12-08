import re
from typing import Optional, Union, Dict, Any, Tuple

class DataNormalizer:
    """
    Normalizes specifications, prices, capacities, energy ratings, dimensions,
    and warranty terms into standard canonical formats as defined by the Ingestion Manifest.
    """

    @staticmethod
    def normalize_price(val: Any) -> Optional[float]:
        """Convert '₹49,999', 'INR 49,999', '49999.00' to float 49999.0."""
        if val is None:
            return None
        text = str(val).replace(',', '').strip()
        match = re.search(r'(\d+(?:\.\d+)?)', text)
        if match:
            try:
                return float(match.group(1))
            except ValueError:
                return None
        return None

    @classmethod
    def normalize_price_str(cls, val: Any) -> str:
        """Convert '₹49,999' -> '49999.0 INR'."""
        num = cls.normalize_price(val)
        return f"{num} INR" if num is not None else ""

    @staticmethod
    def normalize_capacity(val: Any, category: str = "") -> str:
        """
        Normalize capacity across all 24 categories:
        - 1.5T / 1.5 tons -> '1.5 Ton'
        - 260 L / 260l -> '260 L'
        - 6 Kg / 6kg -> '6.0 kg'
        - 240Hz -> '240 Hz'
        - 1.5 KVA / 1500VA -> '1500 VA'
        - 32" / 32 inch -> '32 in'
        """
        if not val:
            return ""
        text = str(val).strip()

        # AC Tonnage: 1.5T -> 1.5 Ton
        ton_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:ton|tons|t)\b', text, re.IGNORECASE)
        if ton_match:
            return f"{float(ton_match.group(1))} Ton"

        # Inverter / UPS: 1.5 KVA / 1500VA -> 1500 VA
        kva_match = re.search(r'(\d+(?:\.\d+)?)\s*kva\b', text, re.IGNORECASE)
        if kva_match:
            va_val = int(float(kva_match.group(1)) * 1000)
            return f"{va_val} VA"
        va_match = re.search(r'(\d+)\s*va\b', text, re.IGNORECASE)
        if va_match:
            return f"{int(va_match.group(1))} VA"

        # Washing Machine load: 6 Kg / 6kg -> 6.0 kg
        kg_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:kg|kilos|kilogram)\b', text, re.IGNORECASE)
        if kg_match:
            return f"{float(kg_match.group(1)):.1f} kg"

        # Liters: Refrigerator, Microwave, Water Purifier, Geyser, Cooler
        liter_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:l|liter|liters|litres)\b', text, re.IGNORECASE)
        if liter_match:
            return f"{int(float(liter_match.group(1)))} L"

        # Screen Size: 32" / 32 inch -> 32 in
        inch_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:inch|inches|\"|\'-inch|in)\b', text, re.IGNORECASE)
        if inch_match:
            val_num = float(inch_match.group(1))
            return f"{int(val_num) if val_num.is_integer() else val_num} in"

        # Refresh Rate: 240Hz -> 240 Hz
        hz_match = re.search(r'(\d+)\s*(?:hz|hertz)\b', text, re.IGNORECASE)
        if hz_match:
            return f"{int(hz_match.group(1))} Hz"

        # Storage / RAM (GB / TB for Smartphones, Laptops, Tablets, Consoles)
        tb_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:tb|terabyte)\b', text, re.IGNORECASE)
        if tb_match:
            return f"{int(float(tb_match.group(1)))} TB"

        gb_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:gb|gigabyte)\b', text, re.IGNORECASE)
        if gb_match:
            return f"{int(float(gb_match.group(1)))} GB"

        # Suction Power (Pa for Vacuum Cleaners)
        pa_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:pa|pascal)\b', text, re.IGNORECASE)
        if pa_match:
            return f"{int(float(pa_match.group(1)))} Pa"

        # Place Settings (Dishwashers)
        place_match = re.search(r'(\d+)\s*(?:place|place settings)\b', text, re.IGNORECASE)
        if place_match:
            return f"{int(place_match.group(1))} Place Settings"

        # Battery capacity (mAh)
        mah_match = re.search(r'(\d+)\s*(?:mah)\b', text, re.IGNORECASE)
        if mah_match:
            return f"{int(mah_match.group(1))} mAh"

        # Airflow (CMH / m³/hr for Chimneys)
        cmh_match = re.search(r'(\d+)\s*(?:m3/hr|cmh|m³/hr)\b', text, re.IGNORECASE)
        if cmh_match:
            return f"{int(cmh_match.group(1))} m³/hr"

        return text

    @staticmethod
    def normalize_power_consumption(val: Any) -> Optional[float]:
        """Convert '850 kWh/yr', '850 Units/Year', '850.5' -> float 850.5 (kWh/year)."""
        if not val:
            return None
        text = str(val).replace(',', '').strip()
        match = re.search(r'(\d+(?:\.\d+)?)', text)
        if match:
            return float(match.group(1))
        return None

    @staticmethod
    def normalize_energy_rating(val: Any) -> Optional[int]:
        """Convert '5 Star', '5-Star', '5⭐', '5star' -> int 5."""
        if not val:
            return None
        text = str(val).strip()
        match = re.search(r'(\d+)', text)
        if match:
            star = int(match.group(1))
            if 1 <= star <= 5:
                return star
        return None

    @classmethod
    def normalize_energy_rating_str(cls, val: Any) -> str:
        """Convert '5⭐ / 5 Star' -> '5-star (BEE)'."""
        star = cls.normalize_energy_rating(val)
        return f"{star}-star (BEE)" if star else ""

    @staticmethod
    def parse_dimensions_mm(val: str) -> Dict[str, Optional[int]]:
        """
        Parses dimension string variants into length_mm, depth_mm, height_mm:
        '555 x 637 x 1545 mm' or '555/637/1545'
        """
        result = {"length_mm": None, "depth_mm": None, "height_mm": None}
        if not val:
            return result
        nums = [int(float(n)) for n in re.findall(r'(\d+(?:\.\d+)?)', str(val))]
        if len(nums) >= 3:
            result["length_mm"] = nums[0]
            result["depth_mm"] = nums[1]
            result["height_mm"] = nums[2]
        return result

    @staticmethod
    def parse_warranty_detailed(val: Any) -> Dict[str, Any]:
        """
        Parses raw warranty string into canonical dictionary:
        '2 Yr + 5 Yr Compressor' ->
        {'warranty_general_months': 24, 'warranty_component_months': 60, 'component': 'compressor'}
        """
        res = {
            "warranty_general_months": 12,
            "warranty_component_months": 12,
            "component": "general"
        }
        if not val:
            return res

        text = str(val).strip()
        
        # General warranty parsing
        gen_match = re.search(r'(\d+)\s*(?:yr|year|years|months|mo)\b', text, re.IGNORECASE)
        if gen_match:
            num = int(gen_match.group(1))
            if 'mo' in text.lower() or 'month' in text.lower():
                res["warranty_general_months"] = num
            else:
                res["warranty_general_months"] = num * 12

        # Component warranty parsing (e.g. Compressor, Motor, PCB, Magnetron)
        comp_match = re.search(r'(\d+)\s*(?:yr|year|years|months|mo)\s*(?:on\s*)?([a-zA-Z\s]+)', text, re.IGNORECASE)
        if comp_match:
            c_num = int(comp_match.group(1))
            comp_name = comp_match.group(2).strip().lower()
            if any(term in comp_name for term in ["compressor", "motor", "pcb", "panel", "magnetron", "heating element"]):
                res["warranty_component_months"] = c_num * 12 if 'month' not in comp_match.group(0).lower() else c_num
                res["component"] = comp_name

        return res

    @staticmethod
    def normalize_warranty(val: Any) -> str:
        """Convert '24 months', '2 Years', '2 yrs' -> '2 Years'."""
        if not val:
            return "1 Year"
        text = str(val).strip()
        month_match = re.search(r'(\d+)\s*(?:month|months)\b', text, re.IGNORECASE)
        if month_match:
            years = int(month_match.group(1)) // 12
            return f"{years} Years" if years > 1 else f"{years} Year"
        
        year_match = re.search(r'(\d+)\s*(?:year|years|yr|yrs)\b', text, re.IGNORECASE)
        if year_match:
            yrs = int(year_match.group(1))
            return f"{yrs} Years" if yrs > 1 else "1 Year"

        return text

    @classmethod
    def normalize_product_payload(cls, data: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize an entire dictionary payload of product specs."""
        data = data.copy()
        if "price" in data:
            data["price"] = cls.normalize_price(data["price"])
        if "price_inr" in data:
            data["price_inr"] = cls.normalize_price(data["price_inr"])
        if "capacity" in data:
            data["capacity"] = cls.normalize_capacity(data["capacity"], data.get("category", ""))
        if "annual_power_kwh" in data:
            data["annual_power_kwh"] = cls.normalize_power_consumption(data["annual_power_kwh"])
        if "energy_rating" in data:
            data["energy_rating"] = cls.normalize_energy_rating(data["energy_rating"])
        return data
