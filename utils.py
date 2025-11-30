import requests
import mimetypes
import os
from urllib.parse import urlparse

def download_file(url: str, save_path: str) -> str:
    """
    Downloads a file from a URL to the specified path.
    Returns the mime type of the file.
    """
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        with open(save_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        # Determine mime type
        content_type = response.headers.get('Content-Type')
        if not content_type:
            mime_type, _ = mimetypes.guess_type(save_path)
            return mime_type or 'application/octet-stream'
        
        return content_type.split(';')[0]
    except Exception as e:
        raise Exception(f"Failed to download file: {str(e)}")

def get_mime_type(file_path: str) -> str:
    mime_type, _ = mimetypes.guess_type(file_path)
    return mime_type or 'application/octet-stream'
