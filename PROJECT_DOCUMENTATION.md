# Production-Ready RAG Chatbot System: Electronics & Home Appliances
## Technical Architecture, Implementation Manual, and Operating Guide

---

## 1. Executive Overview

This system is an end-to-end, evidence-backed Retrieval-Augmented Generation (RAG) assistant designed for searching, evaluating, comparing, calculating Total Cost of Ownership (TCO), and recommending electronic gadgets, smart devices, and home appliances.

The system addresses critical challenges in modern consumer electronics decisions:
1. **Multi-Source Data Ingestion**: Processes unstructured datasheets, user manuals, BEE energy rating certificates, and structured CSV/SQL product records.
2. **Canonical Normalization**: Standardizes non-uniform specifications (`1.5T`, `1.5 Ton` $\rightarrow$ `1.5 Ton`; `₹49,999` $\rightarrow$ `49999.0 INR`; `256GB` $\rightarrow$ `256 GB`; `240Hz` $\rightarrow$ `240 Hz`).
3. **Dual Storage Architecture**: Combines relational metadata filtering (SQLite/PostgreSQL) with vector semantic search (ChromaDB).
4. **NLP Query Parser**: Intent classification (`COMPARE`, `RECOMMEND`, `SEARCH_SPECS`, `TCO_CALCULATE`, `BEST_VALUE`) and entity extraction across 24 product categories and 75+ global brands.
5. **Weighted MCDA Scoring Engine**: Multi-Criteria Decision Analysis customized per product category.
6. **1 to 10 Year TCO Calculator**: Projects total operating costs including purchase, installation, electricity usage, maintenance, and salvage value.
7. **Strict Anti-Hallucination Guardrails & Source Citation**: Enforces grounding and source priority hierarchy (Manufacturer Specs > BEE Certifications > Retailers > Customer Reviews).

---

## 2. System Architecture & Data Flow

```mermaid
flowchart TD
    %% 1. Ingestion Layer
    subgraph INGESTION["1. Data Ingestion & OCR Layer"]
        A1["📄 Unstructured Specs & Manuals (PDF/DOCX/HTML)"]
        A2["🖼️ Scanned Certifications & Spec Images (PNG/JPG)"]
        A3["📊 Structured Product Specs & Prices (CSV/SQL)"]
        
        B1["Document Extractor (extractor.py)"]
        B2["Tesseract OCR Engine (ocr_engine.py)"]
        B3["SQLite DB Manager (db_manager.py)"]

        A1 --> B1
        A2 --> B2 --> B1
        A3 --> B3
    end

    %% 2. Processing Layer
    subgraph PREPROCESSING["2. Preprocessing, Chunking & Indexing"]
        C1["Data Normalizer (normalizer.py)<br/>• Price: ₹49,999 ➔ 49999.0<br/>• Spec: 1.5T ➔ 1.5 Ton<br/>• RAM/Storage: 256GB ➔ 256 GB<br/>• Display: 240Hz ➔ 240 Hz"]
        C2["Metadata Tagger (metadata_extractor.py)<br/>• Brand & Category Tagging<br/>• Source Priority Ranking"]
        C3["Intelligent Chunker (intelligent_chunker.py)<br/>• Section-Aware Splitting<br/>• Markdown Table Preservation"]
        C4["SentenceTransformers Embedding Engine<br/>(all-MiniLM-L6-v2)"]
        C5["ChromaDB Vector Store (vector_manager.py)<br/>• Persisted Vector Index"]

        B1 --> C1 --> C2 --> C3 --> C4 --> C5
        B3 -->|"Product Records"| SQL_DB[("SQLite Products DB<br/>(products.db)")]
    end

    %% 3. Query & Retrieval Layer
    subgraph RETRIEVAL["3. Query Processing & Hybrid Retrieval"]
        USER["👤 User Query"] --> D1["NLP Query Parser (query_parser.py)<br/>• Intent Classifier (COMPARE/RECOMMEND/TCO)<br/>• Entity Extractor (24 Categories, 75+ Brands)<br/>• Budget Ceiling & Star Rating Filter"]
        
        D1 -->|"Structured Metadata Filters"| E1["SQL Hybrid Search<br/>(db_manager.py)"]
        D1 -->|"Semantic Text Embedding"| E2["ChromaDB Cosine Search<br/>(vector_manager.py)"]

        SQL_DB --> E1
        C5 --> E2

        E1 --> E3["Reciprocal Rank Fusion Reranker (reranker.py)<br/>• Combined Top-K Reranking"]
        E2 --> E3
    end

    %% 4. Analytical Engines
    subgraph ANALYTICAL["4. Analytical & Decision Engines"]
        E3 --> F1["Comparison Engine (comparison_engine.py)<br/>• Spec Matrix & Metric Deltas"]
        E3 --> F2["MCDA Scoring Engine (scoring_engine.py)<br/>• Category Weighted Score (0-100)"]
        E3 --> F3["TCO Calculator (tco_calculator.py)<br/>• 1-10 Year Operating Cost"]
        E3 --> F4["Quality Evaluator (quality_evaluator.py)<br/>• Evidence Tier Verification"]
    end

    subgraph LLM_LAYER["5. LLM Grounding & Citation Layer"]
        F1 & F2 & F3 & F4 & E3 --> G1["Prompt Guardrails (prompt_templates.py)<br/>• Grounding Rules & Anti-Hallucination"]
        G1 --> G2["Google Gemini / LLM Client (llm_client.py)<br/>• Factual Response Generation"]
        G2 --> G3["Citation Engine (citation_engine.py)<br/>• Footnote & Document Attributions"]
    end

    %% 6. UI & API Layer
    subgraph OUTLETS["6. Deployment Interfaces"]
        G3 --> H1["⚡ FastAPI REST Backend Server<br/>(http://localhost:8000/docs)"]
        G3 --> H2["🖥️ Streamlit Interactive UI Dashboard<br/>(http://localhost:8501)"]
    end
```

