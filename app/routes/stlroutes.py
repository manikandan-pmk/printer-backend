from fastapi import APIRouter
from app.controller import stlcontroller as models_controller

# Create a dedicated router for 3D model endpoints
router = APIRouter()

@router.get("/")
async def list_models():
    """
    GET /api/models/
    Returns a JSON list of all available STL files.
    """
    return models_controller.get_all_stl_files()

@router.get("/{file_name}")
async def fetch_model(file_name: str):
    """
    GET /api/models/{file_name}
    Returns the actual binary STL file.
    """
    return models_controller.get_stl_file(file_name)