import requests
import xml.etree.ElementTree as ET
import pandas as pd
from collections import defaultdict

# Main sitemap index URL
sitemap_index_url = "https://www.shamrockroofer.com/sitemap.xml"

def fetch_sitemap(url):
    """Fetch sitemap XML and return parsed ElementTree root"""
    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        return ET.fromstring(response.content)
    except Exception as e:
        print(f"❌ Error fetching sitemap {url}: {e}")
        return None

def parse_sitemap(url):
    """Parse a normal sitemap with <url> entries"""
    root = fetch_sitemap(url)
    if root is None:
        return []

    pages = []
    namespace = {"ns": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    for url_tag in root.findall("ns:url", namespace):
        loc = url_tag.find("ns:loc", namespace)
        lastmod = url_tag.find("ns:lastmod", namespace)
        if loc is not None:
            pages.append({
                "url": loc.text,
                "lastmod": lastmod.text if lastmod is not None else None
            })
    return pages

def parse_sitemap_index(url):
    """Parse a sitemap index and return all URLs from contained sitemaps"""
    root = fetch_sitemap(url)
    if root is None:
        return []

    namespace = {"ns": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    all_pages = []

    for sitemap_tag in root.findall("ns:sitemap", namespace):
        loc = sitemap_tag.find("ns:loc", namespace)
        if loc is not None:
            print(f"🔗 Parsing child sitemap: {loc.text}")
            pages = parse_sitemap(loc.text)
            all_pages.extend(pages)

    return all_pages

def main():
    print(f"🔍 Fetching all pages from sitemap index: {sitemap_index_url}")
    all_pages = parse_sitemap_index(sitemap_index_url)

    # Count pages per date
    frequency = defaultdict(list)
    for page in all_pages:
        date = page["lastmod"][:10] if page["lastmod"] else "Unknown"
        frequency[date].append(page["url"])

    # Prepare report
    report = []
    for date, urls in sorted(frequency.items()):
        report.append({
            "date": date,
            "num_pages": len(urls),
            "urls": "\n".join(urls)
        })

    df = pd.DataFrame(report)
    df.to_excel("sitemap_indexed_pages.xlsx", index=False)
    print("\n✅ Report saved to 'sitemap_indexed_pages.xlsx'")

if __name__ == "__main__":
    main()
