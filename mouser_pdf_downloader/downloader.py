

import httpx
import json
import os
import logging
import asyncio
from datetime import datetime
from pathlib import Path
from typing import List
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError

# --- Configuration ---
API_KEY = "fa959c51-245d-47e0-a13b-8d2670618766"
KEYWORD_SEARCH_URL = "https://api.mouser.com/api/v1/search/keyword"
# Get the absolute path to the directory containing this script
SCRIPT_DIR = Path(__file__).parent.resolve()
OUTPUT_PDF_DIR = SCRIPT_DIR / "downloaded_pdfs"
LOG_DIR = SCRIPT_DIR / "logs"
PART_NUMBER_FILE = SCRIPT_DIR / "part_numbers.txt"

# --- Setup Logging ---
def setup_logging():
    """Configures the logging system to output to both console and a file."""
    LOG_DIR.mkdir(exist_ok=True)
    log_filename = datetime.now().strftime("%Y-%m-%d_%H-%M-%S") + "_Brand_Test.log"
    log_filepath = LOG_DIR / log_filename

    logger = logging.getLogger("MouserDownloader")
    if logger.hasHandlers():
        logger.handlers.clear()

    logger.setLevel(logging.INFO)

    fh = logging.FileHandler(log_filepath, encoding='utf-8')
    fh.setLevel(logging.INFO)

    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)

    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    fh.setFormatter(formatter)
    ch.setFormatter(formatter)

    logger.addHandler(fh)
    logger.addHandler(ch)

    return logger

logger = setup_logging()

async def get_datasheet_url(client: httpx.AsyncClient, part_number: str) -> str | None:
    """
    Searches for a part number using the Mouser Keyword Search API and returns the datasheet URL.
    """
    headers = {"Content-Type": "application/json"}
    query = {
        "SearchByKeywordRequest": {
            "keyword": part_number,
            "records": 1,
            "startingRecord": 0,
            "searchOptions": "string",
            "searchWithYourSignUpLanguage": "false"
        }
    }
    
    try:
        logger.info(f"Sending API request for {part_number}")
        response = await client.post(
            f"{KEYWORD_SEARCH_URL}?apiKey={API_KEY}",
            json=query,
            headers=headers,
            timeout=30.0
        )
        response.raise_for_status()
        
        results = response.json()
        if results.get("SearchResults") and results["SearchResults"]["Parts"]:
            part = results["SearchResults"]["Parts"][0]
            datasheet_url = part.get("DataSheetUrl")
            logger.info(f"API Response for {part_number}: Found Part - {part.get('ManufacturerPartNumber')}, Datasheet URL: '{datasheet_url}'")
            return datasheet_url if datasheet_url else None
        else:
            logger.warning(f"No parts found for {part_number}.")
            return None

    except Exception as e:
        logger.error(f"Unexpected Error during API call for {part_number}: {e}", exc_info=True)
        return None

async def download_pdf_with_playwright(url: str, file_path: Path):
    """
    Uses a headless browser to robustly trigger and save a download.
    """
    logger.info(f"Using Playwright to handle download from: {url}")
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page()
            
            try:
                async with page.expect_download() as download_info:
                    await page.goto("about:blank")
                    await page.set_content(f'<a href="{url}" download>Click Me</a>')
                    await page.locator('a').click()
                
                download = await download_info.value
                await download.save_as(file_path)
                logger.info(f"Playwright captured download and saved it to {file_path}")
            finally:
                await browser.close()

    except Exception as e:
        logger.error(f"An error occurred during Playwright PDF download for {url}. Reason: {e}", exc_info=True)

async def download_datasheets_from_list(part_numbers: List[str]):
    """
    Main async function to process a list of part numbers and download their datasheets.
    """
    OUTPUT_PDF_DIR.mkdir(exist_ok=True)
    async with httpx.AsyncClient() as client:
        for mpn in part_numbers:
            sanitized_mpn = mpn.strip()
            if not sanitized_mpn:
                continue
                
            logger.info(f"--- Processing: {sanitized_mpn} ---")
            
            output_filename = f"{sanitized_mpn.replace('/', '_').replace('\\', '_')}.pdf"
            output_path = OUTPUT_PDF_DIR / output_filename
            
            if output_path.exists():
                logger.info(f"File {output_filename} already exists. Skipping.")
                continue
                
            datasheet_url = await get_datasheet_url(client, sanitized_mpn)
            
            if datasheet_url:
                await download_pdf_with_playwright(datasheet_url, output_path)
            else:
                logger.warning(f"No datasheet URL found for {sanitized_mpn}. Skipping download.")

async def main():
    """Main entry point for the script."""
    if not PART_NUMBER_FILE.exists():
        logger.error(f"Part number file not found at: {PART_NUMBER_FILE}")
        return

    logger.info(f"Reading part numbers from {PART_NUMBER_FILE}")
    with open(PART_NUMBER_FILE, 'r', encoding='utf-8') as f:
        part_numbers = f.readlines()
    
    await download_datasheets_from_list(part_numbers)

if __name__ == "__main__":
    asyncio.run(main())
