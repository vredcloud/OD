# How to Export Your OpenDental Authentication Cookie

## Method 1: Using Browser Developer Tools (Chrome/Edge)

1. **Open the OpenDental program** and click the question mark (help button) at the top right
2. This will open your browser to the help documentation
3. **Press F12** to open Developer Tools
4. Go to the **Application** tab (or Storage in Firefox)
5. In the left sidebar, expand **Cookies** and select `https://opendental.com`
6. Look for the authentication cookie (likely named something like `.ASPXAUTH`, `ASP.NET_SessionId`, or similar)
7. **Copy the cookie value**

## Method 2: Using EditThisCookie Extension (Chrome)

1. Install the "EditThisCookie" extension
2. Open the OpenDental help site (via the help button in Open Dental)
3. Click the cookie icon in your browser toolbar
4. Export cookies in Netscape format

## Method 3: Export All Cookies (Netscape Format)

1. Install a cookie export extension like "Get cookies.txt" or "Cookie-Editor"
2. Navigate to the OpenDental help site
3. Export all cookies for the domain
4. Save to a file named `cookies.txt`

## Cookie Format for wget

The `cookies.txt` file should be in Netscape format:
```
# Netscape HTTP Cookie File
.opendental.com	TRUE	/	TRUE	0	COOKIE_NAME	COOKIE_VALUE
```

## Cookie Format for Python Script

For the Python script, you can provide cookies as a dictionary in `cookies.json`:
```json
{
  "ASP.NET_SessionId": "your_session_id_here",
  ".ASPXAUTH": "your_auth_token_here"
}
```

Or as a simple string in the format: `name1=value1; name2=value2`
