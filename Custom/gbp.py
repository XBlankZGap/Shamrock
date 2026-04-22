import requests
from bs4 import BeautifulSoup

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
]

def check_gbp_map_embed(url):
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        html = response.text

        soup = BeautifulSoup(html, "html.parser")
        iframes = soup.find_all("iframe")
        gbp_maps = []

        for iframe in iframes:
            src = iframe.get("src", "")
            if "https://www.google.com/maps/embed?" in src:
                # Optional: detect if this is a business pin (contains 'pb=!1m18!...')
                gbp_maps.append(src)

        if gbp_maps:
            print(f"✅ Google Maps embed detected on {url}:")
            for map_url in gbp_maps:
                print(f"   {map_url}")
        else:
            print(f"⚠️ No Google Maps embed detected on {url}.")

    except Exception as e:
        print(f"❌ Error fetching {url}: {e}")

def main():
    for url in urls:
        check_gbp_map_embed(url)

if __name__ == "__main__":
    main()
