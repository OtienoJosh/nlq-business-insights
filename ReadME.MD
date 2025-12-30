# 🧠 Natural Language Query (NLQ) Tool for Business Insights

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/streamlit-1.28+-FF4B4B.svg)](https://streamlit.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A production-ready AI chatbot that democratizes data access - ask questions in plain English and get instant business insights. Built with LangChain, Ollama, and Streamlit.

## 📸 Demo

<div align="center">

![Main Demo](images/demo-query.png)

**Ask questions like:** *"What are the top 5 products by sales?"* → Get instant charts + insights

</div>

## ✨ Features in Action

<table>
  <tr>
    <td width="50%">
      <img src="images/results-chart.png" alt="Query Results"/>
      <p align="center"><strong>📊 Instant Results & Charts</strong></p>
      <p align="center"><em>Auto-generated visualizations</em></p>
    </td>
    <td width="50%">
      <img src="images/insights-tab.png" alt="AI Insights"/>
      <p align="center"><strong>💡 AI-Generated Insights</strong></p>
      <p align="center"><em>Natural language summaries</em></p>
    </td>
  </tr>
  <tr>
    <td colspan="2">
      <img src="images/performance-metrics.png" alt="Performance"/>
      <p align="center"><strong>⚡ Real-Time Performance Metrics</strong></p>
      <p align="center"><em>Track query speed and caching</em></p>
    </td>
  </tr>
</table>

## 🎯 Key Features

### Core Capabilities
- 🗣️ **Natural Language Interface** - Ask questions in plain English, no SQL knowledge required
- 📊 **Auto Chart Generation** - Automatically creates bar charts, line graphs, and visualizations
- ⚡ **High Performance** - Optimized for CPU with intelligent caching (1-2s response time)
- 🔒 **Enterprise Security** - SQL injection prevention and read-only query enforcement
- 💾 **Export Ready** - Download results as CSV or Excel with one click
- 📜 **Query History** - Save and revisit past queries instantly
- 🎨 **AI Insights** - Natural language summaries of query results

### Technical Highlights
- **Smart Caching**: 5-10x speedup on repeated queries
- **Database Indexing**: Automatic index creation for optimal performance
- **Column Name Handling**: Auto-fixes SQL for columns with spaces
- **Performance Metrics**: Real-time timing display for transparency
- **Result Limiting**: Auto-LIMIT to prevent slow large queries

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- [Ollama](https://ollama.com/download) installed locally

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/nlq-business-insights.git
cd nlq-business-insights

# 2. Create virtual environment
python -m venv nlq-env
source nlq-env/bin/activate  # On Windows: nlq-env\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Install LLM model (fastest for CPU)
ollama pull phi3:mini

# 5. Run the application
streamlit run app.py
```

The app will automatically:
- Download the sample dataset
- Create the SQLite database
- Set up performance indexes
- Launch in your browser at `http://localhost:8501`

## 📊 Usage Examples

### Simple Questions
```
What are the top 5 products by sales?
Total sales by category
Which region has the highest profit?
```

### Complex Analysis
```
Show me the top 10 customers by revenue
Compare Technology vs Furniture sales performance
Products with sales above $1000
Average profit by customer segment
```

### Business Intelligence
```
Who are our most valuable customers?
Which product categories are most profitable?
What is our average order value by region?
Show me products with negative profit
```

## 🏗️ Architecture

```
User Question (Plain English)
    ↓
LLM (phi3:mini) - Text-to-SQL
    ↓
SQL Auto-Fix & Validation
    ↓
Database Execution (SQLite)
    ↓
Results Processing & Caching
    ↓
Auto Chart Generation (Plotly)
    ↓
Natural Language Summary (LLM)
    ↓
Interactive Display + Export
```

## 🔧 Configuration

### Change LLM Model

Edit `app.py` line 26:
```python
MODEL = "phi3:mini"  # Current: Fastest for CPU
# Other options:
# MODEL = "llama3.2:3b"  # Balanced speed/quality
# MODEL = "sqlcoder:7b"  # Best SQL accuracy
# MODEL = "tinyllama"    # Ultra-fast, basic quality
```

### Adjust Performance Settings

```python
MAX_RESULT_ROWS = 1000    # Max results per query
CACHE_TTL_SQL = 3600      # SQL generation cache (1 hour)
CACHE_TTL_QUERY = 300     # Query result cache (5 minutes)
CACHE_TTL_INSIGHTS = 3600 # Insights cache (1 hour)
```

### Connect Your Own Database

Replace SQLite with PostgreSQL/MySQL:
```python
DB_URI = "postgresql://user:pass@localhost/dbname"
# or
DB_URI = "mysql://user:pass@localhost/dbname"
```

## 📁 Project Structure

```
nlq-business-insights/
├── app.py                    # Main application
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── LICENSE                   # MIT License
├── .gitignore               # Git ignore rules
├── images/                   # Demo screenshots
│   ├── demo-query.png
│   ├── results-chart.png
│   ├── insights-tab.png
│   └── performance-metrics.png
├── Sample_Superstore.csv    # Auto-downloaded dataset
├── superstore.db            # Auto-generated database
└── query_history.json       # Saved query history
```

## 🧪 Testing

### Try These Questions

Copy and paste these into the app:

**Basic Queries:**
```
Top 5 products by sales
Total sales by category
What are the total sales?
Which region has highest profit?
```

**Advanced Queries:**
```
Top 10 customers by revenue
Compare Technology vs Furniture sales
Products with sales above $1000
Show me products with negative profit
```

**Performance Test:**
Ask the same question twice - second time should be instant (cached)!

## 📈 Performance

### Benchmarks (CPU-only with phi3:mini)

| Query Type | Response Time | After Cache |
|-----------|--------------|-------------|
| Simple query | 1-2 seconds | <0.5 seconds |
| Complex query | 2-3 seconds | <0.5 seconds |
| First query (cold start) | 2-4 seconds | N/A |

### Optimizations Included
- ✅ Fast LLM model (phi3:mini - 3.8B params)
- ✅ Database indexes on frequently queried columns
- ✅ Multi-level caching (SQL, queries, insights)
- ✅ Auto-LIMIT to prevent large result sets
- ✅ Connection pooling ready

## 🔒 Security Features

1. **SQL Injection Prevention** - Blocks dangerous keywords (DROP, DELETE, etc.)
2. **Read-Only Queries** - Only SELECT statements allowed
3. **Query Validation** - Pre-execution validation
4. **Audit Trail** - All queries logged with timestamps
5. **Result Limiting** - Prevents resource exhaustion

## 🛠️ Tech Stack

- **Frontend**: [Streamlit](https://streamlit.io) - Interactive web UI
- **LLM**: [Ollama](https://ollama.com) with phi3:mini - Local inference
- **Text-to-SQL**: [LangChain](https://python.langchain.com) - LLM orchestration
- **Database**: SQLite (dev) / PostgreSQL (production)
- **Visualization**: [Plotly](https://plotly.com) - Interactive charts
- **Data Processing**: [Pandas](https://pandas.pydata.org) - Data manipulation

## 📊 Use Cases

### Business Intelligence
- Sales performance analysis
- Customer behavior insights
- Product profitability tracking
- Regional performance comparison

### Data Democratization
- Enable non-technical stakeholders to query data
- Reduce dependency on data analysts
- Self-service analytics for business users

### Operations
- Quick ad-hoc queries
- Real-time business metrics
- Automated reporting workflows

## 🚀 Deployment

### Docker Deployment
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .
RUN pip install -r requirements.txt

EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501"]
```

### Cloud Deployment Options
- **Streamlit Cloud**: One-click deployment from GitHub
- **Railway**: `railway up` from project directory
- **Heroku**: Use provided Procfile
- **AWS/GCP/Azure**: Deploy as containerized application

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 Roadmap

### Phase 2 (Planned)
- [ ] Multi-database support (PostgreSQL, MySQL, MongoDB)
- [ ] User authentication & role-based access control
- [ ] Scheduled reports with email delivery
- [ ] Query templates library
- [ ] Advanced analytics (forecasting, anomaly detection)
- [ ] Real-time data streaming
- [ ] API endpoints for external access
- [ ] Mobile app

## 🐛 Troubleshooting

### Ollama Not Responding
```bash
# Check if Ollama is running
ollama list

# Restart Ollama
ollama serve
```

### Query Fails
- Enable "Show Generated SQL" in settings
- Check column names in database schema
- Try rephrasing the question

### Slow Performance
- Verify you're using `phi3:mini` model
- Check performance metrics in sidebar
- Ensure Ollama is running: `ollama list`

### Common Errors

**"Column not found"**
- The app auto-fixes column names with spaces
- If issue persists, check the generated SQL

**"Model not found"**
```bash
# Install the model
ollama pull phi3:mini
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Sample dataset from [Tableau Superstore](https://community.tableau.com/s/question/0D54T00000CWeX8SAL/sample-superstore-sales-excelxls)
- Built with [LangChain](https://python.langchain.com)
- Powered by [Ollama](https://ollama.com)
- UI framework by [Streamlit](https://streamlit.io)

## 📧 Contact

**Joash Omondi** - [LinkedIn](linkedin.com/in/joash-omondi-92919225b) - omondijosh49@gmail.com

ML Lead Engineer & Consultant | Building AI solutions for B2B marketplaces

---

<div align="center">

⭐ **Star this repo** if you find it useful!

🔗 **Share on LinkedIn** to help others discover it!

💬 **Questions?** Open an issue or reach out!

[🌟 Star](https://github.com/OtienoJosh/nlq-business-insights.git/stargazers) · [🐛 Report Bug]https://github.com/OtienoJosh/nlq-business-insights.git/issues) · [💡 Request Feature](https://github.com/OtienoJosh/nlq-business-insights.git/issues)

</div>