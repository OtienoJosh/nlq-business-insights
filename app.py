# nlq_optimized.py - Fast NLQ Tool with Performance Optimizations
# Optimized for CPU with phi3:mini model

import os
import re
import json
import io
import time
import hashlib
import requests
import pandas as pd
import streamlit as st
import plotly.express as px
from datetime import datetime
from langchain_community.utilities import SQLDatabase
from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from sqlalchemy import create_engine, text

# Constants
CSV_URL = "https://raw.githubusercontent.com/leonism/sample-superstore/master/data/superstore.csv"
CSV_FILE = "Sample_Superstore.csv"
DB_FILE = "superstore.db"
DB_URI = f"sqlite:///{DB_FILE}"
HISTORY_FILE = "query_history.json"
MODEL = "phi3:mini"  # ⚡ Fastest model for CPU
MAX_RESULT_ROWS = 1000  # Limit results for speed

# Page config
st.set_page_config(
    page_title="NLQ Business Insights",
    page_icon="⚡",
    layout="wide"
)

# Initialize database with indexes
@st.cache_resource
def init_database():
    engine = create_engine(DB_URI)
    
    if not os.path.exists(CSV_FILE):
        st.info("Downloading dataset...")
        response = requests.get(CSV_URL)
        if response.status_code == 200:
            with open(CSV_FILE, "wb") as f:
                f.write(response.content)
    
    if not os.path.exists(DB_FILE):
        st.info("Creating database with indexes...")
        df = pd.read_csv(CSV_FILE, encoding="latin1")
        df.to_sql("sales", engine, if_exists="replace", index=False)
        
        # Create indexes for performance
        with engine.connect() as conn:
            indexes = [
                'CREATE INDEX IF NOT EXISTS idx_category ON sales(Category)',
                'CREATE INDEX IF NOT EXISTS idx_region ON sales(Region)',
                'CREATE INDEX IF NOT EXISTS idx_customer ON sales("Customer Name")',
                'CREATE INDEX IF NOT EXISTS idx_product ON sales("Product Name")',
                'CREATE INDEX IF NOT EXISTS idx_subcategory ON sales("Sub-Category")',
            ]
            for idx_sql in indexes:
                try:
                    conn.execute(text(idx_sql))
                    conn.commit()
                except:
                    pass
        
        st.success("Database optimized with indexes!")
    
    return SQLDatabase.from_uri(DB_URI), engine

db, engine = init_database()
llm = OllamaLLM(model=MODEL, temperature=0)

# Query history
def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, 'r') as f:
            return json.load(f)
    return []

def save_to_history(question, sql, result_summary, timings):
    history = load_history()
    history.insert(0, {
        "timestamp": datetime.now().isoformat(),
        "question": question,
        "sql": sql,
        "summary": result_summary,
        "timings": timings
    })
    history = history[:50]
    with open(HISTORY_FILE, 'w') as f:
        json.dump(history, f, indent=2)

# SQL extraction and validation
def extract_sql(text):
    text = re.sub(r'```sql\s*', '', text)
    text = re.sub(r'```\s*', '', text)
    match = re.search(r'(SELECT[\s\S]*?;)', text, re.IGNORECASE)
    if match:
        return match.group(1).strip()
    match = re.search(r'(SELECT[\s\S]*)', text, re.IGNORECASE)
    if match:
        sql = match.group(1).strip()
        sql = re.split(r'\n\n', sql)[0]
        return sql
    return text.strip()

def fix_sql_column_names(sql):
    """Auto-fix column names with spaces by adding double quotes."""
    common_columns = [
        'Customer Name', 'Product Name', 'Order Date', 'Ship Date',
        'Ship Mode', 'Customer ID', 'Product ID', 'Order ID',
        'Postal Code', 'Sub-Category', 'Total Revenue', 'Total Sales',
        'Total Profit', 'Average Sales', 'Average Profit', 'Row ID'
    ]
    
    for col in common_columns:
        # Only add quotes if not already quoted
        # Replace unquoted column names
        sql = re.sub(
            r'(?<!")' + r'\b' + re.escape(col) + r'\b' + r'(?!")',
            f'"{col}"',
            sql,
            flags=re.IGNORECASE
        )
    
    # Fix any double-quoted columns that got quoted twice
    sql = re.sub(r'""([^"]+)""', r'"\1"', sql)
    
    return sql

