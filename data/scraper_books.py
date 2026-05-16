import requests
import json
import time
from tqdm import tqdm
import os

os.makedirs("data/raw", exist_ok=True)

BASE_URL = "https://openlibrary.org"

SUBJECTS = [
    "science_fiction", "fantasy", "mystery", "romance", "thriller",
    "horror", "biography", "history", "philosophy", "psychology",
    "adventure", "crime", "drama", "poetry", "humor",
    "politics", "economics", "technology", "science", "travel",
    "art", "music", "sports", "cooking", "religion",
    "self_help", "business", "education", "children", "young_adult",
    "classics", "literary_fiction", "historical_fiction", "dystopia",
    "magic_realism", "mythology", "folklore", "graphic_novels",
    "japanese_literature", "french_literature", "russian_literature",
    "indian_literature", "african_literature", "latin_american_literature"
]

def get_books_by_subject(subject: str, limit: int = 300) -> list:
    books = []
    offset = 0
    page_limit = 100  # Open Library max per request

    while len(books) < limit:
        url = f"{BASE_URL}/subjects/{subject}.json?limit={page_limit}&offset={offset}"
        try:
            res = requests.get(url, timeout=10)
            if res.status_code != 200:
                break
            data = res.json()
            works = data.get("works", [])
            if not works:
                break

            for work in works:
                # Get detailed description
                description = get_book_description(work.get("key", ""))

                books.append({
                    "title":            work.get("title", "Unknown"),
                    "author":           work["authors"][0]["name"] if work.get("authors") else "Unknown",
                    "publication_date": str(work.get("first_publish_year", "N/A")),
                    "genres":           [subject.replace("_", " ")],
                    "description":      description or work.get("title", ""),
                    "cover_id":         work.get("cover_id", None),
                    "languages":        work.get("languages", []),
                    "subject_places":   work.get("subject_places", []),
                    "subject_people":   work.get("subject_people", []),
                })

            offset += page_limit
            if len(works) < page_limit:
                break

            time.sleep(0.5)  # respect rate limit

        except Exception as e:
            print(f"Error on subject {subject} offset {offset}: {e}")
            time.sleep(2)
            break

    return books[:limit]


def get_book_description(work_key: str) -> str:
    """Fetch full description from work detail page."""
    if not work_key:
        return ""
    try:
        url = f"{BASE_URL}{work_key}.json"
        res = requests.get(url, timeout=8)
        if res.status_code != 200:
            return ""
        data = res.json()
        desc = data.get("description", "")
        if isinstance(desc, dict):
            return desc.get("value", "")
        return str(desc)[:500]  # cap at 500 chars
    except:
        return ""


def scrape_all_books(target: int = 15000):
    all_books = []
    seen_titles = set()

    per_subject = max(300, target // len(SUBJECTS))

    for subject in tqdm(SUBJECTS, desc="Scraping subjects"):
        print(f"\nSubject: {subject}")
        books = get_books_by_subject(subject, limit=per_subject)

        for book in books:
            title_key = book["title"].lower().strip()
            if title_key not in seen_titles:
                seen_titles.add(title_key)
                all_books.append(book)

        print(f"  Got {len(books)} books | Total unique: {len(all_books)}")

        if len(all_books) >= target:
            print(f"Target of {target} reached!")
            break

        time.sleep(1)

    # Save
    out_path = "data/raw/book.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(all_books, f, indent=2, ensure_ascii=False)

    print(f"\nFinal: {len(all_books)} books saved to {out_path}")
    return all_books


if __name__ == "__main__":
    scrape_all_books(target=15000)