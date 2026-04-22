import requests
import extruct
from w3lib.html import get_base_url
import pandas as pd

# Full list of Shamrock Roofer location URLs
locations = {
    "Clinton": "https://www.shamrockroofer.com/location/clinton/",
    "Delta": "https://www.deltaservices.com/commercial-roof-repair/",
}

# Safe flatten function to handle dicts, lists, and None
def flatten_json(y, parent_key=''):
    items = []
    if isinstance(y, dict):
        for k, v in y.items():
            new_key = f"{parent_key}.{k}" if parent_key else k
            items.extend(flatten_json(v, new_key))
    elif isinstance(y, list):
        for i, v in enumerate(y):
            items.extend(flatten_json(v, f"{parent_key}[{i}]"))
    elif y is not None:
        items.append((parent_key, y))
    return items

# Start Excel writer
with pd.ExcelWriter("ShamrockLocations_SchemaType.xlsx", engine="openpyxl") as writer:
    master_rows = []

    for name, url in locations.items():
        try:
            r = requests.get(url, timeout=10)
            r.raise_for_status()
            base_url = get_base_url(r.text, url)
            data = extruct.extract(r.text, base_url=base_url, syntaxes=['json-ld'])

            if data['json-ld']:
                all_rows = []
                for i, block in enumerate(data['json-ld']):
                    schema_type = block.get('@type', f"Schema_{i+1}")
                    kv_pairs = flatten_json(block)
                    for k, v in kv_pairs:
                        row = {"SchemaType": schema_type, "Key": k, "Value": v, "Location": name}
                        all_rows.append(row)
                        master_rows.append(row)
                df = pd.DataFrame(all_rows)
            else:
                df = pd.DataFrame([{"SchemaType": "None", "Key": "Message", "Value": "No structured data found", "Location": name}])
                master_rows.append({"SchemaType": "None", "Key": "Message", "Value": "No structured data found", "Location": name})

            # Only save non-empty DataFrames
            if not df.empty:
                sheet_name = name[:31]  # Excel sheet name limit
                df.to_excel(writer, sheet_name=sheet_name, index=False)
                print(f"✅ Saved sheet for {name}")
            else:
                print(f"❌ No data to save for {name}")

        except requests.exceptions.RequestException as e:
            print(f"❌ Error fetching {url}: {e}")
            df = pd.DataFrame([{"SchemaType": "Error", "Key": "Message", "Value": f"Error fetching: {e}", "Location": name}])
            df.to_excel(writer, sheet_name=name[:31], index=False)
            master_rows.append({"SchemaType": "Error", "Key": "Message", "Value": f"Error fetching: {e}", "Location": name})

    # Save master sheet with all rows
    if master_rows:
        df_master = pd.DataFrame(master_rows)
        df_master.to_excel(writer, sheet_name="Master", index=False)
        print("✅ Master sheet saved")
