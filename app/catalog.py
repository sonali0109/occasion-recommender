"""Load the raw product payloads and normalise them into one clean schema."""
from __future__ import annotations
import json
import re
from pathlib import Path

# The assignment names fields product_id / title / vendor_category_desc / files,
# but the supplied JSON uses id / name / shortDescription / mainImage.
# `pick` accepts either naming so both payload styles work.
def pick(p: dict, *keys, default=""):
    for k in keys:
        v = p.get(k)
        if v not in (None, "", []):
            return v
    return default

# The data has no human-readable category text (only opaque categoryId),
# so we derive a display category from the product text.
CATEGORY_RULES = [
    ("Flowers", r"flower|bouquet|\brose\b(?! ?gold)|roses|tulip|lil(y|ies)|marigold|orchid|blossom"),
    ("Chocolates & Food", r"chocolate|dry ?fruit|cake|sweet|mithai|hamper|cookie|snack"),
    ("Watches", r"watch"),
    ("Jewellery", r"necklace|nacklace|bracelet|earring|earing|stud|choker|jewel|ring\b|pendant"),
    ("Perfume & Beauty", r"perfume|fragrance|eau de|beauty|skincare"),
    ("Clothing", r"shirt|t-?shirt|tshirt|jean|cargo|pant|kurti|saree|suit|dress|office wear|polo"),
    ("Stationery", r"pen\b|pens\b|notebook|journal|diary"),
    ("Wellness", r"wellness|self-?care|fitness|health"),
    ("Home & Decor", r"candle|decor|plant|planter|bamboo|lamp|frame"),
    ("Gift Accessories", r"gift wrap|wrapping|gift"),
]


def derive_category(title: str, rest: str = "") -> str:
    """Title wins over description: 'Rose gold watch' is a watch, not a flower."""
    for text in (title.lower(), f"{title} {rest}".lower()):
        for label, pat in CATEGORY_RULES:
            if re.search(pat, text):
                return label
    return "Other"


def load_catalog(path: str | Path) -> list[dict]:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    items = []
    for p in raw:
        # skip products that are not live
        if p.get("deletedAt") or p.get("isApproved") is False:
            continue
        if p.get("status") not in (None, "ACTIVE"):
            continue
        title = str(pick(p, "title", "name")).strip()
        desc = str(pick(p, "description")).strip()
        short = str(pick(p, "shortDescription")).strip()
        files = p.get("files") or ([p["mainImage"]] if p.get("mainImage") else [])
        category = pick(p, "vendor_category_desc") or derive_category(title, f"{short} {desc}")
        items.append({
            "product_id": pick(p, "product_id", "productId", "id"),
            "vendor_id": pick(p, "vendor_id", "vendorId", "shopId"),
            "vendor": str(pick(p, "brand")),
            "category": category,
            "title": title,
            "description": desc or short,
            "short_description": short,
            "image": files[0] if files else "",
            "price": pick(p, "price", default=None),
        })
    return items
