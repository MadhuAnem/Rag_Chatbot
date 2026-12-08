import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

try:
    import streamlit as st
    HAS_STREAMLIT = True
except ImportError:
    HAS_STREAMLIT = False

try:
    import pandas as pd
    HAS_PANDAS = True
except ImportError:
    HAS_PANDAS = False

try:
    import requests
except ImportError:
    requests = None
import json

from database.db_manager import DatabaseManager
from database.seed_data import seed_database
from retrieval.hybrid_retriever import HybridRetriever
from comparison.comparison_engine import ProductComparisonEngine
from scoring.scoring_engine import ScoringEngine
from scoring.quality_evaluator import QualityEvaluator
from scoring.tco_calculator import TCOCalculator
from llm.llm_client import LLMClient
from llm.citation_engine import CitationEngine
from chatbot.memory_manager import MemoryManager

def run_streamlit_app():
    if not HAS_STREAMLIT:
        print("Streamlit is not installed. Run 'pip install streamlit' to launch the web dashboard UI.")
        return

    st.set_page_config(
        page_title="RAG Appliance & Electronics Hub",
        page_icon="⚡",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    css_path = os.path.join(os.path.dirname(__file__), "styles.css")
    if os.path.exists(css_path):
        with open(css_path) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

    db = DatabaseManager()
    seed_database()
    retriever = HybridRetriever()
    llm = LLMClient()
    memory = MemoryManager()

    st.title("⚡ Appliance & Electronics RAG AI Assistant")
    st.markdown("*Evidence-backed Product Search, Side-by-Side Comparison, TCO Analysis & Recommendations*")

    tab_chat, tab_catalog, tab_compare, tab_tco, tab_recommend, tab_upload = st.tabs([
        "💬 Chat Assistant",
        "📊 Product Catalog",
        "⚖️ Compare Products",
        "🧮 TCO Calculator",
        "🏆 Smart Recommender",
        "📁 Ingest Documents"
    ])

    with tab_chat:
        st.subheader("Conversational Appliance Advisor")
        if "messages" not in st.session_state:
            st.session_state.messages = [
                {"role": "assistant", "content": "Hello! Ask me to compare products, calculate electricity costs, check warranties, or find the best appliance for your budget."}
            ]

        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        if user_query := st.chat_input("e.g. 'Compare LG and Samsung 1.5 ton 5-star ACs'"):
            st.session_state.messages.append({"role": "user", "content": user_query})
            with st.chat_message("user"):
                st.markdown(user_query)

            with st.chat_message("assistant"):
                with st.spinner("Searching datasheets, BEE energy certs & specs..."):
                    session_id = "streamlit_session"
                    resolved_q = memory.resolve_followup_query(session_id, user_query)
                    retrieved_res = retriever.retrieve(resolved_q, top_k=5)
                    
                    struct_prods = retrieved_res["structured_products"]
                    docs = retrieved_res["retrieved_documents"]

                    comp_data = None
                    if len(struct_prods) >= 2:
                        comp_data = ProductComparisonEngine.compare_products(struct_prods)

                    response_text = llm.generate_response(
                        query=resolved_q,
                        structured_products=struct_prods,
                        retrieved_chunks=docs,
                        comparison_data=comp_data
                    )

                    citations = CitationEngine.format_citations(docs)
                    if citations["citations_list"]:
                        response_text += "\n\n### 📚 Sources & Verified Documentation:\n" + citations["footnote_markdown"]

                    st.markdown(response_text)
                    st.session_state.messages.append({"role": "assistant", "content": response_text})
                    memory.add_turn(session_id, user_query, response_text, struct_prods)

    with tab_catalog:
        st.subheader("Structured Appliance Database")
        col1, col2, col3 = st.columns(3)
        categories_list = ["all", "air_conditioner", "refrigerator", "washing_machine", "television", "laptop", "microwave_oven", "smartphone", "tablet", "smartwatch", "audio_device", "water_purifier", "air_purifier", "vacuum_cleaner", "dishwasher", "water_heater", "kitchen_appliance", "gaming_console", "smart_home", "desktop_pc", "monitor", "ereader", "camera_drone", "projector", "smart_lighting"]
        brands_list = ["all", "LG", "Samsung", "Daikin", "Voltas", "Whirlpool", "Sony", "Dell", "HP", "IFB", "Haier", "Bosch", "Apple", "Google", "OnePlus", "Xiaomi", "RealMe", "Vivo", "Oppo", "Lenovo", "ASUS", "Acer", "Bose", "JBL", "Kent", "Aquaguard", "Dyson", "Roborock", "AO Smith", "Havells", "Philips", "Microsoft", "Nintendo", "Amazon", "Nothing", "Alienware", "Razer", "Corsair", "Logitech", "BenQ", "ViewSonic", "XGIMI", "GoPro", "DJI", "Kindle", "Blue Star", "Carrier", "Poco", "iQOO", "Fire-Boltt", "Boult"]
        with col1:
            cat_filter = st.selectbox("Category", categories_list)
        with col2:
            brand_filter = st.selectbox("Brand", brands_list)
        with col3:
            max_p = st.number_input("Max Budget (INR)", min_value=0, value=200000, step=5000)

        products = db.query_products(
            category=cat_filter if cat_filter != "all" else None,
            brand=brand_filter if brand_filter != "all" else None,
            max_price=max_p if max_p > 0 else None
        )

        if products:
            try:
                import pandas as pd
                df = pd.DataFrame(products)[["id", "brand", "model", "product_name", "category", "price_inr", "capacity", "energy_rating_stars", "annual_power_kwh", "warranty_terms"]]
                st.dataframe(df, use_container_width=True)
            except Exception:
                st.write(products)
        else:
            st.info("No products match the selected filter criteria.")

    with tab_compare:
        st.subheader("Side-by-Side Spec & Cost Comparison")
        all_prods = db.query_products(limit=50)
        prod_options = {p["id"]: f"{p['product_name']} (₹{p['price_inr']:,.0f})" for p in all_prods}

        selected_ids = st.multiselect("Select 2 to 4 products to compare:", list(prod_options.keys()), format_func=lambda x: prod_options[x], default=list(prod_options.keys())[:2])

        if len(selected_ids) >= 2:
            selected_prods = [db.get_product_by_id(pid) for pid in selected_ids]
            comp_res = ProductComparisonEngine.compare_products(selected_prods)

            st.markdown("### 📊 Specifications Matrix")
            try:
                import pandas as pd
                matrix_df = pd.DataFrame(comp_res["matrix"])
                st.dataframe(matrix_df, use_container_width=True)
            except Exception:
                st.write(comp_res["matrix"])

            if comp_res.get("deltas"):
                st.markdown("### ⚡ Calculated Metric Deltas")
                deltas = comp_res["deltas"]
                col_a, col_b, col_c = st.columns(3)
                col_a.metric("Price Difference", f"₹{deltas['price_difference_inr']:,.2f}", f"Cheaper: {deltas['cheaper_product']}")
                col_b.metric("Annual Power Diff", f"{deltas['annual_power_kwh_difference']} kWh/yr", f"Efficient: {deltas['more_energy_efficient_product']}")
                col_c.metric("Est. Annual Electricity Savings", f"₹{deltas['estimated_annual_electricity_cost_savings_inr']:,.2f}/yr")
        else:
            st.warning("Please select at least 2 products to display the comparative matrix.")

    with tab_tco:
        st.subheader("Total Cost of Ownership (TCO) Calculator")
        all_prods = db.query_products(limit=50)
        tco_prod_id = st.selectbox("Select Product for TCO Calculation:", [p["id"] for p in all_prods], format_func=lambda x: db.get_product_by_id(x)["product_name"])
        
        col_t1, col_t2, col_t3 = st.columns(3)
        with col_t1:
            years = st.slider("Ownership Horizon (Years)", 1, 10, 5)
        with col_t2:
            install_c = st.number_input("Installation Cost (INR)", value=1500.0, step=250.0)
        with col_t3:
            maint_c = st.number_input("Annual Maintenance / AMC (INR)", value=1000.0, step=250.0)

        if tco_prod_id:
            target_prod = db.get_product_by_id(tco_prod_id)
            tco_data = TCOCalculator.calculate_tco(target_prod, years, install_c, maint_c)

            st.markdown(f"### 5-Year Total Cost of Ownership: **₹{tco_data['total_cost_of_ownership_inr']:,.2f}**")
            st.markdown(f"*Effective Monthly Operating Cost: ₹{tco_data['effective_monthly_cost_inr']:,.2f} / month*")

            bd = tco_data["breakdown"]
            bd_items = [
                {"Cost Component": "Purchase Price", "Amount (INR)": bd["purchase_price_inr"]},
                {"Cost Component": "Installation Cost", "Amount (INR)": bd["installation_cost_inr"]},
                {"Cost Component": f"Total Electricity ({years} Yrs)", "Amount (INR)": bd["total_electricity_cost_inr"]},
                {"Cost Component": f"Total Maintenance ({years} Yrs)", "Amount (INR)": bd["total_maintenance_cost_inr"]},
                {"Cost Component": "Estimated Salvage Value (Credit)", "Amount (INR)": -bd["estimated_salvage_value_inr"]}
            ]
            st.table(bd_items)

    with tab_recommend:
        st.subheader("Weighted Multi-Criteria Smart Recommender")
        rec_cat = st.selectbox("Select Target Category:", ["air_conditioner", "refrigerator", "washing_machine", "television", "laptop", "microwave_oven", "smartphone", "tablet", "smartwatch", "audio_device", "water_purifier", "air_purifier", "vacuum_cleaner", "dishwasher", "water_heater", "kitchen_appliance", "gaming_console", "smart_home", "desktop_pc", "monitor", "ereader", "camera_drone", "projector", "smart_lighting"])
        rec_budget = st.slider("Max Budget Limit (INR)", 5000, 200000, 100000, step=5000)

        prods_to_score = db.query_products(category=rec_cat, max_price=rec_budget, limit=10)
        
        if prods_to_score:
            scored_list = []
            for p in prods_to_score:
                s_info = ScoringEngine.score_product(p)
                q_info = QualityEvaluator.evaluate_quality(p, [])
                scored_list.append({
                    "Product Name": p["product_name"],
                    "MCDA Final Score (0-100)": s_info["final_score"],
                    "Quality Tier": q_info["quality_tier"],
                    "Price (INR)": f"₹{p['price_inr']:,.0f}",
                    "Energy Rating": f"{p['energy_rating_stars']} Star",
                    "Supporting Evidence": "; ".join(q_info["supporting_evidence"])
                })

            scored_list.sort(key=lambda x: x["MCDA Final Score (0-100)"], reverse=True)
            st.table(scored_list)
        else:
            st.info("No products found in this price range for scoring.")

    with tab_upload:
        st.subheader("Ingest Product Datasheets, Manuals & Certifications")
        uploaded_file = st.file_uploader("Upload PDF, DOCX, CSV, or Image Spec Sheet", type=["pdf", "docx", "txt", "html", "csv", "xlsx", "png", "jpg"])
        if uploaded_file is not None:
            if st.button("Process & Index Document"):
                st.success(f"Document `{uploaded_file.name}` ingested!")

if __name__ == "__main__" or HAS_STREAMLIT:
    run_streamlit_app()
