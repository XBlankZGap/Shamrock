import requests
import xml.etree.ElementTree as ET
import csv

# ============= CONFIGURATION =============
SITEMAP_INDEX_URL = "https://www.shamrockroofer.com/sitemap_index.xml"
OUTPUT_FILE = "all_sitemap_urls.csv"
# =========================================

def fetch_xml(url):
    """Fetch and parse XML from a URL."""
    try:
        r = requests.get(url, timeout=15)
        r.raise_for_status()
        return ET.fromstring(r.content)
    except Exception as e:
        print(f"❌ Error fetching {url}: {e}")
        return None

def extract_sitemap_links(index_url):
    """Extract all sitemap URLs from the main sitemap index."""
    root = fetch_xml(index_url)
    sitemaps = []
    if root is None:
        return sitemaps
    for sm in root.findall("{http://www.sitemaps.org/schemas/sitemap/0.9}sitemap"):
        loc = sm.find("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")
        if loc is not None:
            sitemaps.append(loc.text.strip())
    return sitemaps

def extract_page_urls(sitemap_url):
    """Extract all page URLs from a single sitemap."""
    root = fetch_xml(sitemap_url)
    urls = []
    if root is None:
        return urls
    for url_tag in root.findall("{http://www.sitemaps.org/schemas/sitemap/0.9}url"):
        loc = url_tag.find("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")
        if loc is not None:
            urls.append(loc.text.strip())
    return urls

def main():
    print("🔍 Fetching sitemap index...")
    sitemap_links = extract_sitemap_links(SITEMAP_INDEX_URL)
    print(f"Found {len(sitemap_links)} sitemap files.\n")

    all_urls = []
    for sitemap in sitemap_links:
        print(f"📂 Extracting from: {sitemap}")
        urls = extract_page_urls(sitemap)
        print(f" → Found {len(urls)} URLs.")
        all_urls.extend(urls)

    print(f"\n🌐 Total URLs found: {len(all_urls)}")

    # Save to CSV
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["URL"])
        for u in all_urls:
            writer.writerow([u])

    print(f"✅ URLs saved to: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
