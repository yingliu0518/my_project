from fastapi import APIRouter, HTTPException
import asyncio

from app.schemas import RuleConfigRequest, RuleConfigResponse
from app.services.agent_planner_service import agent_planner_service

router = APIRouter(prefix="/api/v1/agent", tags=["智能体配置"])


@router.post("/confirm", response_model=RuleConfigResponse)
async def confirm_rule_config(request: RuleConfigRequest):
    try:
        result = await agent_planner_service.process_user_request(
            project_id=request.projectId,
            slots_info=request.slotsInfo.model_dump(),
            task_id=request.taskId,
            user_id=request.userId
        )
        
        return RuleConfigResponse(
            code=result.get("code", 200),
            status=result.get("status", "创建中...")
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
