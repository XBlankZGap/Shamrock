import requests
import pandas as pd
import time
import json
import warnings

# Suppress pandas warning about future use of the 'engine' parameter in to_excel
warnings.simplefilter(action='ignore', category=FutureWarning)

# --- CONFIGURATION ---
# 1. REPLACE with your actual Google PageSpeed Insights API key
API_KEY = "AIzaSyAg9ZBFhJmUtCmbW-VPkemhGqjNbXyxts8"

# 2. List of URLs to analyze
URLS_TO_TEST = [
"https://www.shamrockroofer.com/location/clinton/",  # Added slash
    "https://www.shamrockroofer.com/location/colorado-springs/", # Added slash
    "https://www.shamrockroofer.com/location/denver/", # Added slash
    "https://www.shamrockroofer.com/location/iowa/", # Added slash
    "https://www.shamrockroofer.com/location/fort-smith/", 
    # Add all your URLs here
]

# 3. Output Excel file name
OUTPUT_FILE = "Lighthouse_SEO_Report.xlsx"

# --- API ENDPOINT ---
PAGESPEED_API_URL = "https://www.googleapis.com/pagespeedinsights/v5/runPagespeed"

# --- MAIN FUNCTIONS ---

def get_lighthouse_data(url_list, api_key):
    """
    Fetches key Lighthouse metrics for a list of URLs using the PageSpeed Insights API.
    """
    all_results = []
    
    # Define the categories to request to minimize API response size
    categories = ['SEO', 'PERFORMANCE', 'BEST-PRACTICES', 'ACCESSIBILITY']

    print(f"Starting analysis for {len(url_list)} URLs...")

    for i, url in enumerate(url_list):
        print(f"\n--- Testing URL {i + 1}/{len(url_list)}: {url} ---")
        
        # Parameters for the API request
        params = {
            'url': url,
            'key': api_key,
            'strategy': 'desktop', 
            'category': categories
        }

        url_data = {'URL': url}
        
        try:
            response = requests.get(PAGESPEED_API_URL, params=params)
            response.raise_for_status() # Check for HTTP errors (4xx or 5xx)
            data = response.json()
            
            lighthouse_result = data.get('lighthouseResult', {})

            # 1. Extract main scores (0-100)
            scores = lighthouse_result.get('categories', {})
            url_data['SEO Score'] = scores.get('seo', {}).get('score', 0) * 100
            url_data['Performance Score'] = scores.get('performance', {}).get('score', 0) * 100
            url_data['Accessibility Score'] = scores.get('accessibility', {}).get('score', 0) * 100
            url_data['Best Practices Score'] = scores.get('best-practices', {}).get('score', 0) * 100
            
            # 2. Extract Core Web Vitals (CWV) from audits
            audits = lighthouse_result.get('audits', {})
            
            # Helper to safely extract displayValue for a metric
            def get_metric_value(audit_key):
                return audits.get(audit_key, {}).get('displayValue', 'N/A')

            url_data['Largest Contentful Paint (LCP)'] = get_metric_value('largest-contentful-paint')
            url_data['Cumulative Layout Shift (CLS)'] = get_metric_value('cumulative-layout-shift')
            url_data['First Contentful Paint (FCP)'] = get_metric_value('first-contentful-paint')
            url_data['Speed Index'] = get_metric_value('speed-index')
            
            # 3. Add configuration detail
            url_data['Device'] = lighthouse_result.get('configSettings', {}).get('formFactor', 'N/A').capitalize()
            
            all_results.append(url_data)

        except requests.exceptions.HTTPError as e:
            error_code = e.response.status_code
            print(f"Error fetching data for {url}: HTTP {error_code}. Skipping URL.")
            # Record the URL and the error
            error_data = {'URL': url, 'SEO Score': f'HTTP Error {error_code}', 'Performance Score': f'HTTP Error {error_code}'}
            all_results.append({**url_data, **error_data})
        except requests.exceptions.RequestException as e:
            print(f"Connection Error for {url}: {e}. Skipping URL.")
            error_data = {'URL': url, 'SEO Score': 'Connection Error', 'Performance Score': 'Connection Error'}
            all_results.append({**url_data, **error_data})
        except json.JSONDecodeError:
            print(f"Error decoding JSON response for {url}. Skipping URL.")
            error_data = {'URL': url, 'SEO Score': 'JSON Error', 'Performance Score': 'JSON Error'}
            all_results.append({**url_data, **error_data})
        except Exception as e:
            print(f"An unexpected error occurred for {url}: {e}. Skipping URL.")
            error_data = {'URL': url, 'SEO Score': 'Unknown Error', 'Performance Score': 'Unknown Error'}
            all_results.append({**url_data, **error_data})

        # Pause to respect API rate limits (1.5 seconds is safe for the default limit)
        time.sleep(1.5) 

    return all_results

def save_to_excel(data, filename):
    """Saves the list of dictionaries to an Excel file using pandas."""
    if not data:
        print("No data collected to save.")
        return

    try:
        df = pd.DataFrame(data)
        # Use openpyxl engine which is the default for .xlsx
        df.to_excel(filename, index=False, engine='openpyxl')
        print(f"\n✅ Success! Data saved to {filename}")
    except Exception as e:
        print(f"Error saving data to Excel: {e}")


# --- EXECUTION ---
if __name__ == "__main__":
    if API_KEY == "YOUR_PAGESPEED_INSIGHTS_API_KEY":
        print("❗ ERROR: Please replace 'YOUR_PAGESPEED_INSIGHTS_API_KEY' with your actual API key.")
    else:
        # Get the data
        all_metrics = get_lighthouse_data(URLS_TO_TEST, API_KEY)
        
        # Save the data to Excel
        save_to_excel(all_metrics, OUTPUT_FILE)