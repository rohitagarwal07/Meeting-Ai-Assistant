"""
Meet AI — Flask App with RAG + SLM + Machine Learning
======================================================
Routes:
  /                  → Home dashboard
  /analytics         → ML-powered analytics page
  /meetings          → Meetings with ML sentiment + clusters
  /ask               → RAG Q&A chatbot (SLM + FAISS + Claude)
  /api/sentiment     → ML sentiment prediction API
  /api/rag-search    → Semantic search API
  /api/clusters      → Meeting clustering API
  /api/anomalies     → Talk-pattern anomaly detection API
  /api/topics        → Topic extraction API
"""

from flask import Flask, render_template, request, jsonify
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from ml import (
    rag_search, build_rag_context, MEETING_CORPUS,
    get_sentiment_clf, get_clusterer,
    get_anomaly_detector, get_topic_extractor,
)

app = Flask(__name__)

# ── Participants data ──────────────────────────────────────────────────────────
PARTICIPANTS = [
    {"name": "Elina Lopez",  "role": "Web Designer",    "talk": 80, "listen": 26, "time": "40h 10m", "avatar": "EL"},
    {"name": "James Carter", "role": "Product Manager", "talk": 60, "listen": 20, "time": "38h 30m", "avatar": "JC"},
    {"name": "Priya Sharma", "role": "Engineer",        "talk": 50, "listen": 16, "time": "35h 00m", "avatar": "PS"},
    {"name": "Marcus Tan",   "role": "Data Analyst",    "talk": 45, "listen": 30, "time": "28h 45m", "avatar": "MT"},
    {"name": "Sofia Reyes",  "role": "UX Researcher",   "talk": 70, "listen": 22, "time": "42h 20m", "avatar": "SR"},
]

# ── Preload all ML models at startup ──────────────────────────────────────────
def preload_models():
    print("\n[App] Preloading ML models...")
    get_sentiment_clf()
    from ml.rag_engine import get_vector_store
    get_vector_store()
    get_clusterer()
    get_anomaly_detector()
    get_topic_extractor()
    print("[App] All models ready.\n")

# ── Helper: enrich meetings with ML ───────────────────────────────────────────
def get_enriched_meetings():
    clf = get_sentiment_clf()
    meetings = []
    for m in MEETING_CORPUS:
        sentiment_result = clf.predict(m["transcript"])
        meetings.append({
            **m,
            "ml_sentiment": sentiment_result["label"],
            "ml_confidence": sentiment_result["confidence"],
            "ml_scores": sentiment_result["scores"],
        })
    return meetings

# ── Routes ────────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/analytics")
def analytics():
    meetings = get_enriched_meetings()
    # ML clustering
    clustered = get_clusterer().fit_predict(meetings)
    cluster_summary = get_clusterer().get_cluster_summary(clustered)
    # ML anomaly detection
    participants_with_anomalies = get_anomaly_detector().detect(PARTICIPANTS)
    # ML topic extraction
    transcripts = [m["transcript"] for m in MEETING_CORPUS]
    topics = get_topic_extractor().extract(transcripts)
    for i, m in enumerate(meetings):
        m["ml_topics"] = topics[i] if i < len(topics) else []
    # Aggregate sentiment
    pos = sum(1 for m in meetings if m["ml_sentiment"] == "positive")
    neg = sum(1 for m in meetings if m["ml_sentiment"] == "negative")
    neu = sum(1 for m in meetings if m["ml_sentiment"] == "neutral")
    total = len(meetings)
    return render_template("analytics.html",
        meetings=meetings,
        participants=participants_with_anomalies,
        total_meetings=352,
        avg_per_member=352,
        positive=round(pos/total*100),
        negative=round(neg/total*100),
        neutral=round(neu/total*100),
        google_meet=80, zoom=60, ms_teams=50,
        cluster_summary=cluster_summary,
    )

@app.route("/meetings")
def meetings():
    enriched = get_enriched_meetings()
    return render_template("meetings.html", meetings=enriched)

@app.route("/ask")
def ask_page():
    return render_template("ask.html")

# ── API: ML Sentiment ─────────────────────────────────────────────────────────
@app.route("/api/sentiment", methods=["POST"])
def api_sentiment():
    """
    ML ENDPOINT — Sentiment Classification
    POST {"text": "meeting notes here"}
    Returns predicted sentiment + confidence scores
    """
    data = request.get_json()
    text = data.get("text", "")
    if not text:
        return jsonify({"error": "text is required"}), 400
    clf = get_sentiment_clf()
    result = clf.predict(text)
    return jsonify({
        "input": text[:100],
        "ml_model": "TF-IDF + Logistic Regression",
        "prediction": result,
    })

# ── API: RAG Semantic Search ───────────────────────────────────────────────────
@app.route("/api/rag-search", methods=["POST"])
def api_rag_search():
    """
    RAG ENDPOINT — Semantic Search via FAISS + SLM
    POST {"query": "who discussed the budget?", "top_k": 3}
    Returns top-K most semantically similar meeting chunks
    """
    data = request.get_json()
    query = data.get("query", "")
    top_k = data.get("top_k", 3)
    if not query:
        return jsonify({"error": "query is required"}), 400
    results = rag_search(query, top_k=top_k)
    return jsonify({
        "query": query,
        "slm_model": "all-MiniLM-L6-v2 (SentenceTransformer)",
        "vector_store": "FAISS IndexFlatIP",
        "results": [
            {
                "rank": i + 1,
                "title": r["title"],
                "date": r["date"],
                "similarity_score": r["similarity_score"],
                "participants": r["participants"],
                "sentiment": r["sentiment"],
                "excerpt": r["text"][:200] + "...",
            }
            for i, r in enumerate(results)
        ],
    })

