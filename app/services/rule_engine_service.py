import httpx
import json
from typing import Dict, Any, List, Optional

from app.core.config import settings


class RuleEngineService:
    def __init__(self):
        self.base_url = "https://service.com"
        self.timeout = 60.0

    async def get_rule_input_config(self, rule_scen_id: str, w3_account: str) -> List[Dict[str, Any]]:
        url = f"{self.base_url}/getRuleInputConfig"
        payload = {
            "ruleScenId": rule_scen_id,
            "w3Account": w3_account
        }
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            return response.json()

    async def insert_rule(
        self,
        w3_account: str,
        rule_scen_id: str,
        rule_name: str,
        rule_intro: str,
        rule_self_defined: List[str],
        rule_type: str,
        rule_desc: str,
        rule_input: List[Dict[str, Any]],
        is_visible: str = "0",
        is_apply_proj: str = "Y",
        rule_corpus: str = "",
        rule_id: Optional[str] = None
    ) -> Dict[str, Any]:
        url = f"{self.base_url}/insertRule"
        payload = {
            "w3Account": w3_account,
            "ruleScenId": rule_scen_id,
            "ruleName": rule_name,
            "ruleIntro": rule_intro,
            "isVisible": is_visible,
            "ruleSelfDefined": rule_self_defined,
            "ruleType": rule_type,
            "ruleDesc": rule_desc,
            "ruleCorpus": rule_corpus,
            "isApplyProj": is_apply_proj,
            "ruleInput": rule_input
        }
        if rule_id:
            payload["ruleId"] = rule_id
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            return response.json()

    async def generate_rule_method(self, rule_scen_id: str, rule_ids: List[str]) -> Dict[str, Any]:
        url = f"{self.base_url}/insertRule"
        payload = {
            "ruleScenId": rule_scen_id,
            "ruleId": rule_ids
        }
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            return response.json()

    async def execute_rule(
        self,
        rule_id: str,
        xlsx_info: Optional[List[Dict[str, str]]] = None,
        filter_desc: str = ""
    ) -> Dict[str, Any]:
        url = f"{self.base_url}/followUpReminder"
        payload = {
            "ruleId": rule_id,
            "xlsxInfo": xlsx_info or [],
            "sourceSystem": "PMC_AGENT",
            "filterDesc": filter_desc
        }
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            return response.json()


rule_engine_service = RuleEngineService()
