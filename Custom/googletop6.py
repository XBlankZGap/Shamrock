import requests
import pandas as pd
import time
from urllib.parse import urlparse
from collections import Counter

# 🔹 Your Google API credentials
API_KEY = "AIzaSyA9Ype_55xd2wuHMyCrjxIjqNYnEyzg6qs"  # Replace with your actual Google API key
CSE_ID = "87631c84a77d34f58" # Replace with your Custom Search Engine ID

# 🔹 Keywords to search
keywords = [
   storm damage roof repair
asphalt shingle roof cost
roof replacement company near me
roof price estimate online
how much does a new roof cost

]

# 🔹 Exclusion list — non-company or community sites
EXCLUDED_DOMAINS = [
    "reddit", "quora", "stackexchange", "stackoverflow", "facebook",
    "twitter", "linkedin", "youtube", "pinterest", "instagram",
    "forum", "community", "wikipedia"
]

# 🔹 Extract domain from URL
def extract_domain(url):
    try:
        parsed = urlparse(url)
        domain = parsed.netloc.replace("www.", "")
        return domain
    except:
        return None

# 🔹 Perform Google Custom Search
def google_search(query, api_key, cse_id, num_results=6):
    results = []
    fetched = 0
    start = 1

    while fetched < num_results:
        url = (
            f"https://www.googleapis.com/customsearch/v1?"
            f"q={query}&key={api_key}&cx={cse_id}&start={start}"
        )
        response = requests.get(url)
        data = response.json()
        items = data.get("items", [])

        for item in items:
            link = item.get("link", "")
            title = item.get("title", "").strip()
            domain = extract_domain(link)

            if not link or not title or not domain:
                continue

            # Skip forums and social platforms
            if any(ex in link.lower() for ex in EXCLUDED_DOMAINS):
                continue

            results.append({
                "Keyword": query,
                "Title": title,
                "URL": link,
                "Domain": domain
            })
            fetched += 1

            if fetched >= num_results:
                break

        if "nextPage" not in data.get("queries", {}):
            break

        start += 10
        time.sleep(1)

    return results

# 🔹 Main execution
summary_data = []
all_urls_data = []
domain_counter = Counter()

for keyword in keywords:
    print(f"🔍 Searching for: {keyword}")
    urls = google_search(keyword, API_KEY, CSE_ID, num_results=6)

    # Add to summary (one row with Top 6)
    row = {"Keyword": keyword}
    for i, item in enumerate(urls):
        row[f"Top {i+1} Title"] = item["Title"]
        row[f"Top {i+1} URL"] = item["URL"]
    summary_data.append(row)

    # Add to all URLs + domain counter
    for item in urls:
        all_urls_data.append(item)
        domain_counter[item["Domain"]] += 1

# 🔹 Create DataFrames
df_summary = pd.DataFrame(summary_data)
df_all = pd.DataFrame(all_urls_data)
df_domain = pd.DataFrame(domain_counter.items(), columns=["Domain", "Count"]).sort_values("Count", ascending=False)

# 🔹 Write to Excel with 3 sheets
output_file = "google_search_company_results.xlsx"
with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
    df_summary.to_excel(writer, index=False, sheet_name="Summary_Top6")
    df_all.to_excel(writer, index=False, sheet_name="All_URLs")
    df_domain.to_excel(writer, index=False, sheet_name="Domain_Summary")

print(f"\n✅ Search completed successfully.")
print(f"📊 Results saved to '{output_file}' with 3 sheets:\n- Summary_Top6\n- All_URLs\n- Domain_Summary")
