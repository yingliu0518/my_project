from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import api_router
from app.core.config import settings

app = FastAPI(
    title="交互智能体",
    description="智能体后端服务API - 自然语言解析模板生成",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.get("/")
async def root():
    return {"message": "交互智能体API服务正在运行", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
