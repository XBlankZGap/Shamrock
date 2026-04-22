import requests
import pandas as pd
from bs4 import BeautifulSoup
import json
from urllib.parse import urlparse
from tqdm import tqdm

# === CONFIG ===
INPUT_FILE = "all_sitemap_urls.csv"   # your uploaded sitemap list
OUTPUT_FILE = "schema_audit_results.csv"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; SchemaAuditBot/1.0)"}

def extract_jsonld_blocks(html):
    """Extract all JSON-LD blocks and return parsed JSON."""
    soup = BeautifulSoup(html, "html.parser")
    scripts = soup.find_all("script", {"type": "application/ld+json"})
    blocks = []
    for s in scripts:
        try:
            data = json.loads(s.string)
            blocks.append(data)
        except Exception:
            continue
    return blocks

def check_schema_features(blocks):
    """Check for image and localization schema."""
    has_image_schema = False
    has_local_schema = False
    all_types = set()

    def walk(obj):
        nonlocal has_image_schema, has_local_schema
        if isinstance(obj, dict):
            if "@type" in obj:
                t = obj["@type"]
                all_types.add(t)
                if t == "ImageObject":
                    has_image_schema = True
                if "Local" in t or t in ["LocalBusiness", "Place", "Organization"]:
                    has_local_schema = True
            for v in obj.values():
                walk(v)
        elif isinstance(obj, list):
            for v in obj:
                walk(v)

    for b in blocks:
        walk(b)

    return has_image_schema, has_local_schema, ", ".join(all_types)

def main():
    df = pd.read_csv(INPUT_FILE)
    urls = df.iloc[:, 0].dropna().tolist()  # first column assumed to be URLs

    results = []
    for url in tqdm(urls, desc="Checking URLs"):
        try:
            r = requests.get(url, headers=HEADERS, timeout=15)
            if r.status_code != 200:
                results.append([url, r.status_code, "Failed", "Failed", ""])
                continue
            blocks = extract_jsonld_blocks(r.text)
            img, loc, types = check_schema_features(blocks)
            results.append([url, r.status_code, img, loc, types])
        except Exception as e:
            results.append([url, "Error", False, False, str(e)])

    out_df = pd.DataFrame(results, columns=[
        "URL", "Status", "Has_Image_Schema", "Has_Local_Schema", "Schema_Types"
    ])
    out_df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")
    print(f"\n✅ Done! Results saved to: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
