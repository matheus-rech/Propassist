
from fastapi import APIRouter
from api.services.dify import Dataset, create_dify_client
from model.response import ApiResponse

router = APIRouter(
    prefix="",
    tags=["database"],
)

@router.post("/list_knowledge_datasets", response_model=ApiResponse[list[Dataset]])
async def list_knowledge_datasets():
    dify = await create_dify_client()
    datasets = await dify.knowledge.list_datasets()
    return ApiResponse(data=datasets)
