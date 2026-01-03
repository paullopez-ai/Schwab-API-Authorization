"""
Schwab API Key Testing Script

This script helps you test and compare different Schwab API keys.
It's useful when you have separate apps for:
- Accounts and Trading API
- Market Data API

The script tests both sets of credentials to determine which one
works for accessing account information.

Usage:
    python test_both_keys.py

Note: This script prompts for credentials interactively (doesn't use .env file)
"""

import os
import json
import logging
import requests
import secrets
from dotenv import load_dotenv
from urllib.parse import urlencode, urlparse, parse_qs, unquote

# ============================================================================
# Logging Configuration
# ============================================================================
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================================================
# API Configuration Constants
# ============================================================================
# OAuth redirect URI - must match exactly what's configured in Schwab developer portal
REDIRECT_URI = "https://127.0.0.1"

# Schwab API endpoints
AUTH_URL = "https://api.schwabapi.com/v1/oauth/authorize"  # Authorization endpoint
TOKEN_URL = "https://api.schwabapi.com/v1/oauth/token"    # Token exchange endpoint
API_BASE = "https://api.schwabapi.com"                     # Base URL for API calls

# ============================================================================
# SchwabClient Class
# ============================================================================
class SchwabClient:
    """
    Client for interacting with the Schwab API.
    Same implementation as test_auth.py but without token saving.
    """
    
    def __init__(self, client_id, client_secret):
        """
        Initialize the Schwab API client.
        
        Args:
            client_id (str): Your Schwab App Key (Client ID)
            client_secret (str): Your Schwab App Secret (Client Secret)
        """
        self.client_id = client_id
        self.client_secret = client_secret
        
    def get_auth_url(self):
        """
        Generate the OAuth 2.0 authorization URL.
        
        Returns:
            str: The complete authorization URL
        """
        # Generate a random state token for CSRF protection
        state = secrets.token_urlsafe(16)
        
        # Build OAuth 2.0 authorization parameters
        params = {
            'client_id': self.client_id,
            'redirect_uri': REDIRECT_URI,
            'response_type': 'code',
            'scope': 'api',
            'state': state,
            'access_type': 'offline',
            'prompt': 'consent'
        }
        
        auth_url = f"{AUTH_URL}?{urlencode(params)}"
        return auth_url

    def exchange_code_for_tokens(self, auth_code):
        """
        Exchange the authorization code for access tokens.
        
        Args:
            auth_code (str): The authorization code from the callback URL
        
        Returns:
            dict: Token response containing access_token, etc.
        """
        # Extract code from full callback URL if needed
        if '?' in auth_code:
            parsed = urlparse(auth_code)
            params = parse_qs(parsed.query)
            auth_code = params.get('code', [''])[0]
        
        # Clean up the authorization code
        auth_code = auth_code.split('&')[0]
        auth_code = unquote(auth_code)
        
        # Prepare token exchange request
        data = {
            'grant_type': 'authorization_code',
            'code': auth_code,
            'redirect_uri': REDIRECT_URI
        }
        
        # Use HTTP Basic Authentication
        from requests.auth import HTTPBasicAuth
        auth = HTTPBasicAuth(self.client_id, self.client_secret)
        
        headers = {
            'Accept': 'application/json',
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        
        # Exchange code for tokens
        response = requests.post(TOKEN_URL, data=data, headers=headers, auth=auth)
        
        if response.ok:
            tokens = response.json()
            return tokens
        else:
            logger.error(f"Error exchanging code for tokens: {response.text}")
            response.raise_for_status()

    def test_account_endpoint(self, access_token):
        """
        Test the accounts endpoint with a given access token.
        
        This method makes an API call to verify that the token works
        and can access account information.
        
        Args:
            access_token (str): OAuth access token to test
        
        Returns:
            requests.Response: The API response
        """
        headers = {
            'Authorization': f"Bearer {access_token}",
            'Accept': 'application/json'
        }
        
        # Test the account numbers endpoint
        response = requests.get(
            f"{API_BASE}/trader/v1/accounts/accountNumbers",
            headers=headers
        )
        return response

# ============================================================================
# Main Execution
# ============================================================================
def main():
    """
    Main function that tests both Accounts and Market Data API keys.
    
    This function:
    1. Prompts for two sets of API credentials
    2. Tests each set independently
    3. Shows which key works for accessing account information
    """
    print("🔑 Testing both API keys for Schwab authentication")
    print("=" * 60)
    
    # Step 1: Get API credentials from user input
    # This script doesn't use .env file - prompts interactively instead
    print("\n📝 Please enter your API keys:")
    
    # Get Accounts API credentials
    # These are from an app with "Accounts and Trading Production" enabled
    accounts_key = input("Enter your ACCOUNTS API key: ").strip()
    accounts_secret = input("Enter your ACCOUNTS API secret: ").strip()
    
    # Get Market Data API credentials
    # These are from an app with "Market Data Production" enabled
    market_key = input("Enter your MARKET DATA API key: ").strip()
    market_secret = input("Enter your MARKET DATA API secret: ").strip()
    
    # Validate that all credentials were provided
    if not accounts_key or not accounts_secret or not market_key or not market_secret:
        print("❌ Error: All API keys and secrets are required")
        return
    
    # ========================================================================
    # Test Accounts API Key
    # ========================================================================
    print("\n🔍 Testing ACCOUNTS API key...")
    accounts_client = SchwabClient(accounts_key, accounts_secret)
    
    try:
        # Generate authorization URL for Accounts API
        auth_url = accounts_client.get_auth_url()
        print(f"\n🔗 Please visit this URL to authorize the ACCOUNTS API:")
        print(auth_url)
        
        # Get callback URL from user
        auth_code = input('\nPaste the callback URL here: ')
        
        # Exchange authorization code for tokens
        print("🔄 Exchanging code for tokens...")
        accounts_tokens = accounts_client.exchange_code_for_tokens(auth_code)
        print("✅ Accounts tokens obtained!")
        
        # Test the accounts endpoint with Accounts API token
        print("📊 Testing accounts endpoint...")
        accounts_response = accounts_client.test_account_endpoint(
            accounts_tokens['access_token']
        )
        
        if accounts_response.ok:
            print("✅ ACCOUNTS API key works!")
            print(f"Response: {accounts_response.json()}")
        else:
            print(f"❌ ACCOUNTS API key failed: {accounts_response.status_code}")
            print(f"Error: {accounts_response.text}")
            
    except Exception as e:
        print(f"❌ Error with ACCOUNTS API key: {str(e)}")
    
    # ========================================================================
    # Test Market Data API Key
    # ========================================================================
    print("\n🔍 Testing MARKET DATA API key...")
    market_client = SchwabClient(market_key, market_secret)
    
    try:
        # Generate authorization URL for Market Data API
        auth_url = market_client.get_auth_url()
        print(f"\n🔗 Please visit this URL to authorize the MARKET DATA API:")
        print(auth_url)
        
        # Get callback URL from user
        auth_code = input('\nPaste the callback URL here: ')
        
        # Exchange authorization code for tokens
        print("🔄 Exchanging code for tokens...")
        market_tokens = market_client.exchange_code_for_tokens(auth_code)
        print("✅ Market data tokens obtained!")
        
        # Test the accounts endpoint with Market Data API token
        # Note: Market Data API may not have access to accounts endpoint
        print("📊 Testing accounts endpoint with market data token...")
        market_response = market_client.test_account_endpoint(
            market_tokens['access_token']
        )
        
        if market_response.ok:
            print("✅ MARKET DATA API key works for accounts!")
            print(f"Response: {market_response.json()}")
        else:
            print(f"❌ MARKET DATA API key failed for accounts: {market_response.status_code}")
            print(f"Error: {market_response.text}")
            print("Note: This is expected - Market Data API may not have account access")
            
    except Exception as e:
        print(f"❌ Error with MARKET DATA API key: {str(e)}")
    
    # Summary
    print("\n" + "=" * 60)
    print("🏁 Testing complete!")

if __name__ == "__main__":
    main() 