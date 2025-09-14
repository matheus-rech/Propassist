from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, logger

from api.services.completion import LLMClient
from model.completion import AskCompletionRequest, AskCompletionResponse
from model.response import ApiResponse

router = APIRouter(
    prefix="",
    tags=["completion"],
)


@router.post("/completion", response_model=ApiResponse[AskCompletionResponse])
async def ask_completion(data: AskCompletionRequest):
    llm = LLMClient()
    try:
        res = await llm.complete_all(
            target=data.content.context.current_line,
            query=data.content.query,
            option=data.options,
            verbose=True,
        )
        return ApiResponse(
            isError=False,
            message=res["message"],
            data=AskCompletionResponse(content=res["completion"], type=res["type"]),
        )
    except Exception as ex:
        return ApiResponse(
            isError=True,
            message=str(ex),
            data=AskCompletionResponse(content=None, type="error"),
        )
