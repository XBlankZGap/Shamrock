import pandas as pd
from geopy.geocoders import Nominatim
import requests
import io

def get_address_from_coordinates(lat, lon, geolocator):
    try:
        location = geolocator.reverse((lat, lon), language='en', addressdetails=True)
        return location.address if location else "Address not found"
    except Exception as e:
        return f"Error: {e}"

def load_data(source):
    if source.startswith("http") and "docs.google.com" in source:
        # Convert Google Sheet URL to exportable CSV format
        if "/edit" in source:
            source = source.replace("/edit", "/export?format=csv")
        elif "pub" in source and "output=csv" not in source:
            source = source.split("/pub")[0] + "/export?format=csv"
        response = requests.get(source)
        if response.status_code != 200:
            raise Exception("Failed to fetch Google Sheet. Check URL or sharing permissions.")
        return pd.read_csv(io.StringIO(response.text))
    else:
        # Local Excel file
        return pd.read_excel(source)

def main():
    source = input("📄 Enter Excel file path or public Google Sheet URL: ").strip()
    print("⏳ Loading data...")
    
    df = load_data(source)
    if 'latitude' not in df.columns or 'longitude' not in df.columns:
        print("❌ The sheet must contain 'latitude' and 'longitude' columns.")
        return

    geolocator = Nominatim(user_agent="geo_batch_lookup")

    addresses = []
    for idx, row in df.iterrows():
        lat, lon = row['latitude'], row['longitude']
        print(f"📍 Processing row {idx + 1}: ({lat}, {lon})")
        address = get_address_from_coordinates(lat, lon, geolocator)
        addresses.append(address)

    df['address'] = addresses

    output_file = "coordinates_with_addresses.xlsx"
    df.to_excel(output_file, index=False)
    print(f"\n✅ Done! Addresses have been added and saved to: {output_file}")

if __name__ == "__main__":
    main()
