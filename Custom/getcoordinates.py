import csv
import time
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut

# List of addresses to geocode
addresses = [
    "4755 Town Center Drive, Colorado Springs CO",
    "1978 S Acoma St, Denver",
    "5600 S 14th St, Fort Smith AR",
    "3806 Center St, Deer Park TX",
    "7509 Douglas Ave, Urbandale IA",
    "1230 NE Windsor Dr, Lee's Summit MO",
    "1114 Southview Dr. Building E, Liberty NE",
    "2547 N. 33rd St., Lincoln NE",
    "3200 Shackleford Rd., Little Rock AR",
    "101 South Reid Street, Suite 307",
    "211 S Union Ave Suite J, Springfield MO",
    "1521 S Sam Rayburn Fwy, Sherman TX",
    "7116 S Mingo Rd., Tulsa OK"
]

# Initialize geocoder
geolocator = Nominatim(user_agent="coordinate_finder")

def get_coordinates(address):
    try:
        location = geolocator.geocode(address, timeout=10)
        if location:
            return location.latitude, location.longitude, location.address
        else:
            return None, None, "Not Found"
    except GeocoderTimedOut:
        time.sleep(2)
        return get_coordinates(address)

# Save results to CSV
with open("coordinates.csv", "w", newline="", encoding="utf-8") as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow(["Address", "Latitude", "Longitude", "Full Location Name"])

    for address in addresses:
        print(f"🔍 Processing: {address}")
        lat, lon, full = get_coordinates(address)
        writer.writerow([address, lat, lon, full])
        print(f"✅ {address} → {lat}, {lon}")
        time.sleep(1)  # avoid hitting rate limits

print("\n✅ Done! Results saved to 'coordinates.csv'")
