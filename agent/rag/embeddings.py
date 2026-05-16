from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from rag.data_loader import load_books, load_movies

EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

def build_indexes():
    embedder = HuggingFaceEmbeddings(model_name=EMBED_MODEL)
    
    book_docs = load_books()
    movie_docs = load_movies()
    
    book_index = FAISS.from_documents(book_docs, embedder)
    movie_index = FAISS.from_documents(movie_docs, embedder)
    
    book_index.save_local("faiss_books")
    movie_index.save_local("faiss_movies")
    print("Indexes built and saved.")

def load_indexes():
    embedder = HuggingFaceEmbeddings(model_name=EMBED_MODEL)
    book_index = FAISS.load_local("faiss_books", embedder, allow_dangerous_deserialization=True)
    movie_index = FAISS.load_local("faiss_movies", embedder, allow_dangerous_deserialization=True)
    return book_index, movie_index

if __name__ == "__main__":
    build_indexes()