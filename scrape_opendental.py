#!/usr/bin/env python3

"""
OpenDental Help Documentation Scraper
A robust Python-based scraper for downloading OpenDental help documentation for offline viewing.
"""

import os
import sys
import re
import json
import time
import argparse
from pathlib import Path
from urllib.parse import urljoin, urlparse, unquote
from collections import deque
import hashlib

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("Error: Required packages not installed.")
    print("Install them with: pip install requests beautifulsoup4")
    sys.exit(1)


class OpenDentalScraper:
    def __init__(self, start_url, output_dir, cookies, max_pages=None, delay=0.5):
        self.start_url = start_url
        self.output_dir = Path(output_dir)
        self.cookies = cookies
        self.max_pages = max_pages
        self.delay = delay

        self.session = requests.Session()
        self.session.cookies.update(cookies)
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })

        self.visited_urls = set()
        self.url_queue = deque([start_url])
        self.downloaded_files = set()
        self.base_domain = urlparse(start_url).netloc

        # Create output directory
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def is_valid_url(self, url):
        """Check if URL should be scraped"""
        parsed = urlparse(url)

        # Must be same domain
        if parsed.netloc and parsed.netloc != self.base_domain:
            return False

        # Skip certain file types
        skip_extensions = ['.pdf', '.zip', '.exe', '.dmg']
        if any(url.lower().endswith(ext) for ext in skip_extensions):
            return False

        return True

    def get_local_path(self, url):
        """Convert URL to local file path"""
        parsed = urlparse(url)
        path = unquote(parsed.path)

        # Remove leading slash
        if path.startswith('/'):
            path = path[1:]

        # If path is empty or ends with /, use index.html
        if not path or path.endswith('/'):
            path = os.path.join(path, 'index.html')

        # Add .html extension if it's likely an HTML page
        if not os.path.splitext(path)[1]:
            path += '.html'

        return self.output_dir / self.base_domain / path

    def download_file(self, url):
        """Download a file (HTML, CSS, JS, images, etc.)"""
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()

            local_path = self.get_local_path(url)
            local_path.parent.mkdir(parents=True, exist_ok=True)

            # Write content
            if 'text' in response.headers.get('Content-Type', ''):
                local_path.write_text(response.text, encoding='utf-8')
            else:
                local_path.write_bytes(response.content)

            return response.text if 'html' in response.headers.get('Content-Type', '') else None

        except Exception as e:
            print(f"  Error downloading {url}: {e}")
            return None

    def extract_links(self, html, base_url):
        """Extract all links from HTML"""
        soup = BeautifulSoup(html, 'html.parser')
        links = set()

        # Find all links
        for tag in soup.find_all(['a', 'link', 'script', 'img', 'iframe']):
            url = None

            if tag.name == 'a':
                url = tag.get('href')
            elif tag.name == 'link':
                url = tag.get('href')
            elif tag.name == 'script':
                url = tag.get('src')
            elif tag.name == 'img':
                url = tag.get('src')
            elif tag.name == 'iframe':
                url = tag.get('src')

            if url:
                # Make absolute URL
                absolute_url = urljoin(base_url, url)
                # Remove fragment
                absolute_url = absolute_url.split('#')[0]

                if self.is_valid_url(absolute_url):
                    links.add(absolute_url)

        return links

    def scrape(self):
        """Main scraping function"""
        print(f"Starting scrape of {self.start_url}")
        print(f"Output directory: {self.output_dir}")
        print(f"Max pages: {self.max_pages if self.max_pages else 'unlimited'}")
        print()

        pages_scraped = 0

        while self.url_queue and (not self.max_pages or pages_scraped < self.max_pages):
            url = self.url_queue.popleft()

            if url in self.visited_urls:
                continue

            self.visited_urls.add(url)
            pages_scraped += 1

            print(f"[{pages_scraped}] Downloading: {url}")

            # Download the page
            html = self.download_file(url)

            # If it's HTML, extract links
            if html:
                links = self.extract_links(html, url)

                # Add new links to queue
                for link in links:
                    if link not in self.visited_urls:
                        # Prioritize HTML pages
                        if link.endswith('.html') or '.' not in urlparse(link).path.split('/')[-1]:
                            self.url_queue.appendleft(link)
                        else:
                            self.url_queue.append(link)

            # Polite delay
            time.sleep(self.delay)

        print()
        print(f"Scraping complete!")
        print(f"Pages downloaded: {pages_scraped}")
        print(f"Total URLs visited: {len(self.visited_urls)}")
        print(f"Output saved to: {self.output_dir}")

        # Create an index file
        self.create_index()

    def create_index(self):
        """Create an index.html that redirects to the start page"""
        local_start = self.get_local_path(self.start_url)
        relative_path = os.path.relpath(local_start, self.output_dir)

        index_html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta http-equiv="refresh" content="0; url={relative_path}">
    <title>OpenDental Help - Offline</title>
