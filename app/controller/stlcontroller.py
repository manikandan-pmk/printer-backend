import os
from pathlib import Path
from fastapi import HTTPException
from fastapi.responses import FileResponse


BACKEND_DIR = Path(__file__).resolve().parent.parent.parent


STL_DIRECTORY = str(BACKEND_DIR / "app" / "stl_models")

def get_all_stl_files():
    """Reads the directory and returns a list of all .stl filenames."""
    if not os.path.exists(STL_DIRECTORY):
        return {"models": []}
    
    # Filter out anything that isn't an STL file
    files = [f for f in os.listdir(STL_DIRECTORY) if f.lower().endswith('.stl')]
    return {"models": files}

def get_stl_file(file_name: str):
    """Validates and returns a single .stl file as a FileResponse."""
    file_path = os.path.abspath(os.path.join(STL_DIRECTORY, file_name))
    
    # Security check to prevent directory traversal attacks (e.g., passing "../../etc/passwd")
    if not file_path.startswith(os.path.abspath(STL_DIRECTORY)):
        raise HTTPException(status_code=403, detail="Access denied")

    if not os.path.isfile(file_path):
        raise HTTPException(status_code=404, detail="STL file not found")

    return FileResponse(
        path=file_path, 
        media_type="application/vnd.ms-pki.stl", 
        filename=file_name
    )