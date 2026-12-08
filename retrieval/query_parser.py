import re
from typing import Dict, Any, List

class QueryParser:
    """
    NLP Intent Classifier & Entity Extractor that converts user queries into structured filters and preferences.
    """

    CATEGORIES = {
        "air_conditioner": ["ac", "air conditioner", "cooling", "inverter ac", "split ac", "window ac"],
        "refrigerator": ["fridge", "refrigerator", "freezer", "double door", "single door", "side by side"],
        "washing_machine": ["washer", "washing machine", "front load", "top load", "washer dryer"],
        "television": ["tv", "television", "oled", "qled", "display", "screen", "4k tv"],
        "laptop": ["laptop", "notebook", "macbook", "chromebook"],
        "microwave_oven": ["microwave", "oven", "convection microwave"],
        "smartphone": ["smartphone", "phone", "mobile", "iphone", "android phone", "galaxy"],
        "tablet": ["tablet", "ipad", "tab"],
        "smartwatch": ["smartwatch", "watch", "fitness band", "tracker", "apple watch"],
        "audio_device": ["headphone", "earbuds", "earphone", "tws", "soundbar", "speaker", "airpods"],
        "water_purifier": ["water purifier", "ro purifier", "purifier", "kent", "aquaguard"],
        "air_purifier": ["air purifier", "hepa purifier", "air cleaner"],
        "vacuum_cleaner": ["vacuum", "vacuum cleaner", "robot vacuum", "stick vacuum", "roborock"],
        "dishwasher": ["dishwasher", "dish washer"],
        "water_heater": ["water heater", "geyser", "water geyser"],
        "kitchen_appliance": ["air fryer", "induction", "chimney", "mixer", "blender", "fryer"],
        "gaming_console": ["playstation", "ps5", "xbox", "nintendo", "console", "gaming console"],
        "smart_home": ["smart speaker", "echo", "nest", "security camera", "smart plug", "smart display"],
        "desktop_pc": ["desktop", "pc", "imac", "alienware", "workstation", "gaming pc", "all in one pc"],
        "monitor": ["monitor", "display monitor", "gaming monitor", "ultrawide", "oled monitor"],
        "ereader": ["ereader", "e-reader", "kindle", "kobo", "boox", "paperwhite"],
        "camera_drone": ["camera", "drone", "action camera", "vlogging camera", "dji", "gopro", "insta360"],
        "projector": ["projector", "laser projector", "smart projector", "4k projector"],
        "smart_lighting": ["smart light", "smart bulb", "philips hue", "doorbell", "smart lock"]
    }

    BRANDS = [
        "LG", "Samsung", "Daikin", "Voltas", "Whirlpool", "Sony", "Dell", "HP", "IFB", "Haier", "Bosch",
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
    def parse_query(cls, query: str) -> Dict[str, Any]:
        q_lower = query.lower()

        # 1. Intent Classification
        intent = "SEARCH_SPECS"
        if any(w in q_lower for w in ["compare", "versus", "vs", "difference"]):
            intent = "COMPARE"
        elif any(w in q_lower for w in ["best", "recommend", "top", "which one should i buy"]):
            intent = "RECOMMEND"
        elif any(w in q_lower for w in ["tco", "cost of ownership", "total cost", "maintenance cost"]):
            intent = "TCO_CALCULATE"
        elif any(w in q_lower for w in ["value for money", "cheapest", "budget"]):
            intent = "BEST_VALUE"

        # 2. Extract Category (Handling Plurals)
        category = "all"
        for cat, keywords in cls.CATEGORIES.items():
            for kw in keywords:
                if re.search(r'\b' + re.escape(kw) + r's?\b', q_lower):
                    category = cat
                    break
            if category != "all":
                break

        # 3. Extract Brands mentioned
        extracted_brands = []
        for b in cls.BRANDS:
            if re.search(r'\b' + re.escape(b) + r'\b', query, re.IGNORECASE):
                extracted_brands.append(b)

        # 4. Extract Price / Budget limits
        max_price = None
        min_price = None
        under_match = re.search(r'(?:under|below|less than|<|budget of)\s*(?:rs\.?|inr|₹)?\s*(\d+(?:,\d+)*)', q_lower)
        if under_match:
            max_price = float(under_match.group(1).replace(',', ''))

        above_match = re.search(r'(?:above|over|more than|>)\s*(?:rs\.?|inr|₹)?\s*(\d+(?:,\d+)*)', q_lower)
        if above_match:
            min_price = float(above_match.group(1).replace(',', ''))

        # 5. Extract Energy Rating (Star)
        star_rating = None
        star_match = re.search(r'(\d)\s*-?\s*(?:star|star rating)', q_lower)
        if star_match:
            star_rating = int(star_match.group(1))

        # 6. Extract Capacity / Spec Units
        capacity = None
        cap_match = re.search(r'(\d+(?:\.\d+)?)\s*(ton|l|liters|kg|inch|gb|tb|mah|pa|place|hz|lumens|ansi|mp|mins)', q_lower)
        if cap_match:
            capacity = f"{cap_match.group(1)} {cap_match.group(2).upper()}"

        return {
            "raw_query": query,
            "intent": intent,
            "category": category,
            "target_brands": extracted_brands,
            "max_price": max_price,
            "min_price": min_price,
            "min_energy_star": star_rating,
            "capacity": capacity
        }