---

## 3. Directory Structure & Module Breakdown

```text
C:\Madhu\Rag_Chatbot\
├── api/
│   ├── main.py                     # FastAPI application & REST endpoint handlers
│   └── schemas.py                  # Pydantic request & response validation schemas
├── chatbot/
│   └── memory_manager.py           # Multi-turn conversation state & context resolver
├── chunking/
│   └── intelligent_chunker.py      # Section-aware document chunker & table preserver
├── comparison/
│   └── comparison_engine.py        # Side-by-side spec matrix & delta calculator
├── config/
│   ├── category_weights.py         # MCDA scoring weights for 24 categories
│   └── settings.py                 # System constants, API keys & environment config
├── data/                           # Unstructured datasheets categorized by device type
│   ├── air_conditioners/
│   ├── audio_devices/
│   ├── cameras_drones/
│   ├── desktop_pcs/
│   ├── dishwashers/
│   ├── gaming_consoles/
│   ├── laptops/
│   ├── microwave_ovens/
│   ├── monitors/
│   ├── refrigerators/
│   ├── smartphones/
│   ├── vacuum_cleaners/
│   └── water_purifiers/
├── database/
│   ├── db_manager.py               # SQLite/PostgreSQL CRUD manager & query builder
│   ├── schema.sql                  # Relational database schema definition
│   └── seed_data.py                # Database seeder (39 products across 24 categories)
├── embeddings/
│   └── embedding_service.py        # SentenceTransformer vector embedding generator
├── evaluation/
│   └── eval_suite.py               # RAG benchmark evaluation suite (Context Precision, Recall)
├── frontend/
│   ├── app.py                      # Streamlit interactive web dashboard UI
│   └── styles.css                  # Custom CSS stylesheet for glassmorphism UI
├── ingestion/
│   ├── document_parser.py          # Unified multi-format document parser
│   ├── extractor.py                # PDF, DOCX, HTML & CSV text/table extractor
│   └── ocr_engine.py               # Tesseract OCR engine with PIL fallback
├── llm/
│   ├── citation_engine.py          # Footnote & citation formatter
│   ├── llm_client.py               # Gemini API client with fallback handler
│   └── prompt_templates.py         # Grounding & anti-hallucination system prompts
├── metadata/
│   └── metadata_extractor.py       # Regex & rule-based product tagger
├── preprocessing/
│   ├── normalizer.py               # Price, capacity, power, star rating normalizer
│   └── text_cleaner.py             # Whitespace cleaner & de-duplicator
├── retrieval/
│   ├── hybrid_retriever.py         # Combined SQL + Vector retriever
│   ├── query_parser.py             # Intent classifier & entity extractor
│   └── reranker.py                 # Reciprocal Rank Fusion (RRF) reranker
├── scoring/
│   ├── quality_evaluator.py        # Evidence verification & quality tier classifier
│   ├── scoring_engine.py           # MCDA weighted scoring model (0-100 score)
│   └── tco_calculator.py           # 1, 3, 5, 10-year Total Cost of Ownership engine
├── scripts/
│   ├── ingest_all.py               # Batch document parsing & vector indexing pipeline
│   └── update_pipeline.py          # File watcher for continuous ingestion
├── tests/
│   └── test_rag_pipeline.py        # Pytest automated test suite
├── Dockerfile                      # Container build definition
├── docker-compose.yml              # Multi-container orchestration (FastAPI + Streamlit)
├── requirements.txt                # Python package dependency manifest
└── README.md                       # Quickstart guide
```

