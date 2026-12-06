# Occasion-Based Product Recommendation System

Type an occasion (Birthday, Wedding, Diwali, Valentine's Day, Office Party, ...) and get a ranked grid of matching products from the catalog, shown right below the input.

## Setup

```bash
git clone <your-repo-url> && cd occasion-recommender
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://localhost:8000. Run tests with `pytest`.

## API

`GET /api/recommend?occasion=Diwali&limit=12`

```json
{
  "occasion": "Diwali",
  "matched_occasion": "diwali",
  "results": [
    {
      "product_id": "...",
      "title": "...",
      "category": "...",
      "description": "...",
      "image": "https://...",
      "vendor": "...",
      "price": "1999",
      "score": 1.25
    }
  ]
}
```

`GET /api/health` returns the number of products loaded.

## How it works (design decisions)

1. **Catalog normalisation** (`app/catalog.py`). The supplied JSON uses `id/name/shortDescription/mainImage`, not the PDF's `product_id/title/files`, so a `pick()` helper accepts both. Inactive, unapproved or deleted products are dropped (104 of 110 remain). The data has no readable category text (only an opaque `categoryId`), so a display category is derived from the title first, then the description.
2. **Occasion understanding** (`app/occasions.py`). Product text rarely says "Valentine's Day", so each occasion maps to the words a matching product would use (rose, chocolate, romantic...). Aliases ("bday", "rakhi"), substrings ("my wife's birthday party") and typos ("birtday") are resolved. Unknown occasions fall back to the user's own words.
3. **Hybrid scoring** (`app/recommender.py`):
   - TF-IDF with character n-grams (tolerates plurals and misspellings in the catalog, e.g. "Nacklace"), cosine similarity against title, category and description.
   - Rule score: occasion keywords found in the title count double, in other text once.
   - Occasion-name boost/penalty: "Diwali Hampers" rises for Diwali and is pushed down for Christmas.
   - Optional semantic layer: `USE_EMBEDDINGS=1` with `sentence-transformers` installed adds `all-MiniLM-L6-v2` similarity.
   - Weak matches and duplicate listings are removed; if nothing passes the threshold the UI shows an empty state.
4. **UI** (`static/index.html`). Plain HTML/JS, no build step: input, Search button, quick-pick chips, responsive grid below the input, image fallback, empty state, HTML-escaped output.

## Limitations / next steps

- The occasion dictionary is hand-curated; an LLM or embeddings could expand it automatically.
- No click or purchase data, so ranking is content-based only.
- Many catalog descriptions are placeholder text ("good quality"), which limits relevance.
- Product image URLs in the supplied catalog returned 404 when tested, so cards show a "No image" placeholder.

## Libraries and AI usage

FastAPI, Uvicorn, scikit-learn, NumPy, (optional) sentence-transformers. Built with the help of an AI coding assistant (Claude), as allowed by the task rules.
