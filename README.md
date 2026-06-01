# 🕉️ Mahabharat AI — Divine Hybrid RAG Chatbot

Welcome to the **Mahabharat AI**, a state-of-the-art RAG (Retrieval-Augmented Generation) system designed to bring the eternal wisdom of the Mahabharata to life. This project combines high-performance retrieval techniques with a premium, divine-themed interface.

---

## 🚀 Key Features

- **Hybrid Retrieval (Top 1% RAG):** Combines **Dense Search** (FAISS) for semantic meaning and **Sparse Search** (BM25) for high-precision keyword matching.
- **Character Intelligence (Knowledge Graph):** An in-memory Knowledge Graph that injects structured data about characters (linage, skills, roles) into the AI's context.
- **Ultra-Fast Performance:** Achieves **sub-2s latency** using **Groq's Llama-3.3-70b** model and pre-loaded local indexes.
- **Divine UI/UX:** A premium, glassmorphism-based web interface with gold and navy aesthetics, custom avatars, and persona-based storytelling.
- **Persona Modes:** Switch between the wisdom of **Krishna**, the resilience of **Karna**, or the precision of a **Scholar**.

---

## 🛠️ Tools & Techniques

- **Backend:** FastAPI (Python) with lifespan preloading for 0ms model-loading latency.
- **Embeddings:** `all-MiniLM-L6-v2` via Sentence-Transformers.
- **Vector DB:** FAISS (IVF-Flat index) for lightning-fast semantic retrieval.
- **Keyword Search:** BM25 (Rank-BM25) for accurate character/entity retrieval.
- **Reranking:** Cross-Encoder (`ms-marco-MiniLM-L-6-v2`) for high-relevance filtering.
- **LLM:** Groq LPU™ Inference Engine for ultra-fast generation.
- **Frontend:** Vanilla HTML5, CSS3 (Glassmorphism), and JavaScript.

---

## 📂 Project Structure

```text
het-project/
├── data/                       # Dataset storage
│   ├── raw/                    # Original Mahabharat Parva texts
│   ├── cleaned/                # Preprocessed texts
│   └── index_ready/            # Final JSON for BM25 and metadata
├── embeddings/                 # FAISS vector database storage
├── src/                        # Core AI Pipeline
│   ├── api/                    # FastAPI (main.py, routes.py)
│   ├── embedding/              # Vector index builder
│   ├── ingestion/              # Data cleaning and chunking
│   ├── llm/                    # Groq & Prompt Engineering
│   ├── memory/                 # Conversation History
│   ├── retrieval/              # Hybrid Search & Knowledge Graph
│   │   ├── retriever.py        # FAISS logic
│   │   ├── bm25.py             # Sparse search
│   │   ├── knowledge_graph.py  # Character details
│   │   ├── reranker.py         # Semantic sorting
│   │   └── query_expansion.py  # Synonym handling
│   └── utils/                  # Logger and System Config
├── static/                     # Premium Web UI (HTML, CSS, JS)
├── .env                        # System Secrets & Keys
└── requirements.txt            # Python Dependencies
```

---

## ⚡ How to Run on a New Local System

Follow these simple steps to get the Mahabharat AI running on your machine:

### 1. Prerequisites

- Python 3.10 or higher.
- A **Groq API Key** (Get it at [groq.com](https://console.groq.com/keys)).

### 2. Setup Environment

```bash
# Clone the repository
git clone <your-repo-link>
cd het-project

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure API Keys

Create a `.env` file in the root directory:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
FAISS_INDEX_PATH=embeddings/mahabharat_index.faiss
FAISS_METADATA_PATH=data/index_ready/metadata.json
```

### 4. Prepare the Data (First Time Only)

```bash
# Clean and chunk the raw text
python3 src/ingestion/prepare_data.py

# Build the FAISS Vector Index
python3 src/embedding/build_index.py
```

### 5. Launch the Divine App

```bash
# Start the FastAPI server
uvicorn src.api.main:app --host 0.0.0.0 --port 8000
```

### 6. Start Chatting

Open your browser and navigate to:
👉 **`http://localhost:8000`**

---

## 🎭 Persona Descriptions

- **Krishna Mode:** Philosophical, calm, and wise. Ideal for deep life questions and dharma.
- **Karna Mode:** Noble and resilient. Ideal for questions about loyalty, bravery, and struggle.
- **Scholar Mode:** Factual and academic. Ideal for historical accuracy and direct references.

---

### 📜 Attribution

- Dataset: Full 18 Parvas of the Mahabharata.
- Built with ❤️ for Ancient Indian Wisdom.

** WAMAN VYAS **
