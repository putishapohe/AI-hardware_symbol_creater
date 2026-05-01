


import httpx
import json
import os
import logging
import asyncio
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Any

# --- Configuration ---
CLIENT_ID = "1OiqEqG1RGn0Ky6Z8bBA9eMruquBsqccGahfKB9AiXJmLZiy"
CLIENT_SECRET = "vBAzZjypetXNDfbaGTpSnGDFkbdRsR1D37fdDKP1Ru6a3SInvExVeHxtVb5OM1r1"
TOKEN_URL = "https://api.digikey.com/v1/oauth/token"
SEARCH_URL = "https://api.digikey.com/products/v4/search/keyword"

# Proxy configuration
PROXY_URL = "http://127.0.0.1:10090"

SCRIPT_DIR = Path(__file__).parent.resolve()
OUTPUT_PDF_DIR = SCRIPT_DIR / "downloaded_pdfs"
LOG_DIR = SCRIPT_DIR / "logs"
PART_NUMBER_FILE = SCRIPT_DIR / "part_numbers.txt"
TOKEN_CACHE_FILE = SCRIPT_DIR / ".token_cache.json"

# --- Setup Logging ---
def setup_logging():
    LOG_DIR.mkdir(exist_ok=True)
    log_filename = datetime.now().strftime("%Y-%m-%d_%H-%M-%S") + "_DigiKey.log"
    log_filepath = LOG_DIR / log_filename
    logger = logging.getLogger("DigiKeyDownloader")
    if logger.hasHandlers():
        logger.handlers.clear()
    logger.setLevel(logging.INFO)
    fh = logging.FileHandler(log_filepath, encoding='utf-8')
    ch = logging.StreamHandler()
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    fh.setFormatter(formatter)
    ch.setFormatter(formatter)
    logger.addHandler(fh)
    logger.addHandler(ch)
    return logger

logger = setup_logging()

# --- Token Management ---
async def get_access_token() -> str | None:
    """Gets a new access token from Digi-Key API."""
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    data = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "grant_type": "client_credentials"
    }
    async with httpx.AsyncClient(proxy=PROXY_URL) as client:
        try:
            logger.info("Requesting new access token from Digi-Key.")
            response = await client.post(TOKEN_URL, data=data, headers=headers)
            response.raise_for_status()
            token_data = response.json()
            token_data['expires_at'] = (datetime.now() + timedelta(seconds=token_data['expires_in'])).isoformat()
            with open(TOKEN_CACHE_FILE, 'w') as f:
                json.dump(token_data, f)
            logger.info("Successfully obtained and cached new access token.")
            return token_data['access_token']
        except httpx.HTTPStatusError as e:
            logger.error(f"Failed to get access token: {e.response.text}")
            return None

async def get_valid_token() -> str | None:
    """Gets a valid token, either from cache or by requesting a new one."""
    if TOKEN_CACHE_FILE.exists():
        with open(TOKEN_CACHE_FILE, 'r') as f:
            try:
                token_data = json.load(f)
                if datetime.fromisoformat(token_data['expires_at']) > datetime.now():
                    logger.info("Using cached access token.")
                    return token_data['access_token']
                else:
                    logger.info("Cached token has expired.")
            except (json.JSONDecodeError, KeyError):
                logger.warning("Token cache file is corrupted. Requesting new token.")
    return await get_access_token()

# --- Core Logic ---
async def get_datasheet_url(client: httpx.AsyncClient, part_number: str, access_token: str) -> str | None:
    """
    Searches for a part number and returns the datasheet URL.
    """
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
        "X-DIGIKEY-Client-Id": CLIENT_ID
    }
    body = {"Keywords": part_number, "Limit": 1}
    
    try:
        logger.info(f"Sending API request for {part_number}")
        response = await client.post(SEARCH_URL, json=body, headers=headers)
        response.raise_for_status()
        results = response.json()
        
        if results.get('Products'):
            product = results['Products'][0]
            datasheet_url = product.get('PrimaryDatasheet', {}).get('Url')
            logger.info(f"API Response for {part_number}: Found Part - {product.get('DigiKeyPartNumber')}, Datasheet URL: '{datasheet_url}'")
            return datasheet_url
        else:
            logger.warning(f"No products found for {part_number}.")
            return None
    except Exception as e:
        logger.error(f"Error searching for part {part_number}: {e}", exc_info=True)
        return None

async def download_pdf(url: str, file_path: Path):
    """
    Downloads a PDF from a URL.
    """
    try:
        async with httpx.AsyncClient(proxy=PROXY_URL) as client:
            response = await client.get(url, follow_redirects=True, timeout=300.0)
            response.raise_for_status()
            with open(file_path, "wb") as f:
                f.write(response.content)
            logger.info(f"Successfully downloaded and saved to {file_path}")
    except Exception as e:
        logger.error(f"Download failed for {url}: {e}", exc_info=True)

async def download_datasheets_from_list(part_numbers: List[str]):
    """
    Main async function to process a list of part numbers.
    """
    OUTPUT_PDF_DIR.mkdir(exist_ok=True)
    access_token = await get_valid_token()
    if not access_token:
        logger.error("Could not obtain a valid access token. Aborting.")
        return

    async with httpx.AsyncClient(proxy=PROXY_URL) as client:
        for mpn in part_numbers:
            sanitized_mpn = mpn.strip()
            if not sanitized_mpn:
                continue
            
            logger.info(f"--- Processing: {sanitized_mpn} ---")
            output_filename = f"{sanitized_mpn.replace('/', '_').replace('', '_')}.pdf"
            output_path = OUTPUT_PDF_DIR / output_filename
            
            if output_path.exists():
                logger.info(f"File {output_filename} already exists. Skipping.")
                continue
                
            datasheet_url = await get_datasheet_url(client, sanitized_mpn, access_token)
            
            if datasheet_url:
                await download_pdf(datasheet_url, output_path)
            else:
                logger.warning(f"No datasheet URL found for {sanitized_mpn}. Skipping download.")

async def main():
    """Main entry point for the script."""
    if not PART_NUMBER_FILE.exists():
        logger.error(f"Part number file not found at: {PART_NUMBER_FILE}")
        # Create a dummy file for the first run
        with open(PART_NUMBER_FILE, 'w') as f:
            f.write("BQ24075RGTR\n")
            f.write("STM32F103C8T6\n")
            f.write("NRF52832-QFAA-R\n")
        logger.info(f"Created a sample part_numbers.txt file.")

    logger.info(f"Reading part numbers from {PART_NUMBER_FILE}")
    with open(PART_NUMBER_FILE, 'r', encoding='utf-8') as f:
        part_numbers = f.readlines()
    
    await download_datasheets_from_list(part_numbers)

if __name__ == "__main__":
    asyncio.run(main())