# ── API: RAG Q&A via Claude ────────────────────────────────────────────────────
@app.route("/api/ask", methods=["POST"])
def api_ask():
    """
    RAG + LLM ENDPOINT — Full RAG pipeline
    1. Embed query via SLM (all-MiniLM-L6-v2)
    2. Search FAISS vector store
    3. Build context from retrieved chunks
    4. Send context + question to Claude API
    5. Return grounded answer
    """
    import requests as req
    data = request.get_json()
    question = data.get("question", "")
    if not question:
        return jsonify({"error": "question is required"}), 400

    # Step 1 & 2: RAG retrieval
    context, retrieved = build_rag_context(question, top_k=3)

    # Step 3: Build prompt
    system_prompt = """You are an AI meeting assistant for Meet AI.
You answer questions about meetings using ONLY the provided context from meeting transcripts.
Be concise, factual, and cite which meeting your answer comes from.
If the answer is not in the context, say so clearly."""

    user_prompt = f"""Context from meeting transcripts:
{context}

Question: {question}

Answer based only on the context above:"""

    # Step 4: Call Claude API
    response = req.post(
        "https://api.anthropic.com/v1/messages",
        headers={"Content-Type": "application/json"},
        json={
            "model": "claude-sonnet-4-20250514",
            "max_tokens": 500,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_prompt}],
        },
        timeout=30,
    )

    if response.status_code != 200:
        return jsonify({"error": "Claude API error", "detail": response.text}), 500

    answer = response.json()["content"][0]["text"]

    return jsonify({
        "question": question,
        "answer": answer,
        "rag_pipeline": {
            "step1_embed": "SLM: all-MiniLM-L6-v2",
            "step2_search": "FAISS vector similarity search",
            "step3_context": f"{len(retrieved)} meetings retrieved",
            "step4_generate": "Claude claude-sonnet-4-20250514",
        },
        "retrieved_meetings": [r["title"] for r in retrieved],
        "similarity_scores": [round(r["similarity_score"], 3) for r in retrieved],
    })

# ── API: Meeting Clusters ──────────────────────────────────────────────────────
@app.route("/api/clusters")
def api_clusters():
    """ML ENDPOINT — KMeans clustering of meetings by duration + participants."""
    clustered = get_clusterer().fit_predict(MEETING_CORPUS)
    summary = get_clusterer().get_cluster_summary(clustered)
    return jsonify({
        "ml_model": "KMeans (scikit-learn) + StandardScaler",
        "n_clusters": 3,
        "cluster_summary": summary,
        "meetings": [
            {
                "title": m["title"],
                "cluster": m["cluster"],
                "cluster_name": m["cluster_name"],
                "duration_mins": m["duration_mins"],
            }
            for m in clustered
        ],
    })

# ── API: Anomaly Detection ─────────────────────────────────────────────────────
@app.route("/api/anomalies")
def api_anomalies():
    """ML ENDPOINT — IsolationForest anomaly detection on talk/listen ratios."""
    result = get_anomaly_detector().detect(PARTICIPANTS)
    serializable = []
    for p in result:
        serializable.append({k: (bool(v) if hasattr(v, 'item') else v) for k, v in p.items()})
    return jsonify({
        "ml_model": "IsolationForest (scikit-learn)",
        "contamination": 0.2,
        "participants": serializable,
    })

# ── API: Topic Extraction ──────────────────────────────────────────────────────
@app.route("/api/topics")
def api_topics():
    """ML ENDPOINT — TF-IDF topic extraction from meeting transcripts."""
    transcripts = [m["transcript"] for m in MEETING_CORPUS]
    topics = get_topic_extractor().extract(transcripts)
    return jsonify({
        "ml_model": "TF-IDF (scikit-learn)",
        "meetings": [
            {"title": m["title"], "top_topics": t}
            for m, t in zip(MEETING_CORPUS, topics)
        ],
    })

# ── API: Stats ────────────────────────────────────────────────────────────────
@app.route("/api/stats")
def api_stats():
    meetings = get_enriched_meetings()
    pos = sum(1 for m in meetings if m["ml_sentiment"] == "positive")
    neg = sum(1 for m in meetings if m["ml_sentiment"] == "negative")
    neu = sum(1 for m in meetings if m["ml_sentiment"] == "neutral")
    return jsonify({
        "total_meetings": 352,
        "avg_per_member": 14,
        "ml_sentiment": {"positive": pos, "negative": neg, "neutral": neu},
        "chart_data": [20, 28, 35, 30, 50, 38, 44],
        "ml_models_active": [
            "TF-IDF + Logistic Regression (Sentiment)",
            "all-MiniLM-L6-v2 SLM (Embeddings)",
            "FAISS IndexFlatIP (Vector Search)",
            "KMeans (Meeting Clustering)",
            "IsolationForest (Anomaly Detection)",
            "TF-IDF (Topic Extraction)",
        ],
    })

if __name__ == "__main__":
    preload_models()
    app.run(debug=True, port=5001)