def add_limit_to_query(sql, max_rows=MAX_RESULT_ROWS):
    """Add LIMIT clause if missing for performance"""
    if 'LIMIT' not in sql.upper():
        sql = sql.rstrip(';') + f' LIMIT {max_rows};'
    return sql

def validate_sql(sql):
    dangerous_keywords = ['DROP', 'DELETE', 'TRUNCATE', 'ALTER', 'CREATE', 'INSERT', 'UPDATE']
    sql_upper = sql.upper()
    for keyword in dangerous_keywords:
        if keyword in sql_upper:
            return False, f"Dangerous SQL keyword detected: {keyword}"
    return True, "OK"

# Chart generation
def should_visualize(question, df):
    if df is None or df.empty or len(df) > 100:
        return False
    viz_keywords = ['top', 'bottom', 'compare', 'trend', 'by', 'distribution']
    return any(keyword in question.lower() for keyword in viz_keywords)

def auto_chart(df, question):
    if df is None or df.empty:
        return None
    
    question_lower = question.lower()
    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
    
    if not numeric_cols:
        return None
    
    if ('top' in question_lower or 'bottom' in question_lower) and len(df) <= 20:
        if len(df.columns) >= 2:
            fig = px.bar(df, x=df.columns[0], y=df.columns[1], title=question)
            fig.update_layout(xaxis_tickangle=-45)
            return fig
    
    if len(categorical_cols) > 0 and len(numeric_cols) > 0:
        fig = px.bar(df, x=categorical_cols[0], y=numeric_cols[0], title=question)
        fig.update_layout(xaxis_tickangle=-45)
        return fig
    
    return None

# LLM Chains with caching
def get_schema(_):
    return db.get_table_info()

sql_prompt = ChatPromptTemplate.from_template(
    """You are a SQLite expert. Based on the table schema below, write a SQL query that answers the user's question.

{schema}

Question: {question}

CRITICAL RULES FOR SQLITE:
1. Column names with spaces MUST be wrapped in double quotes: "Customer Name", "Product Name", "Row ID"
2. Column names already wrapped in quotes in the schema do NOT need additional quotes
3. Use single quotes for string values: WHERE Region = 'East'
4. Return ONLY the SQL query without any explanation or markdown
5. Do NOT include ```sql or ``` markers

Examples:
✓ Correct: SELECT "Customer Name", SUM(Sales) FROM sales WHERE Region = 'East'
✓ Correct: SELECT "Product Name", "Row ID" FROM sales
✗ Wrong: SELECT ""Customer Name"" (double quoting)
✗ Wrong: SELECT Customer Name (no quotes for column with space)

SQL Query:"""
)

# Cached SQL generation
@st.cache_data(ttl=3600, show_spinner=False)
def generate_sql_cached(question, schema):
    """Cache SQL generation for identical questions"""
    chain = (
        RunnablePassthrough.assign(schema=lambda _: schema)
        | sql_prompt
        | llm
        | StrOutputParser()
    )
    return chain.invoke({"question": question})

# Cached query execution
@st.cache_data(ttl=300, show_spinner=False)
def execute_query_cached(sql):
    """Cache query results for 5 minutes"""
    return pd.read_sql(sql, engine)

insights_prompt = ChatPromptTemplate.from_template(
    """Based on the question and results, provide 2-3 key insights in bullet points.

Question: {question}
Results: {result}

Insights:"""
)

@st.cache_data(ttl=3600, show_spinner=False)
def generate_insights_cached(question, result_summary):
    """Cache insights generation"""
    chain = insights_prompt | llm | StrOutputParser()
    return chain.invoke({"question": question, "result": result_summary})

# Streamlit UI
st.title("⚡ Fast NLQ Tool")
st.markdown("*Optimized for speed - Ask questions and get instant insights*")

# Sidebar with performance metrics
with st.sidebar:
    st.header("⚙️ Settings")
    show_sql = st.checkbox("Show Generated SQL", value=True)
    auto_viz = st.checkbox("Auto-generate Charts", value=True)
    
    st.divider()
    st.header("🚀 Performance")
    
    # Model info
    st.info(f"**Model:** {MODEL}\n**Max Results:** {MAX_RESULT_ROWS}")
    
    # Performance metrics placeholder
    perf_placeholder = st.empty()
    
    st.divider()
    st.header("📜 Recent Queries")
    history = load_history()
    if history:
        for i, item in enumerate(history[:5]):
            timing = item.get('timings', {})
            total_time = timing.get('total', 0)
            if st.button(f"🔄 {item['question'][:25]}... ({total_time:.1f}s)", key=f"hist_{i}"):
                st.session_state['reload_question'] = item['question']
                st.rerun()
    else:
        st.write("No history yet")

