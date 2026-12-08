-- Relational Database Schema for Electronic Equipment & Home Appliances RAG Chatbot

CREATE TABLE IF NOT EXISTS products (
    id TEXT PRIMARY KEY,
    brand TEXT NOT NULL,
    model TEXT NOT NULL,
    product_name TEXT NOT NULL,
    category TEXT NOT NULL,
    subcategory TEXT,
    price_inr REAL,
    currency TEXT DEFAULT 'INR',
    capacity TEXT,
    dimensions TEXT,
    weight_kg REAL,
    power_consumption_w REAL,
    annual_power_kwh REAL,
    energy_rating_stars INTEGER,
    features TEXT,
    material TEXT,
    color TEXT,
    warranty_terms TEXT,
    comprehensive_warranty_years INTEGER,
    compressor_motor_warranty_years INTEGER,
    certification TEXT,
    customer_rating REAL,
    review_count INTEGER,
    source TEXT,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS specifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id TEXT NOT NULL,
    spec_key TEXT NOT NULL,
    spec_value TEXT NOT NULL,
    unit TEXT,
    FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS pricing_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id TEXT NOT NULL,
    price_inr REAL NOT NULL,
    recorded_date DATE NOT NULL,
    retailer TEXT,
    FOREIGN KEY(product_id) REFERENCES products(id)
);

CREATE TABLE IF NOT EXISTS maintenance_estimates (
    product_id TEXT PRIMARY KEY,
    installation_cost_inr REAL DEFAULT 0,
    annual_maintenance_inr REAL DEFAULT 0,
    salvage_value_pct REAL DEFAULT 15,
    FOREIGN KEY(product_id) REFERENCES products(id)
);

CREATE INDEX IF NOT EXISTS idx_products_category ON products(category);
CREATE INDEX IF NOT EXISTS idx_products_brand ON products(brand);
CREATE INDEX IF NOT EXISTS idx_products_price ON products(price_inr);
CREATE INDEX IF NOT EXISTS idx_products_energy ON products(energy_rating_stars);
