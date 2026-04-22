import requests
import os
import re

# === CONFIG ===
urls = [
"https://www.shamrockroofer.com/experienced-roofer-in-little-rock-quality-workmanship-you-can-rely-on/",

]  # <--- Add your target URLs here

output_folder = "full_html_sources"  # Folder to store output files
os.makedirs(output_folder, exist_ok=True)

def sanitize_filename(url):
    """Convert URL to a safe filename for saving."""
    return re.sub(r'[^a-zA-Z0-9_-]', '_', url)

for url in urls:
    try:
        print(f"Fetching: {url}")
        response = requests.get(url, timeout=20)
        response.raise_for_status()

        full_html = response.text

        # Save full HTML to a .txt file
        filename = f"{sanitize_filename(url)}.txt"
        file_path = os.path.join(output_folder, filename)

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(full_html)

        print(f"✅ Saved: {file_path}\n")

    except Exception as e:
        print(f"❌ Error fetching {url}: {e}\n")
