from pydantic import BaseModel
from typing import Optional, List, Dict, Any


class SlotsInfo(BaseModel):
    id: Optional[int] = None
    l1_monitor_scene: Optional[str] = None
    l2_follow_up_way: Optional[str] = None
    l3_extension_definition: Optional[str] = None
    l4_extension_definition: Optional[str] = None
    follow_up_rule_prompt: Optional[str] = None
    follow_up_template_text_style: Optional[str] = None
    follow_up_temlate_prompt: Optional[str] = None
    optional_feedback_method: Optional[str] = None
    follow_up_setting_frequency: Optional[str] = None
    follow_up_setting_person: Optional[str] = None
    follow_up_setting_method: Optional[str] = None

    class Config:
        from_attributes = True


class ParseRequest(BaseModel):
    query: str
    slots_info: SlotsInfo


class ParseResponseData(BaseModel):
    sessionId: str
    monitorName: str
    followUpMethod: str
    dependencyRelationShip: Dict[str, List[str]]
    followUpRule: List[str]
    followUpMessageTemplate: List[str]
    followUpFrequency: str
    followUpPerson: str
    followUpTools: List[str]


class ParseResponse(BaseModel):
    code: int
    data: ParseResponseData


class L4ScenarioItem(BaseModel):
    name: str
    must: int


class RuleConfigSlotsInfo(BaseModel):
    project_name: Optional[str] = None
    follow_up_rule: Optional[str] = None
    l3_scenario: Optional[str] = None
    l4_scenario: Optional[List[L4ScenarioItem]] = None


class RuleConfigRequest(BaseModel):
    projectId: str
    slotsInfo: RuleConfigSlotsInfo
    taskId: Optional[str] = None
    userId: str


class RuleConfigResponse(BaseModel):
    code: int
    status: str
