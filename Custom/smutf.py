import requests
import xml.etree.ElementTree as ET
import random
import re
import concurrent.futures

# ================= CONFIG =================
SITEMAP_INDEX_URL = "https://www.shamrockroofer.com/sitemap_index.xml"
TEST_SAMPLE_PER_SITEMAP = 5
HEADERS = {"User-Agent": "Mozilla/5.0 (SEO-AuditBot/1.0)"}
# ==========================================


def fetch(url):
    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        return r
    except Exception as e:
        print(f"❌ Error fetching {url}: {e}")
        return None


def check_encoding(content):
    """Detect encoding via XML header or meta charset."""
    # XML header
    m = re.search(r'encoding=["\']([\w\-]+)["\']', content[:200].decode("utf-8", "ignore"))
    if m:
        return m.group(1).upper()
    # HTML meta fallback
    m2 = re.search(r'<meta[^>]+charset=["\']?([\w\-]+)', content.decode("utf-8", "ignore"), re.I)
    return m2.group(1).upper() if m2 else "UNKNOWN"


def extract_sitemap_urls(index_url):
    """Get all <loc> links from sitemap index."""
    resp = fetch(index_url)
    if not resp or resp.status_code != 200:
        return []
    try:
        root = ET.fromstring(resp.content)
        return [sm.find("{http://www.sitemaps.org/schemas/sitemap/0.9}loc").text
                for sm in root.findall("{http://www.sitemaps.org/schemas/sitemap/0.9}sitemap")]
    except ET.ParseError:
        print("❌ Invalid XML in sitemap index.")
        return []


def extract_page_urls(sitemap_url):
    """Extract all <url><loc> links from sitemap."""
    resp = fetch(sitemap_url)
    if not resp or resp.status_code != 200:
        return [], None
    encoding = check_encoding(resp.content)
    try:
        root = ET.fromstring(resp.content)
        urls = [u.find("{http://www.sitemaps.org/schemas/sitemap/0.9}loc").text
                for u in root.findall("{http://www.sitemaps.org/schemas/sitemap/0.9}url")]
        return urls, encoding
    except ET.ParseError:
        return [], encoding


def check_page(url):
    """Inspect live page for SEO-critical tags."""
    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        html = r.text.lower()
        encoding = check_encoding(r.content)
        canonical = bool(re.search(r'<link[^>]+rel=["\']canonical["\']', html))
        robots_meta = re.findall(r'<meta[^>]+name=["\']robots["\'][^>]+content=["\']([^"\']+)["\']', html)
        return {
            "url": url,
            "status": r.status_code,
            "utf8": encoding == "UTF-8",
            "canonical": canonical,
            "robots": robots_meta[0] if robots_meta else "none"
        }
    except Exception as e:
        return {"url": url, "status": "Error", "utf8": False, "canonical": False, "robots": str(e)}


def main():
    print(f"🔍 Fetching sitemap index: {SITEMAP_INDEX_URL}")
    sitemap_urls = extract_sitemap_urls(SITEMAP_INDEX_URL)
    print(f"Found {len(sitemap_urls)} sitemaps.\n")

    report = []

    for sm_url in sitemap_urls:
        print(f"📂 Checking sitemap: {sm_url}")
        urls, encoding = extract_page_urls(sm_url)
        utf_ok = (encoding == "UTF-8")
        sample = random.sample(urls, min(TEST_SAMPLE_PER_SITEMAP, len(urls)))

        print(f" → URLs found: {len(urls)} | Encoding: {encoding} | UTF-8 OK: {utf_ok}")

        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
            results = list(ex.map(check_page, sample))

        utf8_fail = sum(1 for r in results if not r["utf8"])
        canon_fail = sum(1 for r in results if not r["canonical"])
        robots_bad = [r for r in results if "noindex" in r["robots"] or "nofollow" in r["robots"]]

        report.append({
            "sitemap": sm_url,
            "encoding": encoding,
            "utf_ok": utf_ok,
            "sample_tested": len(results),
            "utf8_fail": utf8_fail,
            "canon_fail": canon_fail,
            "robots_bad": len(robots_bad)
        })

    print("\n📊 SUMMARY REPORT\n")
    for r in report:
        print(f"🗂 {r['sitemap']}")
        print(f"   • Encoding: {r['encoding']} | UTF-8 OK: {r['utf_ok']}")
        print(f"   • Pages Tested: {r['sample_tested']} | UTF8 Fail: {r['utf8_fail']} | Canonical Missing: {r['canon_fail']} | Robots Issues: {r['robots_bad']}")
        print()

    print("✅ Audit Complete.\n")

if __name__ == "__main__":
    main()
