import requests
import xml.etree.ElementTree as ET
from urllib.parse import urlparse
from datetime import datetime, timedelta
import csv

ROOT_SITEMAP = "https://www.shamrockroofer.com/sitemap_index.xml"
REPORT_FILE = "sitemap_audit_report.csv"
HEADERS = ["Sitemap URL", "Type", "HTTP", "Encoding", "Valid XML", "UTF-8 OK", "URLs Found", "Old Entries", "Errors"]

def fetch(url):
    try:
        r = requests.get(url, timeout=15)
        return r.text, r.status_code, r.encoding
    except Exception as e:
        return "", "Error", str(e)

def parse_xml(content):
    try:
        root = ET.fromstring(content)
        return root, True
    except Exception as e:
        return None, False

def audit_sitemap(url):
    text, status, encoding = fetch(url)
    if status != 200:
        return [url, "N/A", status, encoding, False, False, 0, 0, "Fetch failed"]

    root, valid_xml = parse_xml(text)
    if not valid_xml:
        return [url, "N/A", status, encoding, False, encoding.lower() == "utf-8", 0, 0, "Invalid XML"]

    tag = root.tag.lower()
    urls_count, old_entries = 0, 0
    errors = []

    if "sitemapindex" in tag:
        typ = "Sitemap Index"
        for sm in root.findall("{http://www.sitemaps.org/schemas/sitemap/0.9}sitemap"):
            loc = sm.find("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")
            if loc is not None:
                sub_report = audit_sitemap(loc.text.strip())
                all_reports.append(sub_report)
    elif "urlset" in tag:
        typ = "URL Set"
        for url_node in root.findall("{http://www.sitemaps.org/schemas/sitemap/0.9}url"):
            urls_count += 1
            lastmod = url_node.find("{http://www.sitemaps.org/schemas/sitemap/0.9}lastmod")
            if lastmod is not None:
                try:
                    lm_date = datetime.fromisoformat(lastmod.text.replace("Z", "+00:00"))
                    if lm_date < datetime.now(tz=lm_date.tzinfo) - timedelta(days=180):
                        old_entries += 1
                except Exception:
                    pass
    else:
        typ = "Unknown"

    return [url, typ, status, encoding, True, encoding.lower() == "utf-8", urls_count, old_entries, ", ".join(errors)]

# Run audit
all_reports = []
all_reports.append(audit_sitemap(ROOT_SITEMAP))

# Write report
with open(REPORT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(HEADERS)
    for row in all_reports:
        writer.writerow(row)

print(f"✅ Sitemap audit completed. Report saved to {REPORT_FILE}")
