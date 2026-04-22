import requests
from bs4 import BeautifulSoup
import openpyxl

def detect_tech_stack(url):
    try:
        response = requests.get(url, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
        html = response.text.lower()
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return {}

    soup = BeautifulSoup(html, "html.parser")

    detected = {
        "Frontend Frameworks": [],
        "Styling": [],
        "Backend / CMS / eCommerce": [],
        "Security": [],
        "CDN / Hosting": [],
        "Analytics / Advertising": [],
        "Tag Managers": [],
        "CRM / Live Chat": [],
        "Miscellaneous / Build Tools": []
    }

    patterns = {
        "Frontend Frameworks": [("svelte", "Svelte"), ("react", "React"), ("vue", "Vue.js"), ("angular", "Angular"), ("sveltekit", "SvelteKit")],
        "Styling": [("tailwind", "Tailwind CSS"), ("bootstrap", "Bootstrap"), ("bulma", "Bulma"), ("foundation", "Foundation")],
        "Backend / CMS / eCommerce": [("wp-content", "WordPress"), ("shopify", "Shopify"), ("php", "PHP"), ("asp.net", "ASP.NET"), ("node.js", "Node.js")],
        "Security": [("recaptcha", "reCAPTCHA"), ("hsts", "HSTS"), ("cloudflare", "Cloudflare"), ("sucuri", "Sucuri")],
        "CDN / Hosting": [("cloudfront", "Amazon CloudFront"), ("aws", "Amazon Web Services"), ("cdn", "Generic CDN"), ("azure", "Microsoft Azure")],
        "Analytics / Advertising": [("google-analytics", "Google Analytics"), ("gtag", "GA4"), ("tiktok", "TikTok Pixel"), ("googleads", "Google Ads"), ("facebook", "Meta Pixel"), ("browser-insights", "Cloudflare Browser Insights")],
        "Tag Managers": [("googletagmanager", "Google Tag Manager"), ("tagmanager", "Generic Tag Manager")],
        "CRM / Live Chat": [("intercom", "Intercom"), ("hubspot", "HubSpot CRM"), ("zendesk", "Zendesk"), ("drift", "Drift")],
        "Miscellaneous / Build Tools": [("vite", "Vite"), ("webpack", "Webpack"), ("open graph", "Open Graph"), ("json-ld", "JSON-LD")]
    }

    for category, signs in patterns.items():
        for pattern, tech in signs:
            if pattern in html:
                detected[category].append(tech)

    detected = {k: v for k, v in detected.items() if v}
    return detected


def export_to_excel(urls, filename="tech_stack_report.xlsx"):
    wb = openpyxl.Workbook()
    wb.remove(wb.active)  # remove default sheet

    for url in urls:
        print(f"\n🔍 Scanning {url} ...")
        tech_stack = detect_tech_stack(url)

        ws = wb.create_sheet(title=url.replace("https://", "").replace("http://", "")[:31])
        ws.append(["Category", "Technologies Detected"])

        if tech_stack:
            for category, techs in tech_stack.items():
                ws.append([category, ", ".join(sorted(set(techs)))])
        else:
            ws.append(["No data found", "N/A"])

    wb.save(filename)
    print(f"\n✅ All results saved to {filename}")


# ====== Example Usage ======
urls_to_scan = [
    "https://shamrockroofer.com",
    "https://example.com",
    "https://wordpress.org"
]

export_to_excel(urls_to_scan)
