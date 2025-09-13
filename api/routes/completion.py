from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from model.completion import AskCompletionRequest, AskCompletionResponse
from model.response import ApiResponse

router = APIRouter(
    prefix="",
    tags=["completion"],
)

@router.post("/completion", response_model=ApiResponse[AskCompletionResponse])
async def ask_completion(
    data: AskCompletionRequest
):
    pass