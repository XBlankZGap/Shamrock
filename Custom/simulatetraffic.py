import requests
import time
import random

# --- Configuration ---
GA4_MEASUREMENT_ID = "G-QWP8801TXC"
GA4_API_SECRET = "bOENPsSURgaZUuCxEKRUpQ"
BASE_URL = "https://vouched-wch4.onrender.com"
URLS_TO_VISIT = [
    "/",
    "/blog/find-winning-products-fast",
    "/blog/ai-tools-for-ecommerce",
    "/blog",
    "/analyze",
    "/login",
    "/signup",
    "/pricing",
    "/services",
    # Add any other paths you want to simulate visits to
]
NUM_VISITS_PER_URL = 5  # How many times each URL should be visited
MIN_DELAY_SECONDS = 1   # Minimum delay between requests (to avoid overwhelming server)
MAX_DELAY_SECONDS = 5   # Maximum delay between requests
COMMON_USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (Linux; Android 10; SM-G973F) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
]

def send_ga4_event(client_id, session_id, engagement_time_msec, path, user_agent):
    ga4_url = f"https://www.google-analytics.com/mp/collect?measurement_id={GA4_MEASUREMENT_ID}&api_secret={GA4_API_SECRET}"
    
    payload = {
        "client_id": client_id,
        "events": [
            {
                "name": "page_view",
                "params": {
                    "session_id": session_id,
                    "engagement_time_msec": engagement_time_msec,
                    "page_location": f"{BASE_URL}{path}",
                    "page_path": path,
                    "page_title": f"Simulated Page View: {path}",
                    "user_agent": user_agent
                }
            }
        ]
    }
    
    try:
        response = requests.post(ga4_url, json=payload, timeout=5)
        response.raise_for_status()
        print(f"  GA4 event sent for {path} (Status: {response.status_code})")
    except requests.exceptions.RequestException as e:
        print(f"  Failed to send GA4 event for {path}: {e}")


# --- Simulation Logic ---
print(f"Starting traffic simulation to {BASE_URL}...\n")
total_requests = 0
successful_requests = 0
failed_requests = 0

# Generate a unique client ID and session ID for each simulation run
simulation_client_id = str(random.randint(1000000000, 9999999999))
simulation_session_id = str(int(time.time()))

for _ in range(NUM_VISITS_PER_URL):
    for path in URLS_TO_VISIT:
        url = f"{BASE_URL}{path}"
        user_agent_choice = random.choice(COMMON_USER_AGENTS)
        headers = {
            "User-Agent": user_agent_choice,
            "Referer": BASE_URL # Simulate coming from the homepage or directly
        }

        try:
            print(f"Visiting: {url} with User-Agent: {headers['User-Agent'][:50]}...")
            response = requests.get(url, headers=headers, timeout=10) # 10-second timeout
            response.raise_for_status() # Raise an exception for HTTP errors (4xx or 5xx)
            print(f"  Status: {response.status_code} - OK")
            successful_requests += 1
            
            # Send GA4 page_view event
            send_ga4_event(
                client_id=simulation_client_id,
                session_id=simulation_session_id,
                engagement_time_msec=random.randint(1000, 5000), # Simulate 1-5 seconds engagement
                path=path,
                user_agent=user_agent_choice
            )

        except requests.exceptions.HTTPError as errh:
            print(f"  HTTP Error: {errh}")
            failed_requests += 1
        except requests.exceptions.ConnectionError as errc:
            print(f"  Connection Error: {errc}")
            failed_requests += 1
        except requests.exceptions.Timeout as errt:
            print(f"  Timeout Error: {errt}")
            failed_requests += 1
        except requests.exceptions.RequestException as err:
            print(f"  An unexpected error occurred: {err}")
            failed_requests += 1
        
        total_requests += 1
        
        # Add a random delay before the next request
        delay = random.uniform(MIN_DELAY_SECONDS, MAX_DELAY_SECONDS)
        time.sleep(delay)

print("\n--- Simulation Complete ---")
print(f"Total Requests: {total_requests}")
print(f"Successful: {successful_requests}")
print(f"Failed: {failed_requests}")
print("\nRemember: This simulates general web traffic, not Google Search Console performance data, but now includes GA4 Measurement Protocol events.")