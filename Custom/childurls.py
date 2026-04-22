import requests
from bs4 import BeautifulSoup
import pandas as pd
import re

# === CONFIG ===
urls = [
    "https://www.shamrockroofer.com/blog/arkansas-roofing-blog/",
    "https://www.shamrockroofer.com/blog/houston/",
    "https://www.shamrockroofer.com/blog/overland-park-kansas/",
    "https://www.shamrockroofer.com/blog/uncategorized/",
    "https://www.shamrockroofer.com/blog/omaha-roofing/",
    "https://www.shamrockroofer.com/blog/denver-roofing/",
    "https://www.shamrockroofer.com/blog/ne-texas/",
    "https://www.shamrockroofer.com/blog/colorado-springs/",
    "https://www.shamrockroofer.com/blog/lincoln-roofing-blog/",
    "https://www.shamrockroofer.com/blog/clinton/",
    "https://www.shamrockroofer.com/blog/bentonville/",
    "https://www.shamrockroofer.com/blog/sherman-texas-roofers/",
    "https://www.shamrockroofer.com/blog/kansas-city-roofing/",
    "https://www.shamrockroofer.com/blog/liberty/",
    "https://www.shamrockroofer.com/blog/wichita/",
    "https://www.shamrockroofer.com/blog/oklahoma-city/",
    "https://www.shamrockroofer.com/blog/little-rock/",
    "https://www.shamrockroofer.com/blog/sioux-falls-roofing/",
    "https://www.shamrockroofer.com/blog/denison-texas-roofing/",
    "https://www.shamrockroofer.com/blog/fayetteville-ar/",
    "https://www.shamrockroofer.com/blog/st-louis-roofing-blog/",
    "https://www.shamrockroofer.com/blog/texoma/",
    "https://www.shamrockroofer.com/blog/roofing-in-lees-summit/",
    "https://www.shamrockroofer.com/blog/springfield/",
    "https://www.shamrockroofer.com/blog/roofing-in-plano/",
    "https://www.shamrockroofer.com/blog/fort-smith/",
    "https://www.shamrockroofer.com/blog/roofing-centennial/",
    "https://www.shamrockroofer.com/blog/roofing-in-tulsa/",
    "https://www.shamrockroofer.com/blog/des-moines/"
]

output_rows = []
pattern = re.compile(r"^https://www\.shamrockroofer\.com/blog/.+/.+$")  # only child blog links

# === SCRAPER ===
for parent_url in urls:
    print(f"🔍 Scanning {parent_url}")
    try:
        r = requests.get(parent_url, timeout=15, headers={'User-Agent': 'Mozilla/5.0'})
        if r.status_code != 200:
            print(f"❌ Failed ({r.status_code})")
            continue

        soup = BeautifulSoup(r.text, "html.parser")

        for a in soup.find_all("a", href=True):
            href = a["href"].strip()
            # match blog sublinks, skip same-page anchors
            if pattern.match(href) and href != parent_url:
                output_rows.append({
                    "Parent URL": parent_url,
                    "Child URL": href
                })

    except Exception as e:
        print(f"⚠️ Error with {parent_url}: {e}")

# === SAVE TO CSV ===
if output_rows:
    df = pd.DataFrame(output_rows)
    df.drop_duplicates(inplace=True)
    df.to_csv("child_urls.csv", index=False)
    print("\n✅ Done! Results saved to 'child_urls.csv'")
else:
    print("\n⚠️ No child URLs found. Check if links are dynamically loaded with JavaScript.")
