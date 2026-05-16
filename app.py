# import streamlit as st
# from agent.graph import chatbot
# from langchain_core.messages import HumanMessage
# import warnings
# warnings.filterwarnings("ignore")

# from dotenv import load_dotenv
# import os

# load_dotenv()
# print("API KEY:", os.getenv("GOOGLE_API_KEY"))  # debug

# st.set_page_config(page_title="📚🎬 Book & Movie Recommender", layout="centered")
# st.title("📚🎬 Book & Movie Recommender")
# st.caption("Powered by RAG · LangGraph · Gemini")

# # Session state for chat history
# if "messages" not in st.session_state:
#     st.session_state.messages = []
# if "graph_messages" not in st.session_state:
#     st.session_state.graph_messages = []

# # Display chat history
# for msg in st.session_state.messages:
#     with st.chat_message(msg["role"]):
#         st.markdown(msg["content"])

# # User input
# if prompt := st.chat_input("Ask for a book or movie recommendation..."):
#     st.session_state.messages.append({"role": "user", "content": prompt})
#     with st.chat_message("user"):
#         st.markdown(prompt)

#     with st.chat_message("assistant"):
#         with st.spinner("Finding the best picks for you..."):
#             result = chatbot.invoke({
#                 "query": prompt,
#                 "messages": st.session_state.graph_messages,
#                 "intent": "",
#                 "context": "",
#                 "response": ""
#             })
#         response = result["response"]
#         st.markdown(response)
#         st.session_state.graph_messages = result["messages"]

#     st.session_state.messages.append({"role": "assistant", "content": response})
import streamlit as st
from agent.graph import chatbot
from langchain_core.messages import HumanMessage
import warnings
import os
from dotenv import load_dotenv

# --- CONFIG & SETUP ---
warnings.filterwarnings("ignore")
load_dotenv()

st.set_page_config(
    page_title="VibeCheck: Books & Movies",
    page_icon="🎬",
    layout="wide", # Wider layout for a more "app-like" feel
    initial_sidebar_state="expanded"
)

# --- MODERN STYLING (CSS) ---
st.markdown("""
    <style>
    /* Dark Gradient Background */
    .stApp {
        background: linear-gradient(160deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
        color: #ffffff;
    }
    
    /* Glassmorphism Sidebar */
    [data-testid="stSidebar"] {
        background-color: rgba(255, 255, 255, 0.05) !important;
        backdrop-filter: blur(10px);
        border-right: 1px solid rgba(255, 255, 255, 0.1);
    }

    /* Professional Chat Bubbles */
    [data-testid="stChatMessage"] {
        background: rgba(255, 255, 255, 0.07);
        border-radius: 15px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        box-shadow: 0 4px 15px rgba(0,0,0,0.3);
        margin-bottom: 20px;
    }

    /* Recommendations Highlight */
    .rec-box {
        background: linear-gradient(90deg, rgba(108, 92, 231, 0.2) 0%, rgba(0, 206, 201, 0.2) 100%);
        padding: 20px;
        border-radius: 12px;
        border-left: 4px solid #6c5ce7;
        margin-top: 10px;
    }

    /* Custom Titles */
    .main-title {
        font-family: 'Inter', sans-serif;
        font-weight: 800;
        background: -webkit-linear-gradient(#fff, #a29bfe);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3rem !important;
        text-align: center;
    }
    </style>
    """, unsafe_allow_html=True)

# --- SIDEBAR CONTROLS ---
with st.sidebar:
    st.markdown("<h2 style='text-align: center;'>🎬 Settings</h2>", unsafe_allow_html=True)
    st.info("Tailor your recommendations using the parameters below.")
    
    rec_mode = st.selectbox("Search Priority", ["Hybrid (Balanced)", "Deep Plot Analysis", "Popularity Based"])
    content_filter = st.multiselect("Content Type", ["Movies", "Books"], default=["Movies", "Books"])
    
    st.markdown("---")
    if st.button("🗑️ Clear Conversation"):
        st.session_state.messages = []
        st.session_state.graph_messages = []
        st.rerun()

    st.markdown("### ✨ Pro Tip")
    st.caption("Try asking for 'books that feel like the movie Interstellar' to test the RAG cross-domain mapping!")

# --- MAIN INTERFACE ---
st.markdown("<h1 class='main-title'>📚🎬 Recommender</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; opacity: 0.7;'>Powered by LangGraph & Gemini 2.5</p>", unsafe_allow_html=True)

# Session state for chat history
if "messages" not in st.session_state:
    st.session_state.messages = []
if "graph_messages" not in st.session_state:
    st.session_state.graph_messages = []

# Display chat history in a container
chat_container = st.container()

with chat_container:
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

# User input
if prompt := st.chat_input("What are we watching or reading today?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        # 2026 Status Indicator (Replaces basic Spinner)
        with st.status("🧠 Searching database & analyzing vibes...", expanded=False) as status:
            st.write("Initializing RAG pipeline...")
            
            result = chatbot.invoke({
                "query": prompt,
                "messages": st.session_state.graph_messages,
                "intent": rec_mode,
                "context": "",
                "response": ""
            })
            
            st.write("Ranking similar titles...")
            status.update(label="✅ Found perfect matches!", state="complete", expanded=False)
            
        response = result["response"]
        
        # Wrap the response in a styled div
        st.markdown(f'<div class="rec-box">{response}</div>', unsafe_allow_html=True)
        
        st.session_state.graph_messages = result["messages"]
        st.session_state.messages.append({"role": "assistant", "content": response})