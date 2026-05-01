# main.py
# Main entry point for the Datasheet Parser Service.


from fastapi import FastAPI, APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from .workflow import process_pdf_source, find_relevant_pages_and_areas


# --- Pydantic Models for Request Body Validation ---
# These models ensure the incoming request data conforms to our API specification.


class DatasheetParseRequest(BaseModel):
    """Defines the structure for a datasheet parsing request."""
    source_type: str = Field(..., description="The source of the datasheet, e.g., 'url'.")
    source_value: str = Field(..., description="The URL of the PDF or a reference to the uploaded file.")
    mpn: Optional[str] = Field(None, description="(Optional) Manufacturer Part Number for cross-checking.")


# --- API Router for Version 1 ---
# Using a router helps in organizing endpoints, especially as the service grows.
v1_router = APIRouter(prefix="/v1")


@v1_router.post("/parse/datasheet")
def parse_datasheet(request: DatasheetParseRequest):
    """
    Handles the datasheet parsing request.
   
    This endpoint triggers the full pre-processing pipeline:
    1. Downloads the PDF from the source.
    2. Scans the PDF to find relevant pages for footprint and pinout info.
    """
    try:
        # Step 1: Process the PDF source to get a local file path.
        local_pdf_path = process_pdf_source(request.source_type, request.source_value)
       
        # Step 2: Find relevant pages for analysis.
        relevant_pages_result = find_relevant_pages_and_areas(local_pdf_path)
       
        # TODO: Step 3: Pass the relevant page images to the next stage (CV/LLM analysis).
       
        print(f"Relevant page analysis complete: {relevant_pages_result}")
       
        # Return a success response including the found pages
        return {
            "status": "success",
            "message": "PDF pre-processing complete. Relevant pages found.",
            "results": relevant_pages_result
        }


    except ValueError as e:
        # Handle unsupported source_type
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        # Handle download or processing failures
        raise HTTPException(status_code=500, detail=f"An error occurred: {e}")




# --- Main FastAPI Application ---
app = FastAPI(
    title="Datasheet Parser Service",
    description="An AI-powered service to parse and extract structured data from electronic component datasheets.",
    version="1.0.0"
)


@app.get("/")
def read_root():
    """Root endpoint to check service health."""
    return {"status": "ok", "service": "Datasheet Parser Service"}


# Include the v1 router in the main application
app.include_router(v1_router)