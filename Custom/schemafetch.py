import requests
from bs4 import BeautifulSoup
import json
import pandas as pd

def extract_schemas_from_url(url):
    """Extract JSON-LD structured data schemas from a single URL."""
    schemas = []
    schema_types_found = set()
    property_count = 0

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        # Find all JSON-LD scripts
        scripts = soup.find_all("script", {"type": "application/ld+json"})
        for script in scripts:
            try:
                data = json.loads(script.string)
                items = []
                if isinstance(data, dict):
                    items = data.get("@graph", [data])
                elif isinstance(data, list):
                    items = data

                for item in items:
                    schema_type = item.get("@type", "Unknown")
                    schema_types_found.add(schema_type)
                    for key, value in item.items():
                        if key != "@type":
                            property_count += 1
                            schemas.append({
                                "URL": url,
                                "Schema Type": schema_type,
                                "Property": key,
                                "Value": str(value)
                            })
            except Exception as e:
                print(f"⚠️ JSON parse error on {url}: {e}")
    except Exception as e:
        print(f"❌ Failed to crawl {url}: {e}")

    # Add totals for this URL
    for entry in schemas:
        entry["Total Schema Types"] = len(schema_types_found)
        entry["Total Properties"] = property_count

    return schemas


# -------- MAIN EXECUTION --------
urls = [
    "https://www.pzcussons.com/",
"https://www.lafarge.com.ng/",
"https://terragongroup.com/",
"https://www.ubagroup.com/",
"https://www.seplatenergy.com/our-company/",
"https://moniepoint.com/ng/business"
# Add more URLs here
]

all_data = []

for url in urls:
    print(f"🔍 Crawling: {url}")
    all_data.extend(extract_schemas_from_url(url))

# Convert to DataFrame and export to Excel
if all_data:
    df = pd.DataFrame(all_data)
    output_file = "structured_data_summary.xlsx"
    df.to_excel(output_file, index=False)
    print(f"\n✅ Extraction complete! Saved to: {output_file}")
else:
    print("No structured data found.")
