import re
from typing import Dict, Any
from preprocessing.normalizer import DataNormalizer

class MetadataExtractor:
    """
    Extracts structured product metadata fields from unstructured text content or document names.
    """

    KNOWN_CATEGORIES = {
        "air_conditioner": ["ac", "air conditioner", "inverter ac", "split ac", "window ac"],
        "refrigerator": ["fridge", "refrigerator", "double door", "single door", "side by side"],
        "washing_machine": ["washer", "washing machine", "front load", "top load"],
        "television": ["tv", "television", "oled", "qled", "4k smart tv", "led tv"],
        "laptop": ["laptop", "notebook", "macbook"],
        "microwave_oven": ["microwave", "oven", "convection microwave"],
        "smartphone": ["smartphone", "phone", "mobile", "iphone", "galaxy"],
        "tablet": ["tablet", "ipad", "tab"],
        "smartwatch": ["smartwatch", "fitness band", "tracker", "apple watch"],
        "audio_device": ["headphone", "earbuds", "tws", "soundbar", "speaker", "airpods"],
        "water_purifier": ["water purifier", "ro purifier", "purifier"],
        "air_purifier": ["air purifier", "hepa purifier"],
        "vacuum_cleaner": ["vacuum", "robot vacuum", "stick vacuum"],
        "dishwasher": ["dishwasher", "dish washer"],
        "water_heater": ["water heater", "geyser"],
        "kitchen_appliance": ["air fryer", "induction", "chimney", "mixer"],
        "gaming_console": ["playstation", "ps5", "xbox", "nintendo"],
        "smart_home": ["smart speaker", "echo", "nest", "security camera", "smart plug"],
        "desktop_pc": ["desktop", "imac", "alienware", "workstation"],
        "monitor": ["monitor", "gaming monitor", "ultrawide"],
        "ereader": ["ereader", "kindle", "kobo", "boox"],
        "camera_drone": ["camera", "drone", "action camera", "dji", "gopro", "insta360"],
        "projector": ["projector", "laser projector"],
        "smart_lighting": ["smart light", "philips hue", "smart bulb"]
    }
    KNOWN_BRANDS = [
        "LG", "Samsung", "Daikin", "Voltas", "Whirlpool", "Sony", "Dell", "HP", "Panasonic", "IFB", "Haier", "Bosch",
        "Apple", "Google", "OnePlus", "Xiaomi", "RealMe", "Vivo", "Oppo", "Lenovo", "ASUS", "Acer",
        "Bose", "JBL", "Sennheiser", "Boat", "Marshall", "Kent", "Aquaguard", "Pureit", "Dyson",
        "Roborock", "Ecovacs", "Philips", "AO Smith", "Havells", "Racold", "V-Guard", "Ninja",
        "Prestige", "Wonderchef", "Faber", "Glen", "Microsoft", "Nintendo", "Amazon", "TP-Link", "Godrej",
        "Nothing", "Alienware", "Razer", "Corsair", "Logitech", "BenQ", "ViewSonic", "XGIMI", "Anker",
        "GoPro", "DJI", "Insta360", "Canon", "Nikon", "Kindle", "Kobo", "Boult", "Fire-Boltt", "Poco",
        "iQOO", "Blue Star", "Carrier", "Hitachi", "Lloyd", "Orient", "Crompton", "Morphy Richards",
        "Toshiba", "Sharp", "Electrolux"
    ]

    @classmethod
    def extract_metadata(cls, text: str, filename: str = "", extra: Dict[str, Any] = None) -> Dict[str, Any]:
        combined = f"{filename}\n{text[:2000]}"

        # Brand Detection
        brand = "Unknown"
        for b in cls.KNOWN_BRANDS:
            if re.search(r'\b' + re.escape(b) + r'\b', combined, re.IGNORECASE):
                brand = b
                break

        # Category Detection
        category = "general"
        for cat, keywords in cls.KNOWN_CATEGORIES.items():
            for kw in keywords:
                if re.search(r'\b' + re.escape(kw) + r'\b', combined, re.IGNORECASE):
                    category = cat
                    break
            if category != "general":
                break

        # Model Detection
        model_match = re.search(r'\b([A-Z0-9]{4,15}(?:-[A-Z0-9]{2,8})?)\b', combined)
        model = model_match.group(1) if model_match else "Generic"

        # Price Extraction
        price_val = DataNormalizer.normalize_price(text[:3000])

        # Energy Star Rating
        star_val = DataNormalizer.normalize_energy_rating(text[:3000])

        # Capacity
        capacity = DataNormalizer.normalize_capacity(text[:3000], category)

        # Annual Power Consumption
        annual_power = DataNormalizer.normalize_power_consumption(text[:3000])

        # Warranty Years
        warranty = DataNormalizer.normalize_warranty(text[:3000])

        metadata = {
            "product_name": f"{brand} {model}".strip(),
            "brand": brand,
            "model": model,
            "category": category,
            "subcategory": category,
            "document_type": cls._infer_doc_type(filename, text),
            "source": "official_documentation",
            "country": "India",
            "price_inr": price_val or 0.0,
            "energy_rating_stars": star_val or 0,
            "capacity": capacity,
            "annual_power_kwh": annual_power or 0.0,
            "warranty_years": warranty,
            "publication_date": "2026-01-01"
        }

        if extra:
            metadata.update(extra)

        return metadata

    @staticmethod
    def _infer_doc_type(filename: str, text: str) -> str:
        f_lower = filename.lower()
        if "spec" in f_lower or "datasheet" in f_lower:
            return "manufacturer_spec"
        elif "manual" in f_lower:
            return "user_manual"
        elif "warranty" in f_lower:
            return "warranty_doc"
        elif "bee" in f_lower or "energy" in f_lower or "cert" in f_lower:
            return "official_certification"
        elif "price" in f_lower:
            return "price_list"
        elif "review" in f_lower:
            return "customer_review"
        return "general_doc"
