import logging
import sys
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi import APIRouter

from api.routes.completion import router as completion_router
from api.routes.external_tool import initialize_mcp_session, router as external_tool_router
from api.routes.database import router as database_router

load_dotenv()

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s",
    stream=sys.stdout
)

api_router = APIRouter()
api_router.include_router(completion_router)
api_router.include_router(external_tool_router)
api_router.include_router(database_router)

app = FastAPI()

app.include_router(
    api_router,
    prefix="/api/v1",
)

@app.on_event("startup")
async def on_startup():
    await initialize_mcp_session()

@app.get("/api/v1/greeting")
def greeting():
    return "hello!"