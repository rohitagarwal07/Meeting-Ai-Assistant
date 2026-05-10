# Meet AI — ML-Powered Meeting Analytics Dashboard

A full-stack Flask dashboard with **RAG**, **SLM**, and **Machine Learning** built in.

---

## 🤖 Where RAG, SLM & ML Are Used

### 1. SLM — Small Language Model (Embeddings)
- **Model**: `all-MiniLM-L6-v2` via `sentence-transformers`
- **Purpose**: Converts meeting transcripts and user queries into 384-dim vectors
- **File**: `ml/rag_engine.py` → `get_embedder()`
- **Used in**: Semantic search, RAG pipeline

### 2. RAG — Retrieval-Augmented Generation
- **Vector Store**: FAISS `IndexFlatIP` (cosine similarity via normalized L2)
- **Flow**: Question → SLM embed → FAISS search → Top-K chunks → Claude API → Grounded answer
- **File**: `ml/rag_engine.py` → `RAGVectorStore`, `build_rag_context()`
- **Endpoint**: `POST /api/ask` and `/api/rag-search`
- **UI**: `/ask` page — fully interactive RAG chatbot

### 3. ML — Machine Learning (scikit-learn)

| Model | Task | File |
|-------|------|------|
| TF-IDF + Logistic Regression | Sentiment Classification (positive/negative/neutral) | `ml/analytics_ml.py` |
| KMeans + StandardScaler | Meeting Clustering (Quick Sync / Standard / Deep Dive) | `ml/analytics_ml.py` |
| IsolationForest | Anomaly Detection on talk/listen ratios | `ml/analytics_ml.py` |
| TF-IDF Vectorizer | Topic Extraction from transcripts | `ml/analytics_ml.py` |

---

## 📁 Project Structure

```
meetai_ml/
├── app.py                    # Flask app + all routes
├── requirements.txt
├── README.md
├── ml/
│   ├── __init__.py
│   ├── rag_engine.py         # SLM + FAISS + RAG pipeline
│   └── analytics_ml.py       # Sentiment, Clustering, Anomaly, Topics
├── templates/
│   ├── base.html             # Sidebar + topbar layout
│   ├── index.html            # Home page + ML pipeline overview
│   ├── analytics.html        # ML-powered analytics dashboard
│   ├── meetings.html         # Meetings with ML sentiment scores
│   └── ask.html              # RAG chatbot UI
└── static/
    ├── css/main.css           # Full dark theme
    └── js/
        ├── main.js            # Animations
        └── charts.js          # Canvas bar + donut charts
```

---

## 🚀 Setup & Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the app
python app.py

# 3. Open browser
http://127.0.0.1:5001/
```

---

## 🔌 API Endpoints

| Method | Endpoint | ML Used | Description |
|--------|----------|---------|-------------|
| GET | `/` | — | Home dashboard |
| GET | `/analytics` | Sentiment + Cluster + Anomaly + Topics | Full ML analytics |
| GET | `/meetings` | Sentiment ML | Meetings with ML labels |
| GET | `/ask` | RAG + SLM + LLM | Chatbot UI |
| POST | `/api/ask` | RAG + SLM + Claude | Full RAG Q&A |
| POST | `/api/sentiment` | Logistic Regression | Predict sentiment |
| POST | `/api/rag-search` | SLM + FAISS | Semantic search |
| GET | `/api/clusters` | KMeans | Meeting clusters |
| GET | `/api/anomalies` | IsolationForest | Anomaly detection |
| GET | `/api/topics` | TF-IDF | Topic extraction |
| GET | `/api/stats` | All models | Aggregate stats |

---

## 💡 Example API Calls

```bash
# Sentiment prediction
curl -X POST http://localhost:5001/api/sentiment \
  -H "Content-Type: application/json" \
  -d '{"text": "great progress, client approved the budget"}'

# RAG semantic search
curl -X POST http://localhost:5001/api/rag-search \
  -H "Content-Type: application/json" \
  -d '{"query": "who discussed OAuth issues?", "top_k": 2}'

# RAG Q&A (needs ANTHROPIC_API_KEY in environment or Claude.ai context)
curl -X POST http://localhost:5001/api/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the contract value with TechCorp?"}'

# Meeting clusters
curl http://localhost:5001/api/clusters

# Anomaly detection
curl http://localhost:5001/api/anomalies
```
