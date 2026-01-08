#!/bin/bash

# OpenDental Help Documentation Scraper (wget-based)
# Simple and reliable method for downloading the help documentation

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}OpenDental Help Documentation Scraper (wget)${NC}"
echo "================================================"
echo ""

# Check if cookies.txt exists
if [ ! -f "cookies.txt" ]; then
    echo -e "${RED}Error: cookies.txt not found!${NC}"
    echo "Please create a cookies.txt file with your OpenDental authentication cookie."
    echo "See COOKIE_EXPORT_INSTRUCTIONS.md for help."
    exit 1
fi

# Configuration
URL="https://opendental.com/help252/help.html"
OUTPUT_DIR="opendental-help-offline"
WAIT_TIME="${WAIT_TIME:-2}"  # Wait time in seconds (default: 2), can be overridden via environment variable

echo -e "${YELLOW}Configuration:${NC}"
echo "  URL: $URL"
echo "  Output Directory: $OUTPUT_DIR"
echo "  Wait Time: ${WAIT_TIME}s (with random variation)"
echo ""
echo -e "${YELLOW}Note:${NC} Using polite scraping with ${WAIT_TIME}s delay between requests"
echo "to avoid overloading the server and appear as normal browsing."
echo ""

# Check if wget is installed
if ! command -v wget &> /dev/null; then
    echo -e "${RED}Error: wget is not installed${NC}"
    echo "Install it with: sudo apt-get install wget"
    exit 1
fi

# Create output directory
mkdir -p "$OUTPUT_DIR"

echo -e "${GREEN}Starting download...${NC}"
echo ""

# Run wget with optimal settings for offline viewing
wget \
    --recursive \
    --level=inf \
    --no-clobber \
    --page-requisites \
    --html-extension \
    --convert-links \
    --restrict-file-names=windows \
    --domains=opendental.com \
    --no-parent \
    --load-cookies=cookies.txt \
    --user-agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36" \
    --wait=$WAIT_TIME \
    --random-wait \
    --directory-prefix="$OUTPUT_DIR" \
    --adjust-extension \
    --timestamping \
    "$URL"

if [ $? -eq 0 ]; then
    echo ""
    echo -e "${GREEN}Download completed successfully!${NC}"
    echo ""
    echo "Files saved to: $OUTPUT_DIR"
    echo ""
    echo "To view offline, open: $OUTPUT_DIR/opendental.com/help252/help.html"
else
    echo ""
    echo -e "${RED}Download failed. Please check your cookie and try again.${NC}"
    exit 1
fi
