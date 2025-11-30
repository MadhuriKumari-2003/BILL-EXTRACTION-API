from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
import os
import uuid
from models import ApiResponse, ExtractionData
from utils import download_file
from extractor import extract_bill_data
import traceback

app = FastAPI(title="Bill Extraction API")

class ExtractRequest(BaseModel):
    document: str

def cleanup_file(path: str):
    if os.path.exists(path):
        os.remove(path)

@app.post("/extract-bill-data", response_model=ApiResponse)
async def extract_bill_data_endpoint(request: ExtractRequest, background_tasks: BackgroundTasks):
    request_id = str(uuid.uuid4())
    temp_filename = f"temp_{request_id}"
    temp_path = os.path.join(os.getcwd(), temp_filename)
    
    try:
        # Download file
        print(f"Downloading file from {request.document}")
        mime_type = download_file(request.document, temp_path)
        
        # Extract data
        data, token_usage = extract_bill_data(temp_path, mime_type)
        
        # Cleanup
        background_tasks.add_task(cleanup_file, temp_path)
        
        return ApiResponse(
            is_success=True,
            token_usage=token_usage,
            data=data
        )
        
    except Exception as e:
        background_tasks.add_task(cleanup_file, temp_path)
        print(f"Error: {str(e)}")
        traceback.print_exc()
        return ApiResponse(
            is_success=False,
            error=str(e)
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
