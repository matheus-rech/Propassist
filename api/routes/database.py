
from fastapi import APIRouter
from api.services.dify import create_dify_client
from model.response import ApiResponse

router = APIRouter(
    prefix="",
    tags=["database"],
)

@router.post("/list_knowlegde_datasets", response_model=ApiResponse[...])
async def list_knowlegde_datasets():
    dify = await create_dify_client()