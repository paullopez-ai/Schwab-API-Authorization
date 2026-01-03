"""
Schwab API Authentication Test

This script demonstrates the OAuth 2.0 authentication flow with the Charles Schwab API.
It handles the complete authentication process:
1. Generates an authorization URL
2. Exchanges the authorization code for access tokens
3. Saves tokens for future use
4. Tests the authentication by retrieving account information

Usage:
    python test_auth.py

Requirements:
    - .env file with APP_KEY and SECRET_KEY
    - Schwab developer account with approved app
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
# Set up logging to track authentication process and errors
logging.basicConfig(
    level=logging.INFO,  # INFO level provides useful feedback without too much detail
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================================================
# Environment Configuration
# ============================================================================
# Load API credentials from .env file
# The .env file should contain:
#   APP_KEY=your_app_key_here
#   SECRET_KEY=your_app_secret_here
load_dotenv()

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
    Handles OAuth 2.0 authentication and API requests.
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
        
        This URL is used to redirect the user to Schwab's authorization page.
        After the user authorizes, they'll be redirected back with an authorization code.
        
        Returns:
            str: The complete authorization URL
        """
        # Generate a random state token for CSRF protection
        # This helps ensure the authorization response is legitimate
        state = secrets.token_urlsafe(16)
        
        # Build OAuth 2.0 authorization parameters
        params = {
            'client_id': self.client_id,           # Your app's client ID
            'redirect_uri': REDIRECT_URI,          # Where to redirect after auth
            'response_type': 'code',               # Request authorization code
            'scope': 'api',                        # Request API access scope
            'state': state,                        # CSRF protection token
            'access_type': 'offline',              # Request refresh token
            'prompt': 'consent'                    # Force consent screen
        }
        
        # Construct the full authorization URL
        auth_url = f"{AUTH_URL}?{urlencode(params)}"
        return auth_url

    def exchange_code_for_tokens(self, auth_code):
        """
        Exchange the authorization code for access and refresh tokens.
        
        This is step 2 of the OAuth 2.0 flow. After the user authorizes,
        Schwab redirects with an authorization code. This method exchanges
        that code for tokens that can be used to make API calls.
        
        Args:
            auth_code (str): The authorization code from the callback URL,
                           or the full callback URL itself
        
        Returns:
            dict: Token response containing access_token, refresh_token, etc.
        
        Raises:
            requests.HTTPError: If the token exchange fails
        """
        # Handle both full callback URL and just the code
        # If user pastes the full URL, extract just the code parameter
        if '?' in auth_code:
            parsed = urlparse(auth_code)
            params = parse_qs(parsed.query)
            auth_code = params.get('code', [''])[0]
        
        # Clean up the code - remove any trailing parameters
        auth_code = auth_code.split('&')[0]
        # URL decode the authorization code
        auth_code = unquote(auth_code)
        
        # Prepare token exchange request data
        # OAuth 2.0 requires these parameters for authorization code grant
        data = {
            'grant_type': 'authorization_code',  # Specify OAuth grant type
            'code': auth_code,                    # The authorization code
            'redirect_uri': REDIRECT_URI          # Must match original redirect URI
        }
        
        # Use HTTP Basic Authentication with client credentials
        # This is required by Schwab's OAuth implementation
        from requests.auth import HTTPBasicAuth
        auth = HTTPBasicAuth(self.client_id, self.client_secret)
        
        # Set required headers for token endpoint
        headers = {
            'Accept': 'application/json',
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        
        # Make the token exchange request
        response = requests.post(TOKEN_URL, data=data, headers=headers, auth=auth)
        
        if response.ok:
            # Parse the token response
            tokens = response.json()
            # Save tokens to file for future use
            self._save_tokens(tokens)
            return tokens
        else:
            # Log and raise error if token exchange fails
            logger.error(f"Error exchanging code for tokens: {response.text}")
            response.raise_for_status()

    def _save_tokens(self, tokens):
        """
        Save OAuth tokens to a JSON file for future use.
        
        Tokens are saved so you don't need to re-authenticate every time.
        Access tokens typically expire after 30 days, at which point
        you'll need to re-authenticate or use the refresh token.
        
        Args:
            tokens (dict): Token response from Schwab API containing:
                         - access_token: Used for API calls
                         - refresh_token: Used to get new access tokens
                         - expires_in: Token expiration time
                         - token_type: Usually "Bearer"
        """
        with open('tokens.json', 'w') as f:
            json.dump(tokens, f, indent=2)  # Pretty print for readability
        logger.info("Tokens saved successfully")

    def get_account_numbers(self):
        """
        Retrieve account numbers and hashes from the Schwab API.
        
        This method tests the authentication by making an actual API call.
        It retrieves the list of account numbers associated with the
        authenticated user's account.
        
        Returns:
            requests.Response: The API response, or None if tokens are missing
        """
        try:
            # Load previously saved tokens
            with open('tokens.json', 'r') as f:
                tokens = json.load(f)
            
            # Prepare API request headers
            # OAuth 2.0 requires Bearer token authentication
            headers = {
                'Authorization': f"Bearer {tokens['access_token']}",
                'Accept': 'application/json'
            }
            
            # Make API call to get account numbers
            # This endpoint returns account numbers and their hash values
            response = requests.get(
                f"{API_BASE}/trader/v1/accounts/accountNumbers",
                headers=headers
            )
            return response
            
        except FileNotFoundError:
            logger.error("No tokens file found. Please authenticate first.")
            return None
        except Exception as e:
            logger.error(f"Error getting account numbers: {str(e)}")
            return None

# ============================================================================
# Main Execution
# ============================================================================
def main():
    """
    Main function that orchestrates the authentication flow.
    
    This function:
    1. Loads credentials from environment variables
    2. Generates an authorization URL
    3. Prompts user to authorize and get callback URL
    4. Exchanges authorization code for tokens
    5. Tests the authentication by retrieving account information
    """
    # Step 1: Load API credentials from .env file
    client_id = os.getenv('APP_KEY')
    client_secret = os.getenv('SECRET_KEY')
    
    # Validate that credentials are present
    if not client_id or not client_secret:
        print("Error: APP_KEY and SECRET_KEY must be set in .env file")
        print("Please create a .env file with your Schwab API credentials.")
        return
    
    # Step 2: Initialize the API client
    client = SchwabClient(client_id, client_secret)
    
    try:
        # Step 3: Generate and display the authorization URL
        # User needs to visit this URL in their browser
        auth_url = client.get_auth_url()
        print("\n🔗 Please visit this URL to authorize the application:")
        print(auth_url)
        
        # Step 4: Wait for user to authorize and get the callback URL
        # After authorization, Schwab redirects to the callback URL with a code
        print("\n📋 After authorizing, you will be redirected to a URL.")
        print("Please copy the ENTIRE URL and paste it here.")
        auth_code = input('Paste the full callback URL here: ')
        
        # Step 5: Exchange the authorization code for access tokens
        print("\n🔄 Exchanging authorization code for tokens...")
        tokens = client.exchange_code_for_tokens(auth_code)
        print("✅ Authorization successful! Tokens have been saved.")
        
        # Step 6: Test the authentication by making an API call
        # This verifies that the tokens work and the authentication was successful
        print("\n📊 Getting your account numbers...")
        response = client.get_account_numbers()
        
        if response and response.ok:
            # Success! Display the account information
            print("✅ Authentication test successful!")
            account_data = response.json()
            print("\n📋 Your Account Information:")
            print(json.dumps(account_data, indent=2))
        else:
            # Authentication failed - display error
            print("❌ Authentication test failed!")
            if response:
                print(f"Error: {response.status_code} - {response.text}")
        
    except Exception as e:
        # Handle any errors during the authentication process
        logger.error(f"Error during authorization: {str(e)}")
        return

# Entry point - run main() when script is executed directly
if __name__ == "__main__":
    main() 