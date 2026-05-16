import requests
import json
import time
import os
from tqdm import tqdm
from dotenv import load_dotenv
import random

load_dotenv()

TMDB_KEY = os.getenv("TMDB_API_KEY")
BASE     = "https://api.themoviedb.org/3"
SAVE_PATH       = "data/raw/movie.json"
PROGRESS_PATH   = "data/raw/movie_progress.json"  # resume checkpoint

os.makedirs("data/raw", exist_ok=True)

# ── Retry-safe GET ─────────────────────────────────────────────────
def safe_get(url: str, retries: int = 7, base_wait: float = 5.0) -> dict:
    """
    Retries on ConnectionResetError, NameResolutionError, 429, 503.
    Uses exponential backoff + jitter.
    """
    for attempt in range(retries):
        try:
            res = requests.get(url, timeout=15)

            if res.status_code == 200:
                return res.json()

            elif res.status_code == 429:
                # TMDB rate limit — wait longer
                wait = base_wait * (2 ** attempt) + random.uniform(1, 3)
                print(f"\n  [429 Rate Limit] Waiting {wait:.1f}s before retry {attempt+1}/{retries}")
                time.sleep(wait)

            elif res.status_code in (500, 502, 503, 504):
                wait = base_wait * (2 ** attempt)
                print(f"\n  [Server Error {res.status_code}] Waiting {wait:.1f}s")
                time.sleep(wait)

            else:
                print(f"\n  [HTTP {res.status_code}] Skipping: {url}")
                return {}

        except (requests.exceptions.ConnectionError,
                requests.exceptions.Timeout,
                requests.exceptions.ChunkedEncodingError) as e:
            wait = base_wait * (2 ** attempt) + random.uniform(0, 2)
            print(f"\n  [Network Error attempt {attempt+1}/{retries}] {type(e).__name__} — waiting {wait:.1f}s")
            time.sleep(wait)

    print(f"\n  [FAILED after {retries} retries] Skipping: {url}")
    return {}


# ── Helper fetchers ────────────────────────────────────────────────
def get_all_genres() -> dict:
    url  = f"{BASE}/genre/movie/list?api_key={TMDB_KEY}&language=en-US"
    data = safe_get(url)
    return {g["id"]: g["name"] for g in data.get("genres", [])}


def get_cast(movie_id: int) -> list:
    url  = f"{BASE}/movie/{movie_id}/credits?api_key={TMDB_KEY}"
    data = safe_get(url)
    return [c["name"] for c in data.get("cast", [])[:6]]


def get_director(movie_id: int) -> str:
    url  = f"{BASE}/movie/{movie_id}/credits?api_key={TMDB_KEY}"
    data = safe_get(url)
    for person in data.get("crew", []):
        if person.get("job") == "Director":
            return person["name"]
    return "Unknown"


def get_keywords(movie_id: int) -> list:
    url  = f"{BASE}/movie/{movie_id}/keywords?api_key={TMDB_KEY}"
    data = safe_get(url)
    return [k["name"] for k in data.get("keywords", [])[:10]]


# ── Save helpers ───────────────────────────────────────────────────
def load_existing() -> tuple[list, set, dict]:
    """Load already-scraped movies and progress checkpoint."""
    movies   = []
    seen_ids = set()

    if os.path.exists(SAVE_PATH):
        with open(SAVE_PATH, encoding="utf-8") as f:
            movies = json.load(f)
        seen_ids = {m["title"].lower().strip() for m in movies}
        print(f"Resumed: {len(movies)} movies already saved.")

    progress = {}
    if os.path.exists(PROGRESS_PATH):
        with open(PROGRESS_PATH, encoding="utf-8") as f:
            progress = json.load(f)
        print(f"Progress checkpoint: {progress}")

    return movies, seen_ids, progress


def save(movies: list, progress: dict):
    with open(SAVE_PATH, "w", encoding="utf-8") as f:
        json.dump(movies, f, indent=2, ensure_ascii=False)
    with open(PROGRESS_PATH, "w") as f:
        json.dump(progress, f, indent=2)


# ── Core scraping logic ────────────────────────────────────────────
def parse_movie(m: dict, genres_map: dict,
                fetch_credits: bool = True) -> dict:
    mid = m.get("id", 0)
    cast     = get_cast(mid)     if fetch_credits else []
    director = get_director(mid) if fetch_credits else "Unknown"

    return {
        "title":             m.get("title", "Unknown"),
        "release_date":      m.get("release_date", "N/A"),
        "summary":           m.get("overview", ""),
        "movie_genres_list": [genres_map.get(gid, "") for gid in m.get("genre_ids", [])],
        "movie_actor_list":  cast,
        "director":          director,
        "original_language": m.get("original_language", "en"),
        "vote_average":      m.get("vote_average", 0),
        "popularity":        m.get("popularity", 0),
        "tmdb_id":           mid,
    }


def scrape_endpoint(endpoint: str, genres_map: dict,
                    movies: list, seen_ids: set,
                    start_page: int = 1, total_pages: int = 500):

    print(f"\nEndpoint: {endpoint} (from page {start_page})")

    for page in tqdm(range(start_page, total_pages + 1), desc=f"  {endpoint}"):
        url  = f"{BASE}/{endpoint}?api_key={TMDB_KEY}&page={page}"
        data = safe_get(url)

        results = data.get("results", [])
        if not results:
            print(f"\n  No results at page {page}, stopping endpoint.")
            break

        for m in results:
            key = m.get("title", "").lower().strip()
            if key and key not in seen_ids:
                seen_ids.add(key)
                movies.append(parse_movie(m, genres_map))

        # Save every 10 pages so you never lose progress
        if page % 10 == 0:
            save(movies, {"phase": "endpoint", "endpoint": endpoint, "page": page})
            tqdm.write(f"  Saved checkpoint: {len(movies)} movies at page {page}")

        time.sleep(0.3)  # gentle rate limiting

    return movies, seen_ids


def scrape_by_language(lang: str, genres_map: dict,
                       movies: list, seen_ids: set,
                       start_page: int = 1, total_pages: int = 50):

    print(f"\nLanguage: {lang} (from page {start_page})")

    for page in tqdm(range(start_page, total_pages + 1), desc=f"  Lang: {lang}"):
        url = (f"{BASE}/discover/movie?api_key={TMDB_KEY}"
               f"&with_original_language={lang}&page={page}"
               f"&sort_by=popularity.desc")
        data = safe_get(url)

        results = data.get("results", [])
        if not results:
            break

        for m in results:
            key = m.get("title", "").lower().strip()
            if key and key not in seen_ids:
                seen_ids.add(key)
                movies.append(parse_movie(m, genres_map, fetch_credits=False))

        if page % 10 == 0:
            save(movies, {"phase": "language", "lang": lang, "page": page})
            tqdm.write(f"  Saved checkpoint: {len(movies)} movies")

        time.sleep(0.3)

    return movies, seen_ids


# ── Main ───────────────────────────────────────────────────────────
def scrape_all_movies(target: int = 40000):
    print("Loading existing progress...")
    movies, seen_ids, progress = load_existing()

    print("\nFetching genre list...")
    genres_map = get_all_genres()

    # ── Phase 1: Main endpoints ──────────────────────────────────
    endpoints = [
        "movie/popular",
        "movie/top_rated",
        "movie/now_playing",
        "movie/upcoming",
    ]

    for endpoint in endpoints:
        if len(movies) >= target:
            break

        # Resume from checkpoint if interrupted mid-endpoint
        start_page = 1
        if (progress.get("phase") == "endpoint"
                and progress.get("endpoint") == endpoint):
            start_page = progress.get("page", 1) + 1
            print(f"Resuming {endpoint} from page {start_page}")

        movies, seen_ids = scrape_endpoint(
            endpoint, genres_map, movies, seen_ids,
            start_page=start_page, total_pages=500
        )
        save(movies, {"phase": "endpoint", "endpoint": endpoint, "page": 500})
        print(f"After {endpoint}: {len(movies)} unique movies")

    # ── Phase 2: World languages ──────────────────────────────────
    languages = [
        "hi", "fr", "de", "ja", "ko", "zh",
        "es", "it", "pt", "ru", "ar", "tr",
        "bn", "ta", "ml", "te", "mr"
    ]

    for lang in languages:
        if len(movies) >= target:
            print(f"\nTarget of {target} reached!")
            break

        start_page = 1
        if (progress.get("phase") == "language"
                and progress.get("lang") == lang):
            start_page = progress.get("page", 1) + 1

        movies, seen_ids = scrape_by_language(
            lang, genres_map, movies, seen_ids,
            start_page=start_page, total_pages=50
        )
        save(movies, {"phase": "language", "lang": lang, "page": 50})
        print(f"After language '{lang}': {len(movies)} unique movies")
        time.sleep(1)

    # Final save
    save(movies, {"phase": "done"})
    print(f"\nDone! {len(movies)} movies saved to {SAVE_PATH}")


if __name__ == "__main__":
    scrape_all_movies(target=40000)