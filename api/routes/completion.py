from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, logger

from api.services.completion import LLMClient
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
    llm = LLMClient()
    res = await llm.complete_all(data.content.context.current_line, data.options)
    return ApiResponse(
        isError=not res['success'],
        message=res['message'],
        data=AskCompletionResponse(
            response=res["completion"]
        )
    )