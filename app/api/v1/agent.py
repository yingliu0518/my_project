from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db, BusinessSceneTemplate
from app.schemas import ParseRequest, ParseResponse, ParseResponseData
from app.services.llm_service import llm_service

router = APIRouter(prefix="/api/v1/agent", tags=["智能体配置"])


@router.post("/config/parse", response_model=ParseResponse)
async def parse_config(request: ParseRequest, db: AsyncSession = Depends(get_db)):
    slots_info_dict = request.slots_info.model_dump()
    
    if request.slots_info.id:
        result = await db.execute(
            select(BusinessSceneTemplate).where(
                BusinessSceneTemplate.id == request.slots_info.id,
                BusinessSceneTemplate.is_deleted == False
            )
        )
        db_template = result.scalar_one_or_none()
        if db_template:
            slots_info_dict = {
                "id": db_template.id,
                "l1_monitor_scene": db_template.l1_monitor_scene,
                "l2_follow_up_way": db_template.l2_follow_up_way,
                "l3_extension_definition": db_template.l3_extension_definition,
                "l4_extension_definition": db_template.l4_extension_definition,
                "follow_up_rule_prompt": db_template.follow_up_rule_prompt,
                "follow_up_template_text_style": db_template.follow_up_template_text_style,
                "follow_up_temlate_prompt": db_template.follow_up_temlate_prompt,
                "optional_feedback_method": db_template.optional_feedback_method,
                "follow_up_setting_frequency": db_template.follow_up_setting_frequency,
                "follow_up_setting_person": db_template.follow_up_setting_person,
                "follow_up_setting_method": db_template.follow_up_setting_method,
            }
    
    parsed_data = await llm_service.parse_query(request.query, slots_info_dict)
    
    return ParseResponse(
        code=200,
        data=ParseResponseData(**parsed_data)
    )
