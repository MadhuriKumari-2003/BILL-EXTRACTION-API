import os
import json
import google.generativeai as genai
from models import ExtractionData, PageLineItems, BillItem, TokenUsage
from typing import Tuple
from dotenv import load_dotenv

load_dotenv()

# Configure API Key
GENAI_API_KEY = os.getenv("GEMINI_API_KEY")
if GENAI_API_KEY:
    genai.configure(api_key=GENAI_API_KEY)

def extract_bill_data(file_path: str, mime_type: str) -> Tuple[ExtractionData, TokenUsage]:
    if not GENAI_API_KEY:
        raise Exception("GEMINI_API_KEY not found in environment variables.")

    model = genai.GenerativeModel("gemini-2.0-flash")
    
    # Upload file to Gemini
    # For 1.5 Flash, we can pass the file data directly if it's small, or upload it.
    # The File API is safer for PDFs and larger images.
    
    print(f"Uploading file {file_path}...")
    uploaded_file = genai.upload_file(file_path, mime_type=mime_type)
    print(f"File uploaded: {uploaded_file.name}")

    prompt = """
    You are an expert data extraction agent. Your task is to extract line item details from the provided bill/invoice.
    
    Rules:
    1. Extract all line items with their Name, Amount, Rate, and Quantity.
    2. Do NOT double count entries. If a sub-total or total line is present, do NOT include it as a line item. Only extract the individual items that make up the bill.
    3. Identify the page number and page type (Bill Detail, Final Bill, Pharmacy).
    4. Provide the output in strictly valid JSON format matching the following schema:
    
    {
        "pagewise_line_items": [
            {
                "page_no": "string (e.g., '1', '2')",
                "page_type": "Bill Detail | Final Bill | Pharmacy",
                "bill_items": [
                    {
                        "item_name": "string",
                        "item_amount": "float (Net Amount)",
                        "item_rate": "float",
                        "item_quantity": "float"
                    }
                ]
            }
        ],
        "total_item_count": "integer"
    }
    
    Ensure numerical values are floats/integers as appropriate.
    If a value is missing, use 0 or empty string, but try to infer from context if possible.
    """

    print("Generating content...")
    response = model.generate_content(
        [prompt, uploaded_file],
        generation_config={
            "response_mime_type": "application/json"
        }
    )
    
    print("Response received.")
    
    # Usage metadata
    usage = response.usage_metadata
    token_usage = TokenUsage(
        total_tokens=usage.total_token_count,
        input_tokens=usage.prompt_token_count,
        output_tokens=usage.candidates_token_count
    )

    try:
        json_data = json.loads(response.text)
        # Validate with Pydantic
        data = ExtractionData(**json_data)
        return data, token_usage
    except json.JSONDecodeError:
        raise Exception("Failed to parse LLM response as JSON.")
    except Exception as e:
        raise Exception(f"Error processing data: {str(e)}")
    finally:
        # Cleanup
        try:
            uploaded_file.delete()
        except:
            pass
