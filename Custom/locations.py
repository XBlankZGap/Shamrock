import requests

location_pages = {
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
    "Wichita": "https://www.shamrockroofer.com/location/wichita/",
}

print("🔍 Checking existence of major location pages...\n")

for name, url in location_pages.items():
    try:
        r = requests.get(url, timeout=10)
        if r.status_code == 200:
            print(f"✅ {name} ({url}) — OK")
        elif 300 <= r.status_code < 400:
            print(f"➡️ {name} ({url}) — Redirect ({r.status_code}) → {r.headers.get('Location')}")
        else:
            print(f"❌ {name} ({url}) — ERROR ({r.status_code})")
    except Exception as e:
        print(f"⚠️ {name} ({url}) — Request failed ({e})")
