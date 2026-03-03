from fastapi import APIRouter
from app.api.v1 import agent, rule_config

api_router = APIRouter()
api_router.include_router(agent.router)
api_router.include_router(rule_config.router)
