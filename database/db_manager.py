import sqlite3
import os
from typing import Dict, Any, List, Optional
from config.settings import DB_PATH

class DatabaseManager:
    """
    Manages SQLite database connections, schema creation, product insertion, and structured SQL filtering.
    """

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.init_db()

    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
        if os.path.exists(schema_path):
            with open(schema_path, 'r', encoding='utf-8') as f:
                schema_sql = f.read()
            with self.get_connection() as conn:
                conn.executescript(schema_sql)

    def upsert_product(self, product: Dict[str, Any]):
        sql = """
        INSERT INTO products (
            id, brand, model, product_name, category, subcategory, price_inr,
            capacity, dimensions, weight_kg, power_consumption_w, annual_power_kwh,
            energy_rating_stars, features, material, color, warranty_terms,
            comprehensive_warranty_years, compressor_motor_warranty_years,
            certification, customer_rating, review_count, source
        ) VALUES (
            :id, :brand, :model, :product_name, :category, :subcategory, :price_inr,
            :capacity, :dimensions, :weight_kg, :power_consumption_w, :annual_power_kwh,
            :energy_rating_stars, :features, :material, :color, :warranty_terms,
            :comprehensive_warranty_years, :compressor_motor_warranty_years,
            :certification, :customer_rating, :review_count, :source
        ) ON CONFLICT(id) DO UPDATE SET
            price_inr=excluded.price_inr,
            annual_power_kwh=excluded.annual_power_kwh,
            customer_rating=excluded.customer_rating,
            last_updated=CURRENT_TIMESTAMP;
        """
        defaults = {
            "subcategory": None, "dimensions": "N/A", "weight_kg": 0.0,
            "power_consumption_w": 0.0, "annual_power_kwh": 0.0,
            "energy_rating_stars": 0, "features": "", "material": "N/A",
            "color": "N/A", "warranty_terms": "Standard Warranty",
            "comprehensive_warranty_years": 1, "compressor_motor_warranty_years": 5,
            "certification": "BIS/BEE", "customer_rating": 4.0, "review_count": 50,
            "source": "official_spec"
        }
        full_prod = {**defaults, **product}
        with self.get_connection() as conn:
            conn.execute(sql, full_prod)

    def query_products(
        self,
        category: Optional[str] = None,
        brand: Optional[str] = None,
        max_price: Optional[float] = None,
        min_price: Optional[float] = None,
        min_star: Optional[int] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        query = "SELECT * FROM products WHERE 1=1"
        params = []

        if category and category.lower() != 'all':
            query += " AND LOWER(category) = LOWER(?)"
            params.append(category)
        if brand and brand.lower() != 'all':
            query += " AND LOWER(brand) = LOWER(?)"
            params.append(brand)
        if max_price:
            query += " AND price_inr <= ?"
            params.append(max_price)
        if min_price:
            query += " AND price_inr >= ?"
            params.append(min_price)
        if min_star:
            query += " AND energy_rating_stars >= ?"
            params.append(min_star)

        query += " ORDER BY price_inr ASC LIMIT ?"
        params.append(limit)

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def get_product_by_id(self, product_id: str) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
