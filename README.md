# Production-Ready RAG Chatbot for Electronic Equipment & Home Appliances

An end-to-end, evidence-backed Retrieval-Augmented Generation (RAG) system for searching, comparing, evaluating, calculating 1-10 year Total Cost of Ownership (TCO), and recommending electronic equipment and home appliances (Refrigerators, Air Conditioners, Washing Machines, Televisions, Laptops, Microwaves, etc.).

---

## Key Features

1. **Multi-Format Ingestion**: Ingests PDF, DOCX, HTML, CSV, XLSX, and scanned images (via Tesseract OCR).
2. **Canonical Data Normalization**: Normalizes prices (`₹49,999` $\rightarrow$ `49999.0 INR`), capacity (`1.5T` $\rightarrow$ `1.5 Ton`), power consumption (`850 kWh/yr`), energy ratings (`5 Star`), and warranties.
3. **Structured Relational DB + Vector Store**: Dual storage architecture pairing SQLite/PostgreSQL metadata filtering with ChromaDB vector search.
4. **NLP Query Parser & Intent Classifier**: Classifies query intent (`COMPARE`, `RECOMMEND`, `SEARCH_SPECS`, `TCO_CALCULATE`) and extracts budget, star rating, and brand entities.
5. **Product Comparison Matrix**: Builds side-by-side specification matrices with price, power consumption, and warranty delta calculations.
6. **MCDA Scoring Engine**: Weighted Multi-Criteria Decision Analysis scoring system customized per appliance category.
7. **Total Cost of Ownership (TCO) Calculator**: Projects 1, 3, 5, and 10-year total operating costs including purchase, installation, electricity, and maintenance.
8. **Anti-Hallucination Guardrails & Source Citation**: Enforces source priority hierarchy (Manufacturer Specs > BEE Certs > Retailers > Reviews) and inline document citations.
9. **FastAPI & Interactive Streamlit UI**: Production REST API endpoints paired with an intuitive dashboard interface.

---

## Directory Structure

```
C:\Madhu\Rag_Chatbot\
├── config/
│   ├── settings.py                 # Configuration & environment settings
│   └── category_weights.py        # MCDA category scoring weights
├── data/                            # Document storage organized by category
├── database/
│   ├── schema.sql                 # SQL schema definition
│   ├── db_manager.py              # Relational database CRUD manager
│   └── seed_data.py               # Seed appliance database
├── ingestion/
│   ├── extractor.py               # Document text & table extractor
│   ├── ocr_engine.py              # Optical Character Recognition engine
│   └── document_parser.py         # Multi-format parser manager
├── preprocessing/
│   ├── normalizer.py              # Spec, price, power, rating normalizer
│   └── text_cleaner.py            # Text cleaning & de-duplication
├── metadata/
│   └── metadata_extractor.py     # Product metadata tagger
├── chunking/
│   └── intelligent_chunker.py     # Section-aware chunker
├── embeddings/
│   └── embedding_service.py       # Vector embedding generator
├── vectorstore/
│   └── vector_manager.py          # ChromaDB collection manager
├── retrieval/
│   ├── query_parser.py            # Intent & entity parser
│   ├── hybrid_retriever.py        # SQL + Vector hybrid search
│   └── reranker.py                # Reciprocal rank fusion reranker
├── comparison/
│   └── comparison_engine.py       # Product comparison matrix
├── scoring/
│   ├── scoring_engine.py          # MCDA weighted scoring model
│   ├── quality_evaluator.py       # Evidence-backed quality evaluator
│   └── tco_calculator.py          # Total Cost of Ownership engine
├── llm/
│   ├── llm_client.py              # Gemini API & fallback client
│   ├── prompt_templates.py        # Anti-hallucination prompts
│   └── citation_engine.py         # Source attribution & footnote generator
├── chatbot/
│   └── memory_manager.py          # Multi-turn session state manager
├── evaluation/
│   └── eval_suite.py              # RAG benchmark evaluation suite
├── api/
│   ├── main.py                    # FastAPI application server
│   └── schemas.py                 # Pydantic request/response schemas
├── frontend/
│   ├── app.py                     # Streamlit web user interface
│   └── styles.css                 # Custom CSS stylesheet
├── scripts/
│   ├── ingest_all.py              # Batch document ingestion
│   └── update_pipeline.py         # Continuous data watcher
├── tests/
│   └── test_rag_pipeline.py       # Automated test suite
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## Quick Start Guide

### 1. Install Dependencies
```bash
cd C:\Madhu\Rag_Chatbot
pip install -r requirements.txt
```

### 2. Seed Database & Ingest Sample Specs
```bash
python database/seed_data.py
```

### 3. Run Automated Tests
```bash
pytest tests/test_rag_pipeline.py
```

### 4. Run Benchmark Evaluation Suite
```bash
python evaluation/eval_suite.py
```

### 5. Launch FastAPI Backend Service
```bash
uvicorn api.main:app --reload --port 8000
```
*API Swagger Documentation will be accessible at: `http://localhost:8000/docs`*

### 6. Launch Streamlit Interactive UI
```bash
streamlit run frontend/app.py
```
*Open your web browser at: `http://localhost:8501`*

---

## Docker Deployment

To launch both the FastAPI backend and Streamlit UI in containers:
```bash
docker-compose up --build
```
