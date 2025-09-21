import os
import json
import argparse
from typing import List

import requests
from dotenv import load_dotenv

# --- 1. Load Configuration ---
# Load variables from the .env file into the environment
load_dotenv()

# Get the backend URL and API key from the environment variables
BACKEND_URL = os.getenv("BACKEND_URL")
BACKEND_API_KEY = os.getenv("BACKEND_API_KEY")

# Check if the required configuration is present
if not BACKEND_URL:
    raise ValueError("BACKEND_URL is not set in the .env file. Please add it.")

# --- 2. Prepare Request Headers ---
# Set the base headers for all requests
HEADERS = {
    "Content-Type": "application/json"
}
# If an API key is provided, add it to the headers for authorization
if BACKEND_API_KEY:
    HEADERS["Authorization"] = f"Bearer {BACKEND_API_KEY}"


def post_jobs(jobs: List[dict]) -> None:
    """Sends a chunk of jobs to the backend API."""
    url = f"{BACKEND_URL}/match_jobs"
    payload = {"jobs": jobs}
    
    print(f"🚚 Sending a chunk of {len(jobs)} jobs to {url}...")
    
    try:
        # Send the POST request with a 30-second timeout
        r = requests.post(url, headers=HEADERS, json=payload, timeout=30)
        
        # Raise an exception if the server responded with an error (4xx or 5xx)
        r.raise_for_status()
        
        print(f"✅ Success! Server responded with status: {r.status_code}")
        print(r.json())
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to post jobs. Error: {e}")
        # Try to print the server's response text if available
        if hasattr(e, 'response') and e.response is not None:
            print(f"    Server response ({e.response.status_code}): {e.response.text}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Load a processed jobs file and send it to the backend.")
    parser.add_argument("--file", default="jobs_processed.json", help="Path to the processed jobs JSON file")
    args = parser.parse_args()

    try:
        with open(args.file, "r", encoding="utf-8") as f:
            jobs = json.load(f)
    except FileNotFoundError:
        print(f"Error: Could not find the file '{args.file}'. Please run the processor first.")
        exit(1) # Exit the script if the file doesn't exist

    print(f"Loaded {len(jobs)} jobs from '{args.file}'.")

    # Chunk large lists to avoid sending giant payloads to the server
    CHUNK_SIZE = 20
    for i in range(0, len(jobs), CHUNK_SIZE):
        chunk = jobs[i:i+CHUNK_SIZE]
        post_jobs(chunk)

    print("\n✨ All jobs have been sent.")