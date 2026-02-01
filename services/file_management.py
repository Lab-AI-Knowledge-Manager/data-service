import os
import shutil
import httpx
from fastapi import UploadFile

def save_upload_file(upload_file: UploadFile, destination: str) -> str:
    """
    Save an uploaded file to the destination path.
    """
    try:
        with open(destination, "wb") as buffer:
            shutil.copyfileobj(upload_file.file, buffer)
        return destination
    finally:
        upload_file.file.close()

async def download_file(url: str, destination: str) -> str:
    """
    Download a file from a URL to the destination path.
    """
    async with httpx.AsyncClient() as client:
        response = await client.get(url, follow_redirects=True)
        response.raise_for_status()
        
        with open(destination, "wb") as f:
            async for chunk in response.aiter_bytes():
                f.write(chunk)
    
    return destination

def get_doc_id_from_path(path: str) -> str:
    """
    Extracts the document ID (JSON filename) from a raw PDF file path.
    
    The doc_id is expected to be the filename of the PDF with the extension 
    changed to .json.
    
    Args:
        path: The full path to the PDF file (e.g., /path/to/paper.pdf)
        
    Returns:
        The corresponding JSON filename (e.g., paper.json)
    """
    if not path:
        return ""
        
    filename = os.path.basename(path)
    base_name = os.path.splitext(filename)[0]
    return f"{base_name}.json"
