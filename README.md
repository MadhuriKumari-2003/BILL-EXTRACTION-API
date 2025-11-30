# Bill Extraction API

This project implements an API to extract line item details from bills/invoices using Google Gemini 2.0 Flash. It accepts a URL to a document (PDF or Image), processes it, and returns the extracted line items in a structured JSON format.

## Features

-   **Multimodal Extraction**: Uses Gemini 2.0 Flash to process both Images and PDFs directly.
-   **Structured Output**: Returns data in a strict JSON schema as required.
-   **Duplicate Handling**: Explicitly instructed to avoid double-counting totals and sub-totals.
-   **FastAPI**: High-performance, easy-to-use API framework.

## Prerequisites

-   Python 3.8+
-   Google Gemini API Key

## Setup

1.  **Clone the repository** (if applicable) or navigate to the project directory.

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Set API Key**:
    Create a `.env` file in the project root directory and add your API key:
    ```env
    GEMINI_API_KEY=your_api_key_here
    ```

## Running the Application

Start the server using `uvicorn`:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`.

## API Documentation

### Endpoint: `POST /extract-bill-data`

Extracts line items from the provided document URL.

**Request Body**:
```json
{
    "document": "https://example.com/path/to/invoice.pdf"
}
```

**Response Schema**:
```json
{
    "is_success": true,
    "token_usage": {
        "total_tokens": 1500,
        "input_tokens": 1200,
        "output_tokens": 300
    },
    "data": {
        "pagewise_line_items": [
            {
                "page_no": "1",
                "page_type": "Bill Detail",
                "bill_items": [
                    {
                        "item_name": "Widget A",
                        "item_amount": 100.00,
                        "item_rate": 10.00,
                        "item_quantity": 10.0
                    }
                ]
            }
        ],
        "total_item_count": 1
    }
}
```


## Project Structure

-   `main.py`: FastAPI application entry point.
-   `extractor.py`: Logic for interacting with Google Gemini API.
-   `models.py`: Pydantic models for request/response schemas.
-   `utils.py`: Utility functions for file downloading.
-   `requirements.txt`: Project dependencies.
