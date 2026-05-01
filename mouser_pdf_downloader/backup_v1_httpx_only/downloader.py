import httpx
import json
import os
import logging
import re
from datetime import datetime
from pathlib import Path
from typing import List
from urllib.parse import urljoin

# --- Configuration ---
API_KEY = "fa959c51-245d-47e0-a13b-8d2670618766"
KEYWORD_SEARCH_URL = "https://api.mouser.com/api/v1/search/keyword"
OUTPUT_PDF_DIR = Path("./downloaded_pdfs")
LOG_DIR = Path("./logs")

# --- Setup Logging ---
def setup_logging():
    """Configures the logging system to output to both console and a file."""
    LOG_DIR.mkdir(exist_ok=True)
    log_filename = datetime.now().strftime("%Y-%m-%d_%H-%M-%S") + ".log"
    log_filepath = LOG_DIR / log_filename

    logger = logging.getLogger("MouserDownloader")
    if logger.hasHandlers():
        logger.handlers.clear()

    logger.setLevel(logging.INFO)

    fh = logging.FileHandler(log_filepath)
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

def get_datasheet_url(part_number: str) -> str | None:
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
        with httpx.Client() as client:
            logger.info(f"Sending API request for {part_number} to {KEYWORD_SEARCH_URL}")
            response = client.post(
                f"{KEYWORD_SEARCH_URL}?apiKey={API_KEY}",
                json=query,
                headers=headers,
                timeout=30.0
            )
            response.raise_for_status()
            
            results = response.json()
            logger.info(f"Received API response for {part_number}:\n{json.dumps(results, indent=2)}")
            
            if results.get("Errors") and results["Errors"]:
                logger.error(f"API Error for {part_number}: {results['Errors'][0]['Message']}")
                return None

            if results.get("SearchResults") and results["SearchResults"]["Parts"]:
                datasheet_url = results["SearchResults"]["Parts"][0].get("DataSheetUrl")
                if datasheet_url:
                    logger.info(f"Found datasheet URL for {part_number}: {datasheet_url}")
                    return datasheet_url
                else:
                    logger.warning(f"No datasheet URL for {part_number} in API response.")
                    return None
            else:
                logger.warning(f"No parts found for {part_number}.")
                return None

    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP Error for {part_number}: {e.response.text}")
        return None
    except Exception as e:
        logger.error(f"Unexpected Error for {part_number}: {e}", exc_info=True)
        return None

def download_pdf(url: str, file_path: Path):
    """
    Downloads a file from a URL, handling intermediate HTML pages.
    """
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        with httpx.Client(headers=headers, follow_redirects=True, timeout=300.0) as client:
            logger.info(f"Attempting to download from initial URL: {url}")
            response = client.get(url)
            
            if 'text/html' in response.headers.get('content-type', ''):
                logger.warning(f"Initial URL is an HTML page. Searching for direct PDF link.")
                html_content = response.text
                
                # A simpler and more robust regex to find absolute PDF URLs
                pdf_links = re.findall(r'(https?://[^"\'\s]+\.pdf)', html_content, re.IGNORECASE)
                
                if not pdf_links:
                    logger.error(f"Could not find a direct .pdf link on the page: {url}")
                    return
                
                new_url = pdf_links[0]
                logger.info(f"Found new direct PDF URL: {new_url}. Attempting download.")
                pdf_response = client.get(new_url)
            else:
                pdf_response = response

            pdf_response.raise_for_status()
            with open(file_path, "wb") as f:
                f.write(pdf_response.content)
            logger.info(f"Successfully downloaded and saved to {file_path}")

    except Exception as e:
        logger.error(f"Download Failed for {url}. Reason: {e}", exc_info=True)

def download_datasheets_from_list(part_numbers: List[str]):
    """
    Main function to process a list of part numbers and download their datasheets.
    """
    OUTPUT_PDF_DIR.mkdir(exist_ok=True)
    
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
            
        datasheet_url = get_datasheet_url(sanitized_mpn)
        
        if datasheet_url:
            download_pdf(datasheet_url, output_path)

if __name__ == "__main__":
    example_part_numbers = [
        "TPS54331DDA",
        "STM32F407VGT6",
        "NRF52832-QFAA-R",
        "NON_EXISTENT_PART_12345"
    ]
    
    download_datasheets_from_list(example_part_numbers)