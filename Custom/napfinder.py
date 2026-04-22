import requests
from bs4 import BeautifulSoup
import json
import pandas as pd
import re

# -------- CONFIGURATION --------
urls = [
    "https://shamrockroofer.com",
    "https://www.shamrockroofer.com/location/clinton/",
"https://www.shamrockroofer.com/location/colorado-springs/",
"https://www.shamrockroofer.com/location/denver/",
"https://www.shamrockroofer.com/location/iowa/",
"https://www.shamrockroofer.com/location/fort-smith/",
"https://www.shamrockroofer.com/location/houston/",
"https://www.shamrockroofer.com/location/kansas-city/",
"https://www.shamrockroofer.com/location/st-louis/",
"https://www.shamrockroofer.com/location/lees-summit/",
"https://www.shamrockroofer.com/location/liberty/",
"https://www.shamrockroofer.com/location/lincoln-ne/",
"https://www.shamrockroofer.com/location/little-rock/",
"https://www.shamrockroofer.com/location/nw-arkansas/",
"https://www.shamrockroofer.com/location/oklahoma-city/",
"https://www.shamrockroofer.com/location/omaha/",
"https://www.shamrockroofer.com/location/sioux-falls/",
"https://www.shamrockroofer.com/location/springfield/",
"https://www.shamrockroofer.com/location/texoma/",
"https://www.shamrockroofer.com/location/tulsa/",
"https://www.shamrockroofer.com/location/wichita/"

    # Add more URLs here
]

results = []

for url in urls:
    print(f"Checking {url}...")
    try:
        response = requests.get(url, timeout=15, headers={'User-Agent': 'Mozilla/5.0'})
        soup = BeautifulSoup(response.text, "html.parser")

        # Find all JSON-LD scripts
        scripts = soup.find_all("script", type="application/ld+json")

        found = False
        for script in scripts:
            try:
                data = json.loads(script.string)

                # Sometimes JSON-LD contains lists
                if isinstance(data, list):
                    for item in data:
                        if isinstance(item, dict) and "@type" in item and item["@type"].lower() in ["localbusiness", "organization"]:
                            name = item.get("name", "")
                            phone = item.get("telephone", "")
                            address = ""

                            if "address" in item:
                                addr = item["address"]
                                if isinstance(addr, dict):
                                    address = ", ".join(filter(None, [
                                        addr.get("streetAddress", ""),
                                        addr.get("addressLocality", ""),
                                        addr.get("addressRegion", ""),
                                        addr.get("postalCode", ""),
                                        addr.get("addressCountry", "")
                                    ]))

                            results.append({
                                "URL": url,
                                "Business Name": name,
                                "Phone": phone,
                                "Address": address
                            })
                            found = True

                elif isinstance(data, dict) and "@type" in data and data["@type"].lower() in ["localbusiness", "organization"]:
                    name = data.get("name", "")
                    phone = data.get("telephone", "")
                    address = ""
                    if "address" in data:
                        addr = data["address"]
                        if isinstance(addr, dict):
                            address = ", ".join(filter(None, [
                                addr.get("streetAddress", ""),
                                addr.get("addressLocality", ""),
                                addr.get("addressRegion", ""),
                                addr.get("postalCode", ""),
                                addr.get("addressCountry", "")
                            ]))

                    results.append({
                        "URL": url,
                        "Business Name": name,
                        "Phone": phone,
                        "Address": address
                    })
                    found = True

            except Exception:
                continue

        if not found:
            results.append({"URL": url, "Business Name": "", "Phone": "", "Address": ""})

    except Exception as e:
        results.append({"URL": url, "Business Name": f"Error: {e}", "Phone": "", "Address": ""})

# -------- EXPORT TO EXCEL --------
df = pd.DataFrame(results)
df.to_excel("schema_localbusiness_data.xlsx", index=False)

print("\n✅ Extraction completed. Results saved to 'schema_localbusiness_data.xlsx'.")
