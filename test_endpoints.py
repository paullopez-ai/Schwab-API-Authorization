"""
Schwab API Endpoint Testing Script

This script tests various API endpoint paths to discover which ones work.
It's useful for troubleshooting endpoint access issues or discovering
the correct endpoint format.

Prerequisites:
    - Must have run test_auth.py first to generate tokens.json
    - tokens.json must contain a valid access_token

Usage:
    python test_endpoints.py
"""

import os
import json
import requests
from dotenv import load_dotenv

# Load environment variables (though this script doesn't use them)
load_dotenv()

# ============================================================================
# Endpoint Testing Function
# ============================================================================
def test_endpoints():
    """
    Test different API endpoint variations to find which ones work.
    
    This function tries multiple endpoint path formats because the Schwab API
    documentation can be unclear about the exact path structure. It tests
    each endpoint until it finds one that works, then stops.
    """
    # Step 1: Load existing authentication tokens
    # These tokens were created by running test_auth.py
    try:
        with open('tokens.json', 'r') as f:
            tokens = json.load(f)
        access_token = tokens['access_token']
        print("✅ Found existing tokens")
    except FileNotFoundError:
        print("❌ No tokens found. Please run authentication first.")
        print("   Run: python test_auth.py")
        return
    
    # Step 2: Define endpoint variations to test
    # Different API versions and path structures that might work
    endpoints = [
        "/trader/v1/accounts/accountNumbers",      # Most common format
        "/trader/v1/accounts",                      # Alternative endpoint
        "/v1/trader/v1/accounts/accountNumbers",   # With /v1 prefix
        "/v1/trader/v1/accounts",                  # Alternative with /v1
        "/accounts/accountNumbers",                 # Simplified path
        "/accounts"                                 # Most simplified
    ]
    
    # Step 3: Prepare request headers
    # OAuth 2.0 requires Bearer token authentication
    headers = {
        'Authorization': f"Bearer {access_token}",
        'Accept': 'application/json'
    }
    
    # Base URL for all API calls
    base_url = "https://api.schwabapi.com"
    
    # Step 4: Test each endpoint
    print(f"\n🔍 Testing {len(endpoints)} different endpoints...")
    print("=" * 60)
    
    for endpoint in endpoints:
        # Construct full URL
        url = f"{base_url}{endpoint}"
        print(f"\n📡 Testing: {endpoint}")
        
        try:
            # Make GET request to the endpoint
            response = requests.get(url, headers=headers)
            print(f"Status: {response.status_code}")
            
            if response.ok:
                # Success! This endpoint works
                print("✅ SUCCESS!")
                print(f"Response: {response.json()}")
                print(f"\n✅ Working endpoint: {endpoint}")
                break  # Stop testing once we find a working endpoint
            else:
                # Endpoint exists but returned an error
                print(f"❌ Failed: {response.text}")
                
        except Exception as e:
            # Network or parsing error
            print(f"❌ Error: {str(e)}")
    
    print("\n" + "=" * 60)
    print("💡 Tip: Use the working endpoint format in your own code")

# ============================================================================
# Main Execution
# ============================================================================
if __name__ == "__main__":
    test_endpoints() 