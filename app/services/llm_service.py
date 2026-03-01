import httpx
import json
import uuid
from typing import Dict, Any, List

from app.core.config import settings


class LLMService:
    def __init__(self):
        self.api_url = settings.LLM_API_URL
        self.model = settings.LLM_MODEL
        self.max_tokens = settings.LLM_MAX_TOKENS
        self.temperature = settings.LLM_TEMPERATURE

    async def chat_completion(self, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        payload = {
            "model": self.model,
            "messages": messages,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "stream": False
        }
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                self.api_url,
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            return response.json()

    def build_parse_prompt(self, query: str, slots_info: Dict[str, Any]) -> str:
        prompt = f"""你是一个智能体配置解析助手。请根据用户的自然语言输入和槽位信息，解析并生成结构化的配置数据。

用户输入：
{query}

槽位信息：
{json.dumps(slots_info, ensure_ascii=False, indent=2)}

请解析用户输入，提取以下信息并以JSON格式返回：
1. monitorName: L1监控场景名称
2. followUpMethod: L2跟催方式
3. dependencyRelationShip: L3活动与L4依赖项的关系，格式为 {{L3活动: [L4依赖项列表]}}
4. followUpRule: 跟催规则列表，对L4指标的自然语言描述
5. followUpMessageTemplate: 跟催消息模板列表
6. followUpFrequency: 跟催频率的自然语言描述
7. followUpPerson: 被跟催人信息
8. followUpTools: 跟催工具列表，如 ["welink", "wechat", "email"]

请只返回JSON格式的数据，不要包含其他说明文字。
"""
        return prompt

    async def parse_query(self, query: str, slots_info: Dict[str, Any]) -> Dict[str, Any]:
        session_id = str(uuid.uuid4())
        
        prompt = self.build_parse_prompt(query, slots_info)
        messages = [{"role": "user", "content": prompt}]
        
        try:
            response = await self.chat_completion(messages)
            content = response.get("choices", [{}])[0].get("message", {}).get("content", "{}")
            
            result = json.loads(content)
            result["sessionId"] = session_id
            
            return {
                "sessionId": session_id,
                "monitorName": result.get("monitorName", slots_info.get("l1_monitor_scene", "")),
                "followUpMethod": result.get("followUpMethod", slots_info.get("l2_follow_up_way", "")),
                "dependencyRelationShip": result.get("dependencyRelationShip", {}),
                "followUpRule": result.get("followUpRule", []),
                "followUpMessageTemplate": result.get("followUpMessageTemplate", []),
                "followUpFrequency": result.get("followUpFrequency", slots_info.get("follow_up_setting_frequency", "")),
                "followUpPerson": result.get("followUpPerson", slots_info.get("follow_up_setting_person", "")),
                "followUpTools": result.get("followUpTools", [])
            }
        except Exception as e:
            return {
                "sessionId": session_id,
                "monitorName": slots_info.get("l1_monitor_scene", ""),
                "followUpMethod": slots_info.get("l2_follow_up_way", ""),
                "dependencyRelationShip": {},
                "followUpRule": [],
                "followUpMessageTemplate": [],
                "followUpFrequency": slots_info.get("follow_up_setting_frequency", ""),
                "followUpPerson": slots_info.get("follow_up_setting_person", ""),
                "followUpTools": [],
                "error": str(e)
            }


llm_service = LLMService()
