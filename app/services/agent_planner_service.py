import httpx
import json
import os
from typing import Dict, Any, List, Optional
from datetime import datetime

from app.core.config import settings
from app.services.rule_engine_service import rule_engine_service
from app.services.workspace_manager import workspace_manager


SKILL_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 
                           ".trae", "skills", "rule-engine-config", "SKILL.md")


def load_skill_content() -> str:
    if os.path.exists(SKILL_PATH):
        with open(SKILL_PATH, 'r', encoding='utf-8') as f:
            content = f.read()
            if content.startswith('---'):
                parts = content.split('---', 2)
                if len(parts) >= 3:
                    return parts[2].strip()
            return content
    return ""


class AgentPlannerService:
    def __init__(self):
        self.llm_url = settings.LLM_API_URL
        self.model = settings.LLM_MODEL
        self.skill_content = load_skill_content()

    async def call_llm(self, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        payload = {
            "model": self.model,
            "messages": messages,
            "max_tokens": settings.LLM_MAX_TOKENS,
            "temperature": settings.LLM_TEMPERATURE,
            "stream": False
        }
        
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                self.llm_url,
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            return response.json()

    def build_system_prompt(self) -> str:
        return f"""你是一个规则引擎配置智能体。你的任务是根据用户的自然语言描述，配置规则引擎规则。

以下是规则引擎配置的SKILL指南，你需要学习并遵循：

{self.skill_content}

## 你的任务流程

1. **分析用户需求**：理解用户想要监控的场景、字段和条件
2. **查询数据源**：调用getRuleInputConfig获取可用数据表和字段
3. **选择字段**：根据用户需求选择合适的数据表和字段
4. **配置规则**：将用户自然语言转换为规则方言，调用insertRule配置规则
5. **生成方法**：调用方法生成接口，将方言转换为SQL/Python代码
6. **执行验证**：调用followUpReminder执行规则，验证结果是否符合用户需求
7. **迭代优化**：如果结果不符合需求，修改规则并重新执行

## 输出格式

在每一步操作后，你需要输出JSON格式的决策：
```json
{{
  "current_step": "步骤名称",
  "action": "要执行的动作",
  "action_params": {{}},
  "reasoning": "决策理由",
  "next_step": "下一步计划",
  "is_complete": false
}}
```

当任务完成时：
```json
{{
  "current_step": "完成",
  "action": "none",
  "is_complete": true,
  "result": "最终结果描述"
}}
```
"""

    async def process_user_request(
        self,
        project_id: str,
        slots_info: Dict[str, Any],
        task_id: Optional[str],
        user_id: str
    ) -> Dict[str, Any]:
        workspace_path = workspace_manager.create_workspace(task_id)
        
        user_request = f"""
项目ID: {project_id}
用户ID: {user_id}
槽位信息:
- 项目名称: {slots_info.get('project_name', '')}
- 跟催规则: {slots_info.get('follow_up_rule', '')}
- L3场景: {slots_info.get('l3_scenario', '')}
- L4依赖项: {json.dumps(slots_info.get('l4_scenario', []), ensure_ascii=False)}
"""
        
        plan_file = workspace_manager.init_plan_file(workspace_path, user_request)
        
        messages = [
            {"role": "system", "content": self.build_system_prompt()},
            {"role": "user", "content": f"请帮我配置规则引擎规则。{user_request}"}
        ]
        
        max_iterations = 20
        iteration = 0
        created_rule_id = None
        
        while iteration < max_iterations:
            iteration += 1
            
            try:
                llm_response = await self.call_llm(messages)
                assistant_content = llm_response.get("choices", [{}])[0].get("message", {}).get("content", "")
                
                messages.append({"role": "assistant", "content": assistant_content})
                
                try:
                    decision = json.loads(assistant_content)
                except json.JSONDecodeError:
                    decision = {"raw_content": assistant_content}
                
                workspace_manager.append_plan(workspace_path, f"\n### 迭代 {iteration}\n{assistant_content}\n")
                
                if decision.get("is_complete", False):
                    return {
                        "code": 200,
                        "status": "完成",
                        "workspace": workspace_path,
                        "result": decision.get("result", "任务完成")
                    }
                
                action = decision.get("action", "")
                action_params = decision.get("action_params", {})
                
                if action == "getRuleInputConfig":
                    result = await rule_engine_service.get_rule_input_config(
                        rule_scen_id=action_params.get("ruleScenId", project_id),
                        w3_account=action_params.get("w3Account", user_id)
                    )
                    messages.append({"role": "user", "content": f"查询数据源结果：\n{json.dumps(result, ensure_ascii=False, indent=2)}"})
                    
                elif action == "insertRule":
                    result = await rule_engine_service.insert_rule(
                        w3_account=user_id,
                        rule_scen_id=project_id,
                        rule_name=action_params.get("ruleName", ""),
                        rule_intro=action_params.get("ruleIntro", ""),
                        rule_self_defined=action_params.get("ruleSelfDefined", []),
                        rule_type=action_params.get("ruleType", "0"),
                        rule_desc=action_params.get("ruleDesc", ""),
                        rule_input=action_params.get("ruleInput", []),
                        rule_id=task_id
                    )
                    if result.get("result") == "1000":
                        created_rule_id = result.get("ruleId")
                    messages.append({"role": "user", "content": f"配置规则结果：\n{json.dumps(result, ensure_ascii=False, indent=2)}"})
                    
                elif action == "generateRuleMethod":
                    if created_rule_id:
                        result = await rule_engine_service.generate_rule_method(
                            rule_scen_id=project_id,
                            rule_ids=[created_rule_id]
                        )
                        messages.append({"role": "user", "content": f"生成方法结果：\n{json.dumps(result, ensure_ascii=False, indent=2)}"})
                    
                elif action == "executeRule":
                    if created_rule_id:
                        result = await rule_engine_service.execute_rule(
                            rule_id=created_rule_id,
                            xlsx_info=action_params.get("xlsxInfo"),
                            filter_desc=action_params.get("filterDesc", "")
                        )
                        messages.append({"role": "user", "content": f"执行规则结果：\n{json.dumps(result, ensure_ascii=False, indent=2)}"})
                        
                        if result.get("result") == "1000" and result.get("data", {}).get("executeStatus") == "success":
                            messages.append({"role": "user", "content": "规则执行成功！请验证结果是否符合用户需求，如果符合请标记任务完成。"})
                
                else:
                    messages.append({"role": "user", "content": "请继续执行下一步操作。"})
                    
            except Exception as e:
                error_msg = f"执行出错: {str(e)}"
                workspace_manager.append_plan(workspace_path, f"\n错误: {error_msg}\n")
                messages.append({"role": "user", "content": error_msg})
        
        return {
            "code": 200,
            "status": "创建中...",
            "workspace": workspace_path,
            "message": "任务正在处理中，已达到最大迭代次数"
        }


agent_planner_service = AgentPlannerService()