# Main area
col1, col2 = st.columns([3, 1])

with col1:
    default_question = st.session_state.get('reload_question', '')
    if default_question:
        st.session_state.pop('reload_question')
    
    question = st.text_input(
        "Ask a question:",
        value=default_question,
        placeholder="e.g., What are the top 5 products by sales?"
    )

with col2:
    examples = st.selectbox(
        "💡 Quick examples:",
        [
            "",
            "Top 5 products by sales",
            "Total sales by category",
            "Which region has highest profit?",
            "Average discount given",
            "Top 10 customers by revenue"
        ]
    )
    if examples and st.button("Use example"):
        st.session_state['reload_question'] = examples
        st.rerun()

if question:
    # Track overall timing
    start_total = time.time()
    timings = {}
    
    with st.spinner("🤔 Processing..."):
        try:
            # Generate SQL (cached)
            start = time.time()
            schema = db.get_table_info()
            raw_sql = generate_sql_cached(question, schema)
            sql_query = extract_sql(raw_sql)
            sql_query = fix_sql_column_names(sql_query)
            sql_query = add_limit_to_query(sql_query)
            timings['sql_generation'] = time.time() - start
            
            # Validate
            is_valid, msg = validate_sql(sql_query)
            if not is_valid:
                st.error(f"⚠️ Security Alert: {msg}")
                st.stop()
            
            if show_sql:
                with st.expander("🔍 Generated SQL Query"):
                    st.code(sql_query, language="sql")
            
            # Execute query (cached)
            start = time.time()
            df_result = execute_query_cached(sql_query)
            timings['query_execution'] = time.time() - start
            
            if df_result.empty:
                st.warning("No results found.")
            else:
                st.markdown("### 📊 Results")
                
                tab1, tab2, tab3 = st.tabs(["📈 Visualization", "📋 Data", "💡 Insights"])
                
                with tab1:
                    if auto_viz and should_visualize(question, df_result):
                        chart = auto_chart(df_result, question)
                        if chart:
                            st.plotly_chart(chart, use_container_width=True)
                        else:
                            st.dataframe(df_result, use_container_width=True)
                    else:
                        st.dataframe(df_result, use_container_width=True)
                
                with tab2:
                    st.dataframe(df_result, use_container_width=True)
                    
                    # Download options
                    col1, col2 = st.columns(2)
                    with col1:
                        csv = df_result.to_csv(index=False).encode('utf-8')
                        st.download_button("📥 Download CSV", csv, "results.csv", "text/csv")
                    with col2:
                        try:
                            excel_buffer = io.BytesIO()
                            with pd.ExcelWriter(excel_buffer, engine='xlsxwriter') as writer:
                                df_result.to_excel(writer, index=False, sheet_name='Results')
                            excel_data = excel_buffer.getvalue()
                            st.download_button(
                                "📥 Download Excel",
                                excel_data,
                                "results.xlsx",
                                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                            )
                        except Exception as e:
                            st.error(f"Excel export error: {e}")
                
                with tab3:
                    start = time.time()
                    result_summary = df_result.head(10).to_string()
                    insights = generate_insights_cached(question, result_summary)
                    timings['insights'] = time.time() - start
                    st.markdown(insights)
                
                # Calculate total time
                timings['total'] = time.time() - start_total
                
                # Display performance metrics
                with perf_placeholder.container():
                    st.metric("⚡ Total Time", f"{timings['total']:.2f}s")
                    col1, col2, col3 = st.columns(3)
                    col1.metric("SQL Gen", f"{timings['sql_generation']:.2f}s")
                    col2.metric("Query", f"{timings['query_execution']:.2f}s")
                    col3.metric("Insights", f"{timings.get('insights', 0):.2f}s")
                
                # Save to history
                save_to_history(question, sql_query, df_result.head(3).to_string(), timings)
        
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
            st.info("💡 **Tips:**\n- Rephrase your question\n- Check Ollama is running: `ollama list`")
            
            with st.expander("🔍 Debug"):
                st.code(f"Raw: {raw_sql if 'raw_sql' in locals() else 'N/A'}")
                st.code(f"SQL: {sql_query if 'sql_query' in locals() else 'N/A'}")

# Footer
st.divider()
st.markdown(f"**⚡ Optimized with:** Caching • Indexing • {MODEL} • LIMIT {MAX_RESULT_ROWS}")