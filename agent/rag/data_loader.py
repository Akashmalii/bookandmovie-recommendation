import json
#from langchain.schema import Document
from langchain_core.documents import Document


def load_books(path="data/book.json") -> list[Document]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    return [
        Document(
            page_content=f"{b['title']} by {b['author']}. {b['description']}. Genres: {', '.join(b['genres'])}",
            metadata={
                "type": "book",
                "title": b["title"],
                "author": b["author"]
            }
        )
        for b in data
    ]
def load_movies(path="data/movies.json"):
    import json
    from langchain_core.documents import Document

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    return [
        Document(
            page_content=f"{m['title']} directed by {m['director']}. {m['summary']}. Genres: {', '.join(m['movie_genres_list'])}",
            metadata={
                "type": "movie",
                "title": m["title"],
                "director": m["director"]
            }
        )
        for m in data
    ]
    