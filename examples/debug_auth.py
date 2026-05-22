"""Quick debug script to inspect auth response headers."""
import os

import httpx

url = "https://realtyleads.ai/api/my-leads/stats"
api_key = os.environ.get("REALTYLEADS_API_KEY")
if not api_key:
    raise SystemExit("Set REALTYLEADS_API_KEY before running this script.")

headers = {
    "X-Api-Key": api_key,
    "Accept": "application/json",
}

r = httpx.get(url, headers=headers, timeout=15)

print(f"Status: {r.status_code}")
print(f"WWW-Authenticate: {r.headers.get('WWW-Authenticate', 'none')}")
print(f"Set-Cookie: {r.headers.get('Set-Cookie', 'none')}")
print(f"Content-Type: {r.headers.get('Content-Type', 'none')}")
print(f"Content-Length: {r.headers.get('Content-Length', 'none')}")
print(f"Body: [{r.text}]")
