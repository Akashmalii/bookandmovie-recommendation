import os
from dotenv import load_dotenv
from google import genai
from langchain_core.messages import HumanMessage, AIMessage
from embeddings import load_indexes

load_dotenv()

# ── Initialize Gemini client (new SDK) ────────────────────────────────────────
client = genai.Client(api_key=os.getenv("GENAI_API_KEY"))
book_index, movie_index = load_indexes()

# ── Node 1: Detect intent ─────────────────────────────────────────────────────
def intent_router(state: dict) -> dict:
    query = state["query"].lower()
    if any(w in query for w in ["book", "novel", "read", "author", "written"]):
        intent = "book"
    elif any(w in query for w in ["movie", "film", "watch", "actor", "director"]):
        intent = "movie"
    else:
        intent = "both"
    return {"intent": intent}

# ── Node 2: Retrieve relevant context ────────────────────────────────────────
def retriever(state: dict) -> dict:
    query = state["query"]
    intent = state["intent"]
    context_parts = []

    if intent in ("book", "both"):
        book_docs = book_index.similarity_search(query, k=3)
        context_parts.append("BOOKS:\n" + "\n".join(d.page_content for d in book_docs))

    if intent in ("movie", "both"):
        movie_docs = movie_index.similarity_search(query, k=3)
        context_parts.append("MOVIES:\n" + "\n".join(d.page_content for d in movie_docs))

    return {"context": "\n\n".join(context_parts)}

# ── Node 3: Generate answer with Gemini ──────────────────────────────────────
def llm_generator(state: dict) -> dict:
    history = "\n".join(
        f"{'User' if isinstance(m, HumanMessage) else 'Assistant'}: {m.content}"
        for m in state["messages"][-6:]
    )

    prompt = f"""You are a helpful movie and book recommendation assistant.

Conversation history:
{history}

Relevant context from our database:
{state['context']}

User query: {state['query']}

Give a warm, personalized recommendation. Mention titles, authors/directors, and why you recommend them. If nothing matches, say so honestly."""

    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt
    )

    return {
        "response": response.text,
        "messages": [
            HumanMessage(content=state["query"]),
            AIMessage(content=response.text)
        ]
    }