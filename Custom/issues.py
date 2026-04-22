import os
import json
import pandas as pd
from bs4 import BeautifulSoup

# === CONFIGURATION ===
FOLDER_PATH = r"C:\Users\chiso\Desktop\Shamrock\Custom\CITY PAGESPEED"
OUTPUT_SCORES_CSV = "page_scores_summary.csv"
OUTPUT_ISSUES_CSV = "issues_summary.csv"
OUTPUT_COMMON_CSV = "common_issues_summary.csv"

scores_data = []
issues_data = []

# === MAIN LOOP ===
for filename in os.listdir(FOLDER_PATH):
    if filename.endswith(".html"):
        file_path = os.path.join(FOLDER_PATH, filename)
        with open(file_path, "r", encoding="utf-8") as f:
            soup = BeautifulSoup(f, "html.parser")

        # Find JSON
        script_tag = soup.find("script", string=lambda t: t and "window.__LIGHTHOUSE_JSON__" in t)
        if not script_tag:
            continue

        json_text = script_tag.string.split("=", 1)[1].strip().rstrip(";")
        data = json.loads(json_text)

        title = data.get("finalDisplayedUrl", filename)

        # === CATEGORY SCORES ===
        categories = data.get("categories", {})
        score_dict = {"File": filename, "Page/Title": title}
        for cat in ["performance", "accessibility", "best-practices", "seo", "pwa"]:
            score = categories.get(cat, {}).get("score")
            if score is not None:
                score = round(score * 100, 1)
            else:
                score = "N/A"
            score_dict[cat.upper()] = score
        scores_data.append(score_dict)

        # === ISSUES ===
        audits = data.get("audits", {})
        for audit_id, audit_data in audits.items():
            issue_title = audit_data.get("title", "")
            description = audit_data.get("description", "")
            display_value = audit_data.get("displayValue", "")
            score = audit_data.get("score")

            if score is not None and score < 1:
                issues_data.append({
                    "File": filename,
                    "Page/Title": title,
                    "Issue": issue_title,
                    "Suggested Fix / Details": description,
                    "Estimated Saving / Value": display_value,
                    "Score": score
                })

# === SAVE RESULTS ===
scores_df = pd.DataFrame(scores_data)
issues_df = pd.DataFrame(issues_data)

scores_df.to_csv(OUTPUT_SCORES_CSV, index=False)
issues_df.to_csv(OUTPUT_ISSUES_CSV, index=False)

# === COMMON ISSUES SUMMARY ===
common_issues = (
    issues_df.groupby("Issue")
    .size()
    .reset_index(name="Occurrences")
    .sort_values(by="Occurrences", ascending=False)
)
common_issues.to_csv(OUTPUT_COMMON_CSV, index=False)

print("✅ Done!")
print(f"Scores saved to {OUTPUT_SCORES_CSV}")
print(f"Issues saved to {OUTPUT_ISSUES_CSV}")
print(f"Common issues saved to {OUTPUT_COMMON_CSV}")
