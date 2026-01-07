# OpenDental Help Documentation Offline Scraper

This repository contains tools to scrape the OpenDental help documentation (https://opendental.com/help252/help.html) for offline viewing.

## Prerequisites

### For wget Method (Simple)
- wget installed (`sudo apt-get install wget` on Ubuntu/Debian)
- Your OpenDental authentication cookie

### For Python Method (Advanced)
- Python 3.6+
- Required packages: `pip install requests beautifulsoup4`
- Your OpenDental authentication cookie

## Quick Start

### Step 1: Get Your Authentication Cookie

**IMPORTANT:** You must have access to the OpenDental program to obtain the authentication cookie.

1. Open the **OpenDental program**
2. Click the **question mark (?)** icon at the top right of any window
3. This will open the help documentation in your browser
4. Export the cookie from your browser

See [COOKIE_EXPORT_INSTRUCTIONS.md](COOKIE_EXPORT_INSTRUCTIONS.md) for detailed instructions.

### Step 2: Choose Your Method

## Method A: wget (Recommended for Simplicity)

### 1. Create cookies.txt file

Save your cookie in Netscape format to `cookies.txt`:

```
# Netscape HTTP Cookie File
.opendental.com	TRUE	/	TRUE	0	.ASPXAUTH	your_auth_token_here
```

### 2. Run the scraper

```bash
./scrape_wget.sh
```

The script will:
- Download all pages from the help site
- Save images, CSS, JavaScript files
- Convert links for offline viewing
- Save everything to `opendental-help-offline/`

### 3. View offline

Open: `opendental-help-offline/opendental.com/help252/help.html`

## Method B: Python (Recommended for Control)

### 1. Install dependencies

```bash
pip install requests beautifulsoup4
```

### 2. Create cookies.json file

Save your cookies in JSON format:

```json
{
  "ASP.NET_SessionId": "your_session_id_here",
  ".ASPXAUTH": "your_auth_token_here"
}
```

Alternatively, use Netscape format `cookies.txt` (same as wget method).

### 3. Run the scraper

**Basic usage:**
```bash
./scrape_opendental.py
```

**Advanced options:**
```bash
# Limit to 100 pages (for testing)
./scrape_opendental.py --max-pages 100

# Use different output directory
./scrape_opendental.py --output my-help-docs

# Use cookie string directly
./scrape_opendental.py --cookies "ASP.NET_SessionId=abc123; .ASPXAUTH=xyz789"

# Adjust delay between requests
./scrape_opendental.py --delay 1.0

# Full example
./scrape_opendental.py \
  --url https://opendental.com/help252/help.html \
  --output opendental-help \
  --cookies cookies.json \
  --max-pages 500 \
  --delay 0.5
```

### 4. View offline

Open: `opendental-help-offline/index.html`

## Command-Line Options (Python Script)

| Option | Description | Default |
|--------|-------------|---------|
| `--url` | Starting URL | `https://opendental.com/help252/help.html` |
| `--output` | Output directory | `opendental-help-offline` |
| `--cookies` | Cookie file or string | `cookies.json` |
| `--max-pages` | Maximum pages to download | Unlimited |
| `--delay` | Delay between requests (seconds) | 0.5 |

## Troubleshooting

### "Error: cookies.txt not found" or "No cookies found"

You need to export your authentication cookie. See [COOKIE_EXPORT_INSTRUCTIONS.md](COOKIE_EXPORT_INSTRUCTIONS.md).

### "403 Forbidden" or "302 Redirect" errors

Your cookie has expired or is invalid. You need to:
1. Open the OpenDental program
2. Click the help (?) button again to refresh your cookie
3. Export the new cookie
4. Update your `cookies.txt` or `cookies.json` file

### Downloads incomplete or missing pages

The OpenDental help site may have:
- Authentication timeouts (cookie expired during scraping)
- Rate limiting (reduce `--delay` value)
- Pages that require JavaScript (Python script handles this better than wget)

**Solutions:**
- Refresh your cookie and try again
- Use the Python script with `--delay 1.0` for slower, more reliable scraping
- For testing, use `--max-pages 50` to download a subset first

### Links not working offline

If you used wget:
- Make sure you used the `--convert-links` option (included in the script)

If you used Python:
- Some dynamic links may not convert properly
- Try using wget method instead for better link conversion

## Comparison: wget vs Python

| Feature | wget | Python |
|---------|------|--------|
| **Ease of use** | Simple, one command | Requires Python setup |
| **Speed** | Fast | Moderate |
| **Reliability** | Very reliable | Good |
| **Error handling** | Basic | Advanced |
| **Link conversion** | Excellent | Good |
| **Customization** | Limited | Highly customizable |
| **Resume support** | Yes (--timestamping) | No |
| **Progress tracking** | Built-in | Custom |

## Best Practices

1. **Test first:** Use `--max-pages 50` to test with a small subset
2. **Be polite:** Use a reasonable delay (0.5-1 second) to avoid overloading the server
3. **Cookie freshness:** Make sure your cookie is fresh before starting large downloads
4. **Backup:** Keep a backup of your scraped content in case you need to re-scrape

## File Structure

```
.
├── README.md                          # This file
├── COOKIE_EXPORT_INSTRUCTIONS.md      # Cookie export guide
├── scrape_wget.sh                     # wget-based scraper
├── scrape_opendental.py               # Python-based scraper
├── cookies.txt                        # Your cookies (Netscape format)
├── cookies.json                       # Your cookies (JSON format)
└── opendental-help-offline/           # Downloaded content
    ├── index.html                     # Entry point
    └── opendental.com/
        └── help252/
            └── ...                    # Help pages
```

## License

These tools are provided as-is for legitimate use by OpenDental customers who have legal access to the help documentation.

## Support

For issues with:
- **These scripts:** Check the troubleshooting section above
- **OpenDental software:** Contact OpenDental support
- **Cookie access:** Ensure you're a valid OpenDental customer with active access

## Notes

- This scraper is for **personal offline use only**
- You must be a legitimate OpenDental customer with valid access
- The cookie expires after 30 days of inactivity
- Re-scraping periodically ensures you have the latest documentation
