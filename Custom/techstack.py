import requests
from bs4 import BeautifulSoup

# The URL provided by the user for analysis
TARGET_URL = "https://www.shamrockroofer.com"

# Dictionary of technology signatures to look for (fingerprinting)
TECH_SIGNATURES = {
    "WordPress": [
        "wp-content",
        "wp-includes",
        "generator' content='WordPress",
        "wps-analytics"
    ],
    "Joomla": [
        "/media/system/",
        "generator' content='Joomla!"
    ],
    "Drupal": [
        "sites/all/modules/drupal",
        "Drupal.settings",
        "generator' content='Drupal"
    ],
    "Tailwind CSS (via CDN)": [
        "https://cdn.tailwindcss.com"
    ],
    "jQuery": [
        "jquery.js",
        "jquery.min.js"
    ],
    "Wix": [
        "wix-statics",
        "wixpress"
    ],
    "Shopify": [
        "cdn.shopify.com",
        "Shopify.shop"
    ]
}

def analyze_website_tech(url):
    """
    Fetches the given URL and analyzes its HTTP headers and HTML source 
    for common technology footprints.
    """
    print(f"-> Analyzing: {url}")
    found_tech = set()
    
    # 1. Fetch the website content
    try:
        # Use a common user-agent and set a timeout
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status() # Raise an exception for bad status codes (4xx or 5xx)
    except requests.exceptions.RequestException as e:
        print(f"\n[ERROR] Could not connect to the site: {e}")
        return list(found_tech)
    
    # 2. Analyze HTTP Headers
    print("\n--- Analyzing HTTP Headers ---")
    
    # Check common headers that reveal server or framework
    if 'Server' in response.headers:
        server = response.headers['Server']
        print(f"Header: Server -> {server}")
        if 'cloudflare' in server.lower():
            found_tech.add("Cloudflare (CDN/Security)")
        elif 'nginx' in server.lower():
            found_tech.add("Nginx (Web Server)")
        elif 'apache' in server.lower():
            found_tech.add("Apache (Web Server)")

    if 'X-Powered-By' in response.headers:
        powered_by = response.headers['X-Powered-By']
        print(f"Header: X-Powered-By -> {powered_by}")
        if 'php' in powered_by.lower():
            found_tech.add("PHP (Scripting Language)")
        elif 'asp.net' in powered_by.lower():
            found_tech.add("ASP.NET (Framework)")

    if 'Set-Cookie' in response.headers:
        if 'wordpress' in response.headers['Set-Cookie'].lower():
             found_tech.add("WordPress (Cookie Signature)")

    # 3. Analyze HTML Source Code
    print("\n--- Scanning HTML Source ---")
    
    # Convert content to a string for easy searching
    html_content = response.text
    
    # Use BeautifulSoup to get generator meta tag
    soup = BeautifulSoup(html_content, 'html.parser')
    generator_tag = soup.find('meta', {'name': 'generator'})
    if generator_tag and 'content' in generator_tag.attrs:
        generator = generator_tag['content']
        print(f"Meta Tag: Generator -> {generator}")
        if 'wordpress' in generator.lower():
            found_tech.add("WordPress (Generator Tag)")

    # Scan the full source content for deep signatures
    for tech, signatures in TECH_SIGNATURES.items():
        for sig in signatures:
            if sig.lower() in html_content.lower():
                found_tech.add(f"{tech} (Source Code Match: '{sig}')")
                break # Move to the next technology once a match is found
    
    return sorted(list(found_tech))

if __name__ == "__main__":
    
    print("=========================================")
    print("       Website Technology Detector       ")
    print("=========================================")
    
    results = analyze_website_tech(TARGET_URL)
    
    print("\n=========================================")
    print(f"  Analysis Results for {TARGET_URL}  ")
    print("=========================================")
    
    if results:
        print("Found Technologies:")
        for result in results:
            print(f"- {result}")
    else:
        print("No specific technologies were clearly identified from the common footprints.")
        
    print("=========================================")