---

## 4. Step-by-Step RAG Pipeline Execution Process

The system processes data and user queries through an 8-step sequential pipeline:

```mermaid
flowchart LR
    S1["Step 1: Data Ingestion & OCR"] --> S2["Step 2: Spec Normalization"]
    S2 --> S3["Step 3: Intelligent Chunking & Embedding"]
    S3 --> S4["Step 4: Query Intent & Entity Extraction"]
    S4 --> S5["Step 5: Hybrid SQL + Vector Retrieval"]
    S5 --> S6["Step 6: Analytical Scoring & TCO Calculations"]
    S6 --> S7["Step 7: Grounded LLM Prompt Assembly"]
    S7 --> S8["Step 8: Citation Footnotes & UI/API Rendering"]
```

---

### Step 1: Raw Data Ingestion & Optical Character Recognition (OCR)
- **Primary Modules**: [ingestion/extractor.py](file:///c:/Madhu/Rag_Chatbot/ingestion/extractor.py), [ingestion/ocr_engine.py](file:///c:/Madhu/Rag_Chatbot/ingestion/ocr_engine.py), [database/db_manager.py](file:///c:/Madhu/Rag_Chatbot/database/db_manager.py)
- **What Happens**:
  1. **Structured Data**: Product specification spreadsheets or databases (`CSV`, `XLSX`, `SQL`) are loaded directly into the SQLite `products` relational database using `db_manager.py`.
  2. **Unstructured Documents**: Specification PDFs, user manuals, HTML product pages, and Word documents (`DOCX`) are ingested by `DocumentExtractor`.
  3. **Scanned Images & Certificates**: If a document contains scanned image pages (e.g. BEE energy certificates or spec sheets), it is automatically routed to `OCREngine`, which uses PIL and Tesseract OCR to extract image text.

---

### Step 2: Specification Normalization & Data Cleansing
- **Primary Module**: [preprocessing/normalizer.py](file:///c:/Madhu/Rag_Chatbot/preprocessing/normalizer.py)
- **What Happens**:
  Raw specification text from datasheets or retailer websites is often non-uniform and messy. `DataNormalizer` applies regular expression matchers and transformation rules to standardise all metrics into canonical formats:
  - **Prices**: Transforms `"₹1,34,900"`, `"INR 134,900.00"`, `"134900.0"` $\rightarrow$ `134900.0` (Float).
  - **Air Conditioner Capacity**: Transforms `"1.5T"`, `"1.5 Tons"`, `"1.5 ton"` $\rightarrow$ `"1.5 Ton"`.
  - **Refrigerator & Microwave Capacity**: Transforms `"260 Litres"`, `"260l"` $\rightarrow$ `"260 L"`.
  - **Washing Machine Capacity**: Transforms `"7.0 kg"`, `"7kg"` $\rightarrow$ `"7 kg"`.
  - **Memory & Storage**: Transforms `"256GB"`, `"1TB"` $\rightarrow$ `"256 GB"`, `"1 TB"`.
  - **Displays & Screens**: Transforms `"24-inch"`, `"55\""`, `"24 inch"` $\rightarrow$ `"24.0 Inch"`, `"55.0 Inch"`.
  - **Refresh Rate**: Transforms `"240Hz"`, `"240 hertz"` $\rightarrow$ `"240 Hz"`.
  - **Suction Power**: Transforms `"6000 Pa"`, `"6000 pascals"` $\rightarrow$ `"6000 Pa"`.
  - **Energy Ratings**: Transforms `"5 Star"`, `"5-Star"`, `"5star"` $\rightarrow$ `5` (Integer).
  - **Warranties**: Transforms `"24 months"`, `"2 yrs"` $\rightarrow$ `"2 Years"`.

---

### Step 3: Section-Aware Intelligent Chunking & Embedding Generation
- **Primary Modules**: [chunking/intelligent_chunker.py](file:///c:/Madhu/Rag_Chatbot/chunking/intelligent_chunker.py), [embeddings/embedding_service.py](file:///c:/Madhu/Rag_Chatbot/embeddings/embedding_service.py), [vectorstore/vector_manager.py](file:///c:/Madhu/Rag_Chatbot/vectorstore/vector_manager.py)
- **What Happens**:
  1. **Section Splitting**: `IntelligentChunker` parses markdown headers (`## Specifications`, `## Features`, `## Maintenance`, `## Warranty`) to divide text into semantic sections.
  2. **Table Preservation**: Markdown tables (e.g. spec comparison grids) are detected and kept intact in a single chunk so table rows are never split across chunks.
  3. **Context Header Prepending**: Every chunk is prefixed with metadata header context:
     `[<Brand> <Model> | Section: <SectionTitle>]`
  4. **Vector Embedding Generation**: Chunks are passed to `EmbeddingService`, which converts text into 384-dimensional dense floating-point vector arrays using HuggingFace `SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")`.
  5. **Vector DB Persist**: Embedded vector chunks and metadata tags are stored in ChromaDB vector collection persistent store (`vectorstore/chroma_db`).

---

### Step 4: User Query Parsing & Entity/Intent Extraction
- **Primary Module**: [retrieval/query_parser.py](file:///c:/Madhu/Rag_Chatbot/retrieval/query_parser.py)
- **What Happens**:
  When a user submits a query (e.g. *"Compare LG and Samsung 1.5 ton 5-star ACs under ₹50,000"*), `QueryParser` performs NLP intent classification and entity extraction:
  1. **Intent Classification**:
     - Contains `"compare"`, `"vs"`, `"versus"` $\rightarrow$ Intent: `COMPARE`
     - Contains `"best"`, `"recommend"`, `"top"` $\rightarrow$ Intent: `RECOMMEND`
     - Contains `"tco"`, `"cost of ownership"`, `"electricity cost"` $\rightarrow$ Intent: `TCO_CALCULATE`
     - Contains `"budget"`, `"value for money"`, `"cheapest"` $\rightarrow$ Intent: `BEST_VALUE`
     - Default $\rightarrow$ Intent: `SEARCH_SPECS`
  2. **Category Identification**: Matches synonyms across 24 product categories (`"ac"` $\rightarrow$ `"air_conditioner"`, `"iphone"` $\rightarrow$ `"smartphone"`, `"drone"` $\rightarrow$ `"camera_drone"`).
  3. **Brand Extraction**: Identifies mentioned brands from a 75+ global brand dictionary (`["LG", "Samsung"]`).
  4. **Budget Extraction**: Parses regex patterns (`"under ₹50,000"` $\rightarrow$ `max_price = 50000.0`).
  5. **Star Rating Extraction**: Parses energy ratings (`"5-star"` $\rightarrow$ `min_energy_star = 5`).
  6. **Capacity Units Extraction**: Parses capacity values (`"1.5 ton"` $\rightarrow$ `capacity = "1.5 TON"`).

---

### Step 5: Hybrid SQL + Vector Retrieval & Reranking
- **Primary Modules**: [retrieval/hybrid_retriever.py](file:///c:/Madhu/Rag_Chatbot/retrieval/hybrid_retriever.py), [retrieval/reranker.py](file:///c:/Madhu/Rag_Chatbot/retrieval/reranker.py), [database/db_manager.py](file:///c:/Madhu/Rag_Chatbot/database/db_manager.py)
- **What Happens**:
  1. **SQL Relational Search**: Queries SQLite `products.db` database using exact filters (`category='air_conditioner'`, `price_inr <= 50000`, `energy_rating_stars >= 5`).
  2. **Vector Semantic Search**: Queries ChromaDB vector store for top-K text chunks whose vector embeddings have highest cosine similarity to the query embedding.
  3. **Reciprocal Rank Fusion (RRF)**: `Reranker` combines candidate lists from SQL structured search and ChromaDB vector search into a unified score using RRF:
     $$\text{RRF Score}(d) = \sum_{m \in M} \frac{1}{k + r_m(d)}$$
     where $r_m(d)$ is the rank of document $d$ in system $m$, and $k=60$.

---

### Step 6: Analytical Engines Execution
- **Primary Modules**: [comparison/comparison_engine.py](file:///c:/Madhu/Rag_Chatbot/comparison/comparison_engine.py), [scoring/scoring_engine.py](file:///c:/Madhu/Rag_Chatbot/scoring/scoring_engine.py), [scoring/tco_calculator.py](file:///c:/Madhu/Rag_Chatbot/scoring/tco_calculator.py)
- **What Happens**:
  1. **Side-by-Side Comparison Matrix**: If 2 or more products are retrieved, `ProductComparisonEngine` builds a side-by-side spec table and calculates metric deltas:
     - **Price Delta**: Identifies lower price product and calculates difference in INR.
     - **Power Delta**: Identifies lower annual power consumption product and calculates kWh savings.
     - **Electricity Cost Savings**: Calculates annual INR savings: $\Delta \text{kWh} \times ₹8.0$.
  2. **Weighted MCDA Scoring**: `ScoringEngine` evaluates each product against category-specific criteria weights from [config/category_weights.py](file:///c:/Madhu/Rag_Chatbot/config/category_weights.py) to produce an overall score out of 100.
  3. **TCO Calculation**: `TCOCalculator` calculates total operating costs over 1, 3, 5, or 10 years:
     $$\text{TCO} = \text{Purchase Price} + \text{Installation} + (\text{Annual Power kWh} \times 8.0 \times Y) + (\text{Annual Maintenance} \times Y) - \text{Salvage Credit}$$

---

### Step 7: Prompt Assembly & Anti-Hallucination Guardrails
- **Primary Modules**: [llm/prompt_templates.py](file:///c:/Madhu/Rag_Chatbot/llm/prompt_templates.py), [llm/llm_client.py](file:///c:/Madhu/Rag_Chatbot/llm/llm_client.py)
- **What Happens**:
  1. **Prompt Assembly**: Assembles system instructions, user query, structured product records, retrieved document chunks, comparison matrices, and TCO metrics into a single unified prompt.
  2. **Strict Grounding Rules**:
     - Enforces Source Priority Hierarchy: Manufacturer Specs > BEE Certificates > Retailer Data > Reviews.
     - Anti-Hallucination Constraint: If a spec is not present in context, LLM is instructed to explicitly state:
       *"I could not find reliable information about this specification in the available sources."*
  3. **LLM Generation**: Sends prompt to Google Gemini API (`gemini-2.5-flash`). If offline or no API key is set, routes to factual rule-based generator (`_generate_fallback`).

---

### Step 8: Citation Engine Footnotes & Response Rendering
- **Primary Modules**: [llm/citation_engine.py](file:///c:/Madhu/Rag_Chatbot/llm/citation_engine.py), [api/main.py](file:///c:/Madhu/Rag_Chatbot/api/main.py), [frontend/app.py](file:///c:/Madhu/Rag_Chatbot/frontend/app.py)
- **What Happens**:
  1. **Citation Formatting**: `CitationEngine` inspects metadata of retrieved chunks used in response and appends formatted footnote markdown references:
     `- **[1]** lg_15t_ac_spec.md (LG TS-Q19YNZE) - Section: Specifications`
  2. **UI & API Response**:
     - **Streamlit Web UI (`:8501`)**: Renders response with markdown tables, metric delta badges, TCO breakdown charts, and clickable source footnotes.
     - **FastAPI REST API (`:8000`)**: Returns validated JSON payloads containing response text, structured product objects, comparison matrices, and citation metadata.

---

## 5. Product Categories & Brand Coverage

The system natively supports **24 Product Categories** and over **75 Global Brands**:

| Category ID | Category Name | Primary Features / Units | Example Brands |
| :--- | :--- | :--- | :--- |
| `air_conditioner` | Air Conditioners | Ton, BEE Stars, Dual Inverter, Copper | LG, Samsung, Daikin, Voltas, Blue Star, Carrier, Hitachi |
| `refrigerator` | Refrigerators | Liters (L), Frost Free, Inverter Compressor | LG, Samsung, Whirlpool, Haier, Godrej, Bosch |
| `washing_machine` | Washing Machines | Capacity (kg), Front/Top Load, Steam Wash | IFB, LG, Samsung, Bosch, Whirlpool, Panasonic |
| `television` | Televisions | Screen Size (Inch), 4K UHD, OLED, QLED | Sony, Samsung, LG, OnePlus, Xiaomi, TCL |
| `laptop` | Laptops & Notebooks | CPU, RAM, SSD Storage (GB/TB), Battery | Apple, Dell, HP, Lenovo, ASUS, Acer, MSI |
| `microwave_oven` | Microwave Ovens | Capacity (L), Convection, Auto-Cook | LG, Samsung, IFB, Panasonic, Whirlpool |
| `smartphone` | Smartphones | Storage (GB), Camera (MP), Battery (mAh) | Apple, Samsung, Google, OnePlus, Xiaomi, Nothing, Poco |
| `tablet` | Tablets & iPads | Display (Inch), Chipset, Stylus Support | Apple, Samsung, Lenovo, Xiaomi, OnePlus |
| `smartwatch` | Smartwatches | Health Sensors, Battery Life, ECG, GPS | Apple, Samsung, Garmin, Fitbit, Noise, Fire-Boltt, Boat |
| `audio_device` | Audio & Headphones | ANC, Battery (Hrs), Drivers, Soundbar RMS | Sony, Bose, JBL, Apple, Sennheiser, Boat, Boult |
| `water_purifier` | Water Purifiers | Storage (L), RO+UV+UF+Alkaline, TDS | Kent, Aquaguard, Pureit, Havells, V-Guard |
| `air_purifier` | Air Purifiers | HEPA H13, CADR (m³/h), Coverage Area | Dyson, Xiaomi, Daikin, Philips, Honeywell, Sharp |
| `vacuum_cleaner` | Vacuum Cleaners | Suction (Pa), Auto-Empty Dock, Battery | Dyson, Roborock, Ecovacs, Xiaomi, Eureka Forbes |
| `dishwasher` | Dishwashers | Place Settings, EcoSilence Drive, Kadhai 70° | Bosch, IFB, LG, Faber, Siemens |
| `water_heater` | Water Heaters / Geysers | Capacity (L), Glass Lined Tank, Pressure Rating | AO Smith, Havells, Racold, V-Guard, Bajaj |
| `kitchen_appliance` | Kitchen Appliances | Air Fryer Capacity (L), Induction Watts | Philips, Ninja, Prestige, Wonderchef, Faber, Glen |
| `gaming_console` | Gaming Consoles | Custom GPU, Teraflops, Storage (TB) | Sony PlayStation, Microsoft Xbox, Nintendo |
| `smart_home` | Smart Home Devices | Smart Display Inch, Hub, Security Cameras | Amazon Echo, Google Nest, TP-Link Tapo, Ring |
| `desktop_pc` | Desktop PCs & iMac | CPU Cores, GPU VRAM, Liquid Cooling | Apple iMac, Alienware, Dell, HP Omen, Lenovo |
| `monitor` | Monitors & Displays | Refresh Rate (Hz), Panel Type, Resolution | Samsung Odyssey, LG UltraGear, BenQ, ViewSonic |
| `ereader` | E-Readers | E-Ink Display (ppi), Waterproof IPX8 | Amazon Kindle, Kobo, Onyx Boox |
| `camera_drone` | Action Cameras & Drones | Video 4K/5.3K, Flight Time (Mins), Weight | DJI, GoPro, Insta360, Canon, Nikon |
| `projector` | Projectors | Lumens (ANSI), Laser/LED, Dolby Vision | XGIMI, BenQ, Epson, ViewSonic, Anker Nebula |
| `smart_lighting` | Smart Lighting | Colors, Bridge Hub, Voice Assistants | Philips Hue, TP-Link, Wipro, Havells |

---

## 6. User Guide & Interface Walkthrough

### 6.1 Streamlit Interactive Dashboard (`http://localhost:8501`)

The dashboard features **6 specialized tabs**:

1. **💬 Chat Assistant**: Natural language conversational assistant that accepts complex comparative queries (e.g., *"Compare LG and Samsung 1.5 ton 5-star ACs under ₹50,000"*). Returns structured specification matrices, TCO cost breakdowns, and document footnotes.
2. **📊 Product Catalog**: Filterable structured database view. Allows filtering by Category (all 24 categories), Brand (75+ brands), and Max Budget limit.
3. **⚖️ Compare Products**: Side-by-side spec matrix comparing up to 4 selected products. Automatically calculates metrics deltas: price difference, annual electricity cost savings, and warranty advantages.
4. **🧮 TCO Calculator**: Interactive calculator to project 1, 3, 5, and 10-year operating costs with custom inputs for purchase price, installation, maintenance, and electricity tariffs.
5. **🏆 Smart Recommender**: Multi-Criteria Decision Analysis scoring matrix. Evaluates products within a category and budget, ranking them by their MCDA score (0-100).
6. **📁 Ingest Documents**: Drag-and-drop uploader to index custom PDF datasheets, user manuals, and certification files directly into ChromaDB.

---

## 7. FastAPI Backend REST API Endpoints (`http://localhost:8000`)

| Endpoint Path | HTTP Method | Request Body / Params | Description |
| :--- | :--- | :--- | :--- |
| `/api/chat` | `POST` | `ChatRequest` (`query`, `session_id`) | Conversational RAG assistant endpoint |
| `/api/products/search` | `POST` | `SearchRequest` (`query`, `category`, `max_price`) | Hybrid SQL + Vector product search |
| `/api/products/compare` | `POST` | `CompareRequest` (`product_ids`) | Generates side-by-side spec matrix & metric deltas |
| `/api/products/tco` | `POST` | `TCORequest` (`product_id`, `ownership_years`) | Computes Total Cost of Ownership breakdown |
| `/api/products/recommend` | `POST` | `RecommendRequest` (`category`, `max_price`) | Ranks products using MCDA scoring weights |
| `/api/ingest/upload` | `POST` | `UploadFile` (`file`) | Ingests and indexes user document into vector store |
| `/health` | `GET` | None | Returns backend status and component availability |

---

## 8. Installation, Setup & Operation Manual

### Step 1: Install Python Dependencies
Open terminal in `C:\Madhu\Rag_Chatbot` and run:
```bash
pip install -r requirements.txt
```

### Step 2: Seed Product Database
Seed the SQLite database with 39 structured product records:
```bash
python database/seed_data.py
```
*Output*:
```text
Seeded 39 products into SQLite database at C:\Madhu\Rag_Chatbot\database\products.db.
```

### Step 3: Run Batch Document Ingestion
Ingest and index all unstructured datasheets into ChromaDB vector store:
```bash
python scripts/ingest_all.py
```

### Step 4: Run Automated Test Suite
Verify that all unit tests pass cleanly:
```bash
python -c "import tests.test_rag_pipeline as t; t.test_expanded_gadget_categories(); t.test_database_and_seed(); t.test_intelligent_chunker(); t.test_query_parser(); t.test_comparison_engine(); t.test_mcda_scoring_engine(); t.test_tco_calculator(); t.test_llm_fallback(); print('ALL TESTS PASSED SUCCESSFULLY!')"
```

### Step 5: Launch FastAPI Backend Server
```bash
python -m uvicorn api.main:app --reload --port 8000
```
- API Documentation: [http://localhost:8000/docs](http://localhost:8000/docs)

### Step 6: Launch Streamlit User Dashboard
Open a new terminal window in `C:\Madhu\Rag_Chatbot` and run:
```bash
streamlit run frontend/app.py --server.port 8501
```
- Dashboard Access: [http://localhost:8501](http://localhost:8501)