</head>
<body>
    <p>Redirecting to <a href="{relative_path}">OpenDental Help Documentation</a>...</p>
</body>
</html>
"""

        index_path = self.output_dir / 'index.html'
        index_path.write_text(index_html, encoding='utf-8')
        print(f"Created index file: {index_path}")


def load_cookies(cookie_input):
    """Load cookies from file or string"""
    cookies = {}

    # Try to load as JSON file
    if os.path.isfile(cookie_input):
        try:
            with open(cookie_input, 'r') as f:
                cookies = json.load(f)
            return cookies
        except json.JSONDecodeError:
            pass

        # Try Netscape format
        try:
            with open(cookie_input, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        parts = line.split('\t')
                        if len(parts) >= 7:
                            cookies[parts[5]] = parts[6]
            return cookies
        except Exception as e:
            print(f"Error reading cookie file: {e}")
            sys.exit(1)

    # Try as cookie string (name=value; name2=value2)
    try:
        for cookie in cookie_input.split(';'):
            cookie = cookie.strip()
            if '=' in cookie:
                name, value = cookie.split('=', 1)
                cookies[name.strip()] = value.strip()
        return cookies
    except Exception as e:
        print(f"Error parsing cookies: {e}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description='Scrape OpenDental help documentation for offline viewing'
    )
    parser.add_argument(
        '--url',
        default='https://opendental.com/help252/help.html',
        help='Starting URL (default: https://opendental.com/help252/help.html)'
    )
    parser.add_argument(
        '--output',
        default='opendental-help-offline',
        help='Output directory (default: opendental-help-offline)'
    )
    parser.add_argument(
        '--cookies',
        default='cookies.json',
        help='Cookie file (JSON or Netscape format) or cookie string (default: cookies.json)'
    )
    parser.add_argument(
        '--max-pages',
        type=int,
        help='Maximum number of pages to download (default: unlimited)'
    )
    parser.add_argument(
        '--delay',
        type=float,
        default=0.5,
        help='Delay between requests in seconds (default: 0.5)'
    )

    args = parser.parse_args()

    # Load cookies
    print("Loading cookies...")
    cookies = load_cookies(args.cookies)

    if not cookies:
        print("Error: No cookies found. Please provide valid cookies.")
        print("See COOKIE_EXPORT_INSTRUCTIONS.md for help.")
        sys.exit(1)

    print(f"Loaded {len(cookies)} cookie(s)")

    # Create scraper and run
    scraper = OpenDentalScraper(
        start_url=args.url,
        output_dir=args.output,
        cookies=cookies,
        max_pages=args.max_pages,
        delay=args.delay
    )

    try:
        scraper.scrape()
    except KeyboardInterrupt:
        print("\n\nScraping interrupted by user.")
        print(f"Partial data saved to: {args.output}")
        sys.exit(0)
    except Exception as e:
        print(f"\n\nError during scraping: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
