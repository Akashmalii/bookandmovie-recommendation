# 📚🎬 Book & Movie Recommender Chatbot

> A RAG-powered conversational AI that recommends Books & Movies based on your mood, preferences, and past favorites — built with LangGraph, Gemini AI, FAISS, and Streamlit.

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.x-red?style=flat-square&logo=streamlit)
![LangChain](https://img.shields.io/badge/LangChain-latest-green?style=flat-square)
![Gemini](https://img.shields.io/badge/Gemini-2.0_Flash-orange?style=flat-square&logo=google)

---

## ✨ Features

- 🤖 **Conversational AI** — Chat naturally to get personalized recommendations
- 🔍 **RAG Pipeline** — Retrieval-Augmented Generation using FAISS vector search
- 🧠 **Intent Routing** — LangGraph agent detects whether you want books, movies, or both
- 🎨 **Modern UI** — Glassmorphism dark theme built with Streamlit
- ⚡ **Fast Embeddings** — HuggingFace `all-MiniLM-L6-v2` for semantic search
- 🔀 **Cross-domain Mapping** — Ask for "books that feel like Interstellar" and it understands

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| LLM | Google Gemini 2.0 Flash |
| Agent Framework | LangGraph |
| RAG / Embeddings | LangChain + HuggingFace Sentence Transformers |
| Vector Store | FAISS |
| Frontend | Streamlit |
| Environment | python-dotenv |

---

## 📁 Project Structure

```
Chatbot Project/
│
├── app.py                  # Streamlit frontend
├── embeddings.py           # FAISS index builder & loader
├── requirements.txt        # Project dependencies
├── .env                    # API keys (not pushed to GitHub)
├── .gitignore
│
├── agent/
│   ├── graph.py            # LangGraph chatbot graph
│   └── nodes.py            # Intent router, retriever, LLM generator
│
└── rag/
    └── data_loader.py      # Book & movie data loading
```

---

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/Akashmalii/bookandmovie-recommendation.git
cd bookandmovie-recommendation
```

### 2. Create a virtual environment
```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up your API key

Create a `.env` file in the root folder:
```
GENAI_API_KEY=your_google_gemini_api_key_here
```
Get your free API key at: https://aistudio.google.com

### 5. Build the FAISS indexes
```bash
python embeddings.py
```

### 6. Run the app
```bash
streamlit run app.py
```

Open your browser at **http://localhost:8501** 🎉

---

## 💬 Example Queries

- *"Recommend me a sci-fi movie like Inception"*
- *"What are some books similar to The Alchemist?"*
- *"I want something dark and psychological to watch"*
- *"Books that feel like the movie Interstellar"*

---

## ⚙️ Environment Variables

| Variable | Description |
|----------|-------------|
| `GENAI_API_KEY` | Google Gemini API key from [Google AI Studio](https://aistudio.google.com) |

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

## 🙋‍♂️ Author

**Akash Mali**
- GitHub: [@Akashmalii](https://github.com/Akashmalii)

---

⭐ If you found this project helpful, please give it a star!
