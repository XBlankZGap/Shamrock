import requests
import xml.etree.ElementTree as ET
import concurrent.futures

# ============= CONFIGURATION =============
SITEMAP_INDEX_URL = "https://www.shamrockroofer.com/sitemap_index.xml"

# Dictionary of key location pages
MAJOR_LOCATIONS = {
    "Clinton": "https://www.shamrockroofer.com/location/clinton/",
    "Colorado Springs": "https://www.shamrockroofer.com/location/colorado-springs/",
    "Denver": "https://www.shamrockroofer.com/location/denver/",
    "Des Moines": "https://www.shamrockroofer.com/location/iowa/",
    "Fort Smith": "https://www.shamrockroofer.com/location/fort-smith/",
    "Houston": "https://www.shamrockroofer.com/location/houston/",
    "Kansas City": "https://www.shamrockroofer.com/location/kansas-city/",
    "Lake St. Louis": "https://www.shamrockroofer.com/location/st-louis/",
    "Lee's Summit": "https://www.shamrockroofer.com/location/lees-summit/",
    "Liberty": "https://www.shamrockroofer.com/location/liberty/",
    "Lincoln": "https://www.shamrockroofer.com/location/lincoln-ne/",
    "Little Rock": "https://www.shamrockroofer.com/location/little-rock/",
    "NW Arkansas": "https://www.shamrockroofer.com/location/nw-arkansas/",
    "Oklahoma City": "https://www.shamrockroofer.com/location/oklahoma-city/",
    "Omaha": "https://www.shamrockroofer.com/location/omaha/",
    "Sioux Falls": "https://www.shamrockroofer.com/location/sioux-falls/",
    "Springfield": "https://www.shamrockroofer.com/location/springfield/",
    "Texoma": "https://www.shamrockroofer.com/location/texoma/",
    "Tulsa": "https://www.shamrockroofer.com/location/tulsa/",
    "Wichita": "https://www.shamrockroofer.com/location/wichita/"
}
# ==========================================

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
    """Extract all sitemap URLs from the sitemap index."""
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

def check_url_status(url):
    """Check HTTP status of a URL."""
    try:
        r = requests.head(url, allow_redirects=True, timeout=10)
        return url, r.status_code
    except requests.RequestException:
        return url, "Error"

def run_url_checks(urls):
    """Check multiple URLs in parallel."""
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=15) as executor:
        for url, status in executor.map(check_url_status, urls):
            results.append((url, status))
    return results

def main():
    print("🔍 Fetching all sitemap URLs...")
    sitemap_links = extract_sitemap_links(SITEMAP_INDEX_URL)
    print(f"Found {len(sitemap_links)} sitemaps.\n")

    all_urls = []
    for sitemap in sitemap_links:
        print(f"📂 Extracting URLs from: {sitemap}")
        urls = extract_page_urls(sitemap)
        print(f" → Found {len(urls)} URLs.")
        all_urls.extend(urls)

    print(f"\n🌐 Total URLs collected from all sitemaps: {len(all_urls)}")

    # ==========================================
    # 🧩 CHECK IF MAJOR LOCATIONS EXIST IN SITEMAPS
    # ==========================================
    print("\n🔎 Checking if major location pages are included in sitemap...\n")

    normalized_sitemap_urls = set(u.rstrip('/') for u in all_urls)
    missing_in_sitemap = []

    for name, url in MAJOR_LOCATIONS.items():
        normalized = url.rstrip('/')
        if normalized in normalized_sitemap_urls:
            print(f"✅ {name} — Present in sitemap")
        else:
            print(f"❌ {name} — NOT found in sitemap")
            missing_in_sitemap.append((name, url))

    if missing_in_sitemap:
        print("\n🚨 Missing Location URLs (Not in Sitemap):")
        for name, url in missing_in_sitemap:
            print(f"  - {name}: {url}")
    else:
        print("\n🎯 All major location pages are included in sitemap.")

    # Continue with normal URL status checks
    print("\n🚦 Checking all URLs...")
    results = run_url_checks(all_urls)

    print("\n📊 Status Summary:")
    alive = [r for r in results if r[1] == 200]
    redirects = [r for r in results if isinstance(r[1], int) and 300 <= r[1] < 400]
    broken = [r for r in results if r[1] != 200 and not (isinstance(r[1], int) and 300 <= r[1] < 400)]

    print(f"✅ Working URLs: {len(alive)}")
    print(f"➡️ Redirected: {len(redirects)}")
    print(f"❌ Broken or Error: {len(broken)}")

    if broken:
        print("\n🚨 Broken URLs Detected:")
        for url, code in broken:
            # Find if it’s one of the major locations
            name = next((n for n, u in MAJOR_LOCATIONS.items() if u == url), None)
            if name:
                print(f"  ❌ {name} ({code}) → {url}")
            else:
                print(f"  ❌ {code} → {url}")

if __name__ == "__main__":
    main()
