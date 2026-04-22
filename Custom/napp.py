from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
import pandas as pd
import json
import time

# ✅ List your URLs here
urls = [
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
    # Add more URLs as needed
]

def setup_driver():
    options = Options()
    options.add_argument("--headless")  # Run in background
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    driver = webdriver.Chrome(options=options)
    return driver

def extract_localbusiness_jsonld(soup):
    jsonld_data = []
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string)
            if isinstance(data, dict):
                data = [data]
            for item in data:
                if "@type" in item and "LocalBusiness" in item["@type"]:
                    jsonld_data.append(item)
        except (json.JSONDecodeError, TypeError):
            continue
    return jsonld_data

def extract_localbusiness_microdata(soup):
    businesses = []
    for item in soup.find_all(attrs={"itemscope": True}):
        item_type = item.get("itemtype", "")
        if "LocalBusiness" in item_type:
            props = {}
            for prop in item.find_all(attrs={"itemprop": True}):
                props[prop.get("itemprop")] = prop.get_text(strip=True)
            props["@type"] = "LocalBusiness"
            businesses.append(props)
    return businesses

def parse_localbusiness_fields(data):
    """Extract exact fields from JSON-LD or Microdata"""
    results = []
    for item in data:
        name = item.get("name", "")
        address = item.get("address", {})
        if isinstance(address, dict):
            street = address.get("streetAddress", "")
            city = address.get("addressLocality", "")
            state = address.get("addressRegion", "")
            postal_code = address.get("postalCode", "")
            country = address.get("addressCountry", "")
        else:
            street = city = state = postal_code = country = ""
        phone = item.get("telephone", "")
        email = item.get("email", "")
        website = item.get("url", "")
        results.append({
            "name": name,
            "street": street,
            "city": city,
            "state": state,
            "postal_code": postal_code,
            "country": country,
            "phone": phone,
            "email": email,
            "website": website
        })
    return results

def main():
    driver = setup_driver()
    all_results = []

    for url in urls:
        print(f"🔍 Processing: {url}")
        try:
            driver.get(url)
            time.sleep(3)  # Give page time to load JS
            html = driver.page_source
            soup = BeautifulSoup(html, "html.parser")

            # Extract JSON-LD and Microdata
            jsonld_data = extract_localbusiness_jsonld(soup)
            microdata_data = extract_localbusiness_microdata(soup)

            # Combine and parse exact fields
            parsed_results = parse_localbusiness_fields(jsonld_data + microdata_data)

            if not parsed_results:
                all_results.append({"url": url, "name": "", "street": "", "city": "",
                                    "state": "", "postal_code": "", "country": "",
                                    "phone": "", "email": "", "website": ""})
            else:
                for res in parsed_results:
                    res["url"] = url
                    all_results.append(res)

        except Exception as e:
            print(f"❌ Error processing {url}: {e}")
            all_results.append({"url": url, "name": "", "street": "", "city": "",
                                "state": "", "postal_code": "", "country": "",
                                "phone": "", "email": "", "website": ""})

    driver.quit()

    # Save results to Excel
    df = pd.DataFrame(all_results)
    df.to_excel("localbusiness_schema_full.xlsx", index=False)
    print("\n✅ Extraction complete! Saved to 'localbusiness_schema_full.xlsx'.")

if __name__ == "__main__":
    main()
