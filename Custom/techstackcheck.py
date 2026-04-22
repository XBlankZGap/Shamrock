import requests
from bs4 import BeautifulSoup
import re
import sys
import csv

# -------------------------------------
# 1️⃣ Technology signatures dictionary
# -------------------------------------
TECH_SIGNATURES = {
    # CMS
    "WordPress": [r"wp-content", r"wp-includes", r"generator.*wordpress"],
    "Wix": [r"wixstatic\.com"],
    "Squarespace": [r"squarespace\.com"],
    "Shopify": [r"cdn\.shopify\.com"],
    "Joomla": [r"index\.php\?option=com_"],
    "Drupal": [r"drupal-settings-json", r"sites/all/modules/"],
    "Ghost": [r"ghost\.org", r"content/themes/ghost"],
    "HubSpot CMS": [r"hs-scriptloader", r"hubspot\.com"],

    # JavaScript frameworks
    "React": [r"react", r"data-reactroot", r"react-dom"],
    "Angular": [r"ng-app", r"ng-controller", r"angular(\.min)?\.js"],
    "Vue.js": [r"vue(\.js)?", r"__vue__"],
    "Next.js": [r"_next/static", r"next\.config\.js"],
    "Nuxt.js": [r"_nuxt"],
    "jQuery": [r"jquery(\.min)?\.js"],
    "Svelte": [r"svelte"],

    # Backend / Server
    "PHP": [r"\.php"],
    "ASP.NET": [r"\.aspx", r"x-powered-by: asp\.net"],
    "Node.js": [r"express", r"node\.js"],
    "Python (Django/Flask)": [r"django", r"flask"],
    "Ruby on Rails": [r"rails"],
    "Java (Spring)": [r"springframework"],

    # Styling / UI
    "Bootstrap": [r"bootstrap(\.min)?\.css"],
    "Tailwind CSS": [r"tailwind(\.min)?\.css"],
    "Material UI": [r"material-ui"],

    # Analytics / Marketing
    "Google Analytics": [r"www\.google-analytics\.com", r"gtag\("],
    "Google Tag Manager": [r"googletagmanager\.com"],
    "Meta Pixel": [r"connect\.facebook\.net/en_us/fbevents\.js"],
    "Hotjar": [r"static\.hotjar\.com"],

    # Hosting / CDN / Server headers
    "Cloudflare": [r"server: cloudflare"],
    "Nginx": [r"server: nginx"],
    "Apache": [r"server: apache"],
    "Vercel": [r"vercel", r"x-vercel-id"],
    "Netlify": [r"netlify", r"x-nf-request-id"],
    "Amazon Web Services": [r"aws", r"amazonaws\.com"],
}

# -------------------------------------
# 2️⃣ Core detection function
# -------------------------------------
def detect_tech_stack(url):
    try:
        response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
        html = response.text.lower()
        headers = str(response.headers).lower()
        soup = BeautifulSoup(html, "html.parser")

        detected = set()

        for tech, patterns in TECH_SIGNATURES.items():
            for pattern in patterns:
                if re.search(pattern, html) or re.search(pattern, headers):
                    detected.add(tech)
                    break

        # Meta "generator" tag
        meta_generator = soup.find("meta", attrs={"name": "generator"})
        if meta_generator and meta_generator.get("content"):
            gen = meta_generator["content"].lower()
            for tech, patterns in TECH_SIGNATURES.items():
                if any(p.replace(r"\\", "") in gen for p in patterns):
                    detected.add(tech)

        # Cleanup overlaps
        if "WordPress" in detected:
            detected.discard("PHP")  # redundant
        if "Next.js" in detected and "React" in detected:
            detected.discard("React")  # Next.js implies React
        if "Vue.js" in detected and "Svelte" in detected:
            detected.discard("Svelte")  # avoid double frontend false positive

        return detected if detected else {"Unknown / Custom"}

    except requests.RequestException:
        return {"❌ Unreachable"}

# -------------------------------------
# 3️⃣ Main execution logic
# -------------------------------------
def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python detect_stack_v2.py https://example.com")
        print("  python detect_stack_v2.py urls.txt")
        sys.exit(1)

    arg = sys.argv[1]

    urls = []
    if arg.endswith(".txt"):
        with open(arg, "r") as f:
            urls = [line.strip() for line in f if line.strip()]
    else:
        urls = [arg]

    results = []

    for url in urls:
        if not url.startswith("http"):
            url = "https://" + url
        print(f"\n🔎 Checking: {url}")
        stack = detect_tech_stack(url)
        print(" → Detected:", ", ".join(stack))
        results.append({"URL": url, "Technologies": ", ".join(stack)})

    # Save results to CSV
    with open("tech_stack_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["URL", "Technologies"])
        writer.writeheader()
        writer.writerows(results)
    print("\n✅ Results saved to tech_stack_results.csv")

if __name__ == "__main__":
    main()
