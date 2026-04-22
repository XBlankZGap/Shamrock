import os
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS
from geopy.geocoders import Nominatim
from piexif import dump, load, insert

SUPPORTED_EXIF_FORMATS = [".jpg", ".jpeg", ".tiff"]

def ensure_jpeg(image_path):
    """Convert unsupported formats (PNG, WEBP, HEIC, etc.) to JPEG"""
    ext = os.path.splitext(image_path)[1].lower()
    if ext in SUPPORTED_EXIF_FORMATS:
        return image_path  # already ok
    
    new_path = os.path.splitext(image_path)[0] + "_converted.jpg"
    try:
        with Image.open(image_path) as img:
            img = img.convert("RGB")
            img.save(new_path, "JPEG")
        print(f"🖼️ Converted '{image_path}' → '{new_path}' for EXIF compatibility.")
        return new_path
    except Exception as e:
        print(f"❌ Could not convert image ({image_path}): {e}")
        return None


def get_exif_data(image_path):
    """Extract EXIF data from image"""
    image = Image.open(image_path)
    exif_data = {}
    info = image._getexif()
    if info:
        for tag, value in info.items():
            tag_name = TAGS.get(tag, tag)
            if tag_name == "GPSInfo":
                gps_data = {}
                for t in value:
                    gps_tag = GPSTAGS.get(t, t)
                    gps_data[gps_tag] = value[t]
                exif_data["GPSInfo"] = gps_data
            else:
                exif_data[tag_name] = value
    return exif_data


def get_coordinates(exif_data):
    """Convert EXIF GPS data into latitude and longitude"""
    if "GPSInfo" not in exif_data:
        return None

    gps_info = exif_data["GPSInfo"]

    def convert_to_degrees(value):
        def to_float(val):
            try:
                return float(val[0]) / float(val[1])
            except TypeError:
                return float(val)
        d, m, s = value
        return to_float(d) + (to_float(m) / 60.0) + (to_float(s) / 3600.0)

    lat = convert_to_degrees(gps_info["GPSLatitude"])
    lon = convert_to_degrees(gps_info["GPSLongitude"])

    if gps_info["GPSLatitudeRef"] != "N":
        lat = -lat
    if gps_info["GPSLongitudeRef"] != "E":
        lon = -lon

    return lat, lon


def get_location_name(lat, lon):
    """Get readable location name from coordinates"""
    geolocator = Nominatim(user_agent="geo_checker")
    location = geolocator.reverse((lat, lon), language="en")
    return location.address if location else "Unknown location"


def add_geotag(image_path, lat, lon):
    """Add GPS coordinates to an image that has no geotag"""
    image_path = ensure_jpeg(image_path)
    if not image_path:
        print("❌ Skipping geotag: conversion failed.")
        return

    exif_dict = load(image_path)

    def to_deg(value, loc):
        if value < 0:
            value = -value
            loc_value = loc[1]
        else:
            loc_value = loc[0]
        deg = int(value)
        min_ = int((value - deg) * 60)
        sec = round((value - deg - min_ / 60) * 3600, 5)
        return ((deg, 1), (min_, 1), (int(sec * 100), 100)), loc_value

    lat_data, lat_ref = to_deg(lat, ["N", "S"])
    lon_data, lon_ref = to_deg(lon, ["E", "W"])

    gps_ifd = {
        1: lat_ref,
        2: lat_data,
        3: lon_ref,
        4: lon_data
    }

    exif_dict["GPS"] = gps_ifd
    exif_bytes = dump(exif_dict)
    insert(exif_bytes, image_path)
    print(f"✅ Added geotag ({lat}, {lon}) to image: {image_path}")


def main():
    image_path = input("Enter image file path: ").strip()
    if not os.path.exists(image_path):
        print("❌ File not found.")
        return

    # Ensure JPEG before any EXIF operations
    checked_path = ensure_jpeg(image_path)
    if not checked_path:
        return

    exif_data = get_exif_data(checked_path)
    coords = get_coordinates(exif_data)

    if coords:
        lat, lon = coords
        print(f"✅ Image is geotagged.\nLatitude: {lat}\nLongitude: {lon}")
        location = get_location_name(lat, lon)
        print(f"📍 Location: {location}")
    else:
        print("⚠️ Image is not geotagged.")
        add_option = input("Would you like to add GPS coordinates? (y/n): ").lower()
        if add_option == "y":
            lat = float(input("Enter latitude: "))
            lon = float(input("Enter longitude: "))
            add_geotag(image_path, lat, lon)
        else:
            print("❌ No geotag added.")


if __name__ == "__main__":
    main()
