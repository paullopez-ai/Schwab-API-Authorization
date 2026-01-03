# Schwab API Demo

A simple Python demo project for testing and authenticating with the Charles Schwab Trader API. This project demonstrates the OAuth 2.0 authentication flow and basic API interactions without requiring any third-party packages beyond standard Python libraries.

## Table of Contents

- [Overview](#overview)
- [Prerequisites](#prerequisites)
- [Schwab Developer Account Setup](#schwab-developer-account-setup)
- [Project Setup](#project-setup)
- [Understanding the Code](#understanding-the-code)
- [Usage](#usage)
- [Authentication Flow](#authentication-flow)
- [Troubleshooting](#troubleshooting)

## Overview

This project contains three test scripts that demonstrate how to:
- Authenticate with the Schwab API using OAuth 2.0
- Test different API keys (Accounts vs Market Data)
- Test various API endpoints
- Retrieve account information

## Prerequisites

- Python 3.7 or higher
- A Charles Schwab brokerage account
- Access to the [Schwab Developer Portal](https://beta-developer.schwab.com/)

## Schwab Developer Account Setup

### Step 1: Create a Schwab Developer Account

1. Visit [https://beta-developer.schwab.com/](https://beta-developer.schwab.com/)
2. Sign in with your Schwab account credentials
3. If you don't have a Schwab account, you'll need to create one first

### Step 2: Create a New Application

1. Navigate to **"My Apps"** in the developer portal
2. Click **"Create a New App"** or **"Add New App"**
3. Fill in the application details:
   - **App Name**: Choose any name (e.g., "My API Test App")
   - **App Description**: Optional description
   - **Callback URL**: **`https://127.0.0.1`** (This is critical - must match exactly)
   - **OAuth Scopes**: Select **"api"** (this enables full API access)

### Step 3: Select API Products

You'll need to enable at least one API product. For full functionality, enable both:

- **Accounts and Trading Production** - Required for account information, orders, and trading
- **Market Data Production** - Required for quotes, market data, and market hours

**Recommendation:** Create **separate apps** for different API products:
- **App 1**: Enable only "Accounts and Trading Production" - Use this for accessing your personal account information, balances, positions, and placing orders
- **App 2**: Enable only "Market Data Production" - Use this for market data, quotes, and market hours

**Benefits of separate API keys:**
- **Better security**: Limit access scope - market data keys don't need account access
- **Easier management**: Different keys for different purposes makes it easier to track usage
- **Flexibility**: You can share market data keys without exposing account access
- **Compliance**: Follows principle of least privilege - only grant necessary permissions

**Important Notes:**
- Your app status must be **"Ready for use"** (not "Approved - Pending")
- It may take some time for your app to be approved and activated
- You can create separate apps for different API products, or one app with both enabled (though separate is recommended)

### Step 4: Get Your API Credentials

Once your app is approved and shows "Ready for use":

1. Click on your app in the developer portal
2. You'll see two important values:
   - **App Key** (also called Client ID) - This is your `APP_KEY`
   - **App Secret** (also called Client Secret) - This is your `SECRET_KEY`
3. Copy both values - you'll need them for the `.env` file

### Step 5: Enable Thinkorswim (TOS)

For trading and order functionality:
1. Log into your Schwab account
2. Enable Thinkorswim (TOS) access
3. This is required for placing orders and some account operations

## Project Setup

### Step 1: Install Dependencies

**Recommended method (using requirements.txt):**
```bash
pip install -r requirements.txt
```

Or if using Python 3 specifically:
```bash
pip3 install -r requirements.txt
```

**Alternative method (install individually):**
```bash
pip install requests python-dotenv
```

### Step 2: Configure Environment Variables

1. Create a `.env` file in the project root directory
2. Add your Schwab API credentials:

```env
APP_KEY=your_app_key_here
SECRET_KEY=your_app_secret_here
```

**Important:**
- Replace `your_app_key_here` with your actual App Key from the developer portal
- Replace `your_app_secret_here` with your actual App Secret
- Do NOT include quotes around the values
- Do NOT include spaces around the `=` sign
- The `.env` file should never be committed to version control

### Step 3: Verify Setup

Check that your project structure looks like this:
```
Schwab-API-Python/
├── .env                    # Your API credentials (create this)
├── test_auth.py           # Main authentication test
├── test_both_keys.py      # Test multiple API keys
├── test_endpoints.py      # Test API endpoints
├── README.md              # This file
└── schwab-api-short.md    # API endpoint reference
```

## Understanding the Code

### `test_auth.py` - Main Authentication Test

This is the primary script for testing Schwab API authentication.

**What it does:**
1. Loads your API credentials from the `.env` file
2. Generates an OAuth authorization URL
3. Prompts you to visit the URL and authorize the app
4. Exchanges the authorization code for access tokens
5. Saves tokens to `tokens.json` for future use
6. Tests the authentication by retrieving account numbers

**Key Components:**
- `SchwabClient` class - Handles all API interactions
- `get_auth_url()` - Creates the OAuth authorization URL
- `exchange_code_for_tokens()` - Converts authorization code to access tokens
- `get_account_numbers()` - Tests the API by fetching account information

**Usage:**
```bash
python test_auth.py
```

### `test_both_keys.py` - Test Multiple API Keys

This script helps you determine which API key works for your use case.

**What it does:**
1. Prompts you to enter two sets of API credentials:
   - Accounts API key and secret
   - Market Data API key and secret
2. Tests each set independently
3. Shows which key works for accessing account information

**When to use:**
- If you have separate apps for Accounts and Market Data APIs (recommended)
- To verify which API product you need for specific operations
- To troubleshoot authentication issues

**Note:** This script is particularly useful if you follow the recommendation to create separate API keys for market data versus account information, as it allows you to test both sets of credentials.

**Usage:**
```bash
python test_both_keys.py
```

**Note:** This script doesn't use the `.env` file - it prompts for credentials interactively.

### `test_endpoints.py` - Endpoint Testing

This script tests various API endpoint paths to find the correct one.

**What it does:**
1. Loads existing tokens from `tokens.json`
2. Tests multiple endpoint variations
3. Shows which endpoints work and which don't

**When to use:**
- After successful authentication
- To discover correct API endpoint paths
- To troubleshoot endpoint access issues

**Usage:**
```bash
python test_endpoints.py
```

**Note:** You must run `test_auth.py` first to generate `tokens.json`.

## Usage

### First-Time Authentication

1. **Run the authentication script:**
   ```bash
   python test_auth.py
   ```

2. **You'll see an authorization URL** - Copy and paste it into your browser

3. **Sign in to Schwab** when prompted

4. **Authorize the application** - You'll see a consent screen asking for permissions

5. **Copy the callback URL** - After authorization, you'll be redirected to a URL like:
   ```
   https://127.0.0.1/?code=AUTHORIZATION_CODE&state=STATE_VALUE
   ```
   Copy the **entire URL** from your browser's address bar

6. **Paste the URL** into the terminal** when prompted

7. **Success!** The script will:
   - Exchange the code for tokens
   - Save tokens to `tokens.json`
   - Test the API by fetching your account numbers
   - Display your account information

### Subsequent Runs

Once you have `tokens.json`, you can:
- Run `test_endpoints.py` to test different endpoints
- Use the tokens in your own code
- Re-run `test_auth.py` if tokens expire (they typically last 30 days)

## Authentication Flow

Understanding the OAuth 2.0 flow used in this project:

```
1. Your App (test_auth.py)
   ↓
   Generates authorization URL with:
   - client_id (APP_KEY)
   - redirect_uri (https://127.0.0.1)
   - response_type=code
   - scope=api
   ↓
2. User visits URL in browser
   ↓
3. User signs in and authorizes app
   ↓
4. Schwab redirects to callback URL with authorization code
   ↓
5. Your App exchanges code for tokens
   POST to /v1/oauth/token with:
   - grant_type=authorization_code
   - code (from step 4)
   - redirect_uri
   - HTTP Basic Auth (APP_KEY:SECRET_KEY)
   ↓
6. Schwab returns:
   - access_token (use for API calls)
   - refresh_token (use to get new access_token)
   - expires_in (token lifetime)
   ↓
7. Your App saves tokens to tokens.json
   ↓
8. Your App uses access_token for API calls
   Authorization: Bearer {access_token}
```

## File Descriptions

- **`.env`** - Your API credentials (never commit this file)
- **`tokens.json`** - OAuth tokens (created automatically, contains sensitive data)
- **`state.json`** - OAuth state information (created automatically)
- **`schwab-api-short.md`** - Quick reference for Schwab API endpoints

## Troubleshooting

### "Error: APP_KEY and SECRET_KEY must be set in .env file"

**Solution:**
- Ensure `.env` file exists in the project root
- Check that variable names are exactly `APP_KEY` and `SECRET_KEY` (no typos)
- Verify there are no spaces around the `=` sign
- Remove quotes if you added them

### "Error exchanging code for tokens"

**Possible causes:**
- Invalid API credentials - double-check your App Key and Secret
- Authorization code expired - codes expire quickly, paste immediately
- Wrong redirect URI - must be exactly `https://127.0.0.1` in both code and developer portal
- App not approved - check that app status is "Ready for use"

**Solution:**
- Re-run `test_auth.py` and paste the callback URL immediately
- Verify your app is approved in the developer portal
- Check that callback URL matches exactly in developer portal

### "No tokens file found"

**Solution:**
- Run `test_auth.py` first to generate tokens
- Ensure authentication completed successfully

### "401 Unauthorized" when calling API

**Possible causes:**
- Access token expired (tokens typically last 30 days)
- Invalid token
- Wrong API endpoint

**Solution:**
- Re-run `test_auth.py` to get fresh tokens
- Check that you're using the correct endpoint path
- Verify your app has the correct API products enabled

### App Status Shows "Approved - Pending"

**Solution:**
- Wait for approval (can take several hours to days)
- Status must be "Ready for use" before the API will work
- Check your email for any approval notifications

### Callback URL Mismatch

**Error:** "redirect_uri_mismatch"

**Solution:**
- The callback URL in your code (`https://127.0.0.1`) must exactly match the one in the developer portal
- No trailing slashes
- Must be `https://` not `http://`
- Check for typos

## Security Notes

- **Never commit** `.env` or `tokens.json` to version control
- These files contain sensitive credentials and access tokens
- Add them to `.gitignore` if using Git:
  ```
  .env
  tokens.json
  state.json
  ```

- **Use separate API keys** for different purposes:
  - Keep account/trading keys separate from market data keys
  - This follows the principle of least privilege - only grant necessary permissions
  - Market data keys can be shared or used in less secure environments without exposing account access
  - Account keys should be kept more secure and only used when accessing personal account information

## Additional Resources

- [Schwab Developer Portal](https://beta-developer.schwab.com/)
- [Schwab API Documentation](https://developer.schwab.com/)
- `schwab-api-short.md` - Quick reference for available endpoints

## Support

For issues with:
- **This demo code** - Check the troubleshooting section above
- **Schwab API access** - Contact Schwab Developer Support through the developer portal
- **Account issues** - Contact Schwab customer service

---

**Note:** This project is not affiliated with or endorsed by Charles Schwab. It is a demonstration project for educational purposes.
