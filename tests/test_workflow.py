# test_workflow.py
# Unit tests for the functions in workflow.py


import sys
import os
from pathlib import Path


# --- Path Setup ---
# This is a standard practice to ensure the test script can find the source modules.
# We add the project's root source directory to the Python path.
SRC_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '../src/datasheet_parser_service/app'))
sys.path.insert(0, SRC_PATH)


from workflow import process_pdf_source, find_relevant_pages_and_areas


def test_find_relevant_pages():
    """Tests the full pre-processing workflow: download and find relevant pages."""
    test_url = "https://www.ti.com/lit/ds/symlink/tps54331.pdf"
   
    try:
        # --- Step 1: Download the PDF ---
        print(f"--- [Test] Step 1: Downloading PDF from: {test_url} ---")
        local_path = process_pdf_source(source_type="url", source_value=test_url)
        assert local_path.exists(), f"Downloaded file does not exist at {local_path}"
        print("--- Download PASSED ---")


        # --- Step 2: Find relevant pages ---
        print(f"\n--- [Test] Step 2: Finding relevant pages in: {local_path} ---")
        results = find_relevant_pages_and_areas(local_path)
        print(f"--- Analysis Result: {results} ---")


        # --- Verification ---
        assert isinstance(results, dict), "Return value is not a dictionary."
        assert "footprint_pages" in results, "'footprint_pages' is missing from result."
        assert "pinout_pages" in results, "'pinout_pages' is missing from result."
       
        # For this specific PDF, we expect to find pages for both categories
        # Note: This might fail if the mock classifier logic changes.
        assert len(results["footprint_pages"]) > 0, "Should have found at least one footprint page."
        assert len(results["pinout_pages"]) > 0, "Should have found at least one pinout page."
       
        first_footprint_page = results["footprint_pages"][0]
        assert Path(first_footprint_page["image_path"]).exists(), "Image path for footprint page does not exist."


        print(f"\n--- Verification PASSED: Relevant pages were found successfully. ---")


    except Exception as e:
        print(f"--- Test FAILED: An error occurred during workflow execution ---", file=sys.stderr)
        print(e, file=sys.stderr)
        raise


if __name__ == "__main__":
    test_find_relevant_pages()
