import httpx
import json
from typing import Dict, Any, List, Optional

from app.core.config import settings
from app.services.rule_engine_tools import rule_engine_tools
from app.services.workspace_manager import workspace_manager


class AgentPlannerService:
    def __init__(self):
        self.llm_url = settings.LLM_API_URL
        self.model = settings.LLM_MODEL

    async def call_llm(self, messages: List[Dict[str, str]], tools: List[Dict] = None) -> Dict[str, Any]:
        payload = {
            "model": self.model,
            "messages": messages,
            "max_tokens": settings.LLM_MAX_TOKENS,
            "temperature": settings.LLM_TEMPERATURE,
            "stream": False
        }
        
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"
        
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                self.llm_url,
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            return response.json()

    def build_system_prompt(self) -> str:
        return """你是一个规则引擎配置智能体。你的任务是根据用户的自然语言描述，配置规则引擎规则。

## 你的能力
你可以使用以下工具来完成任务：
- query_data_source: 查询场景数据源，获取可用数据表和字段
- create_rule: 新建规则
- update_rule: 修改已有规则
- generate_method: 生成规则方法（SQL或Python代码）
- execute_rule: 执行规则验证结果

## 配置流程
1. 先调用query_data_source了解可用数据
2. 根据用户需求选择字段，调用create_rule配置规则
3. 调用generate_method生成代码
4. 调用execute_rule验证结果
5. 如果结果不符合需求，调用update_rule修改并重新执行

## 规则类型
- ruleType=0: 数据处理规则，生成SQL代码
- ruleType=1: 多模态规则
- ruleType=2: 计算规则，生成Python代码

## 规则方言示例
- 筛选条件: ["field_name == 'value'"]
- 范围条件: ["amount > 1000", "amount < 5000"]
- 组合条件: ["status == 'completed'", "type == 'A'"]

## 重要提示
- 每次只调用一个工具
- 根据工具返回结果决定下一步
- 如果执行结果不符合用户需求，修改规则后重新执行
- 完成后回复: 任务完成，规则配置成功"""

    async def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        tool_map = {
            "query_data_source": rule_engine_tools.query_data_source,
            "create_rule": rule_engine_tools.create_rule,
            "update_rule": rule_engine_tools.update_rule,
            "generate_method": rule_engine_tools.generate_method,
            "execute_rule": rule_engine_tools.execute_rule
        }
        
        if tool_name in tool_map:
            func = tool_map[tool_name]
            if tool_name == "query_data_source":
                return await func(
                    rule_scen_id=arguments.get("rule_scen_id"),
                    w3_account=arguments.get("w3_account")
                )
            elif tool_name == "create_rule":
                return await func(
                    rule_scen_id=arguments.get("rule_scen_id"),
                    rule_name=arguments.get("rule_name"),
                    rule_type=arguments.get("rule_type"),
                    rule_self_defined=arguments.get("rule_self_defined", []),
                    rule_input=arguments.get("rule_input", []),
                    w3_account=arguments.get("w3_account"),
                    rule_intro=arguments.get("rule_intro", ""),
                    rule_desc=arguments.get("rule_desc", ""),
                    is_visible=arguments.get("is_visible", "0")
                )
            elif tool_name == "update_rule":
                return await func(
                    rule_id=arguments.get("rule_id"),
                    rule_scen_id=arguments.get("rule_scen_id"),
                    rule_name=arguments.get("rule_name"),
                    rule_type=arguments.get("rule_type"),
                    rule_self_defined=arguments.get("rule_self_defined", []),
                    rule_input=arguments.get("rule_input", []),
                    w3_account=arguments.get("w3_account")
                )
            elif tool_name == "generate_method":
                return await func(
                    rule_scen_id=arguments.get("rule_scen_id"),
                    rule_ids=arguments.get("rule_ids", [])
                )
            elif tool_name == "execute_rule":
                return await func(
                    rule_id=arguments.get("rule_id"),
                    xlsx_info=arguments.get("xlsx_info"),
                    filter_desc=arguments.get("filter_desc", "")
                )
        
        return {"success": False, "error": f"未知工具: {tool_name}"}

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
            {"role": "user", "content": f"请帮我配置规则引擎规则。\n{user_request}\n\n场景ID: {project_id}\n用户账号: {user_id}"}
        ]
        
        tools = rule_engine_tools.get_tool_definitions()
        
        max_iterations = 20
        iteration = 0
        created_rule_id = None
        
        while iteration < max_iterations:
            iteration += 1
            
            try:
                llm_response = await self.call_llm(messages, tools)
                choice = llm_response.get("choices", [{}])[0]
                message = choice.get("message", {})
                
                if message.get("content"):
                    messages.append({"role": "assistant", "content": message["content"]})
                    workspace_manager.append_plan(workspace_path, f"\n### 迭代 {iteration}\n{message['content']}\n")
                    
                    if "任务完成" in message["content"] or "配置成功" in message["content"]:
                        return {
                            "code": 200,
                            "status": "完成",
                            "workspace": workspace_path,
                            "rule_id": created_rule_id,
                            "result": message["content"]
                        }
                
                if message.get("tool_calls"):
                    for tool_call in message["tool_calls"]:
                        tool_name = tool_call["function"]["name"]
                        arguments = json.loads(tool_call["function"]["arguments"])
                        
                        workspace_manager.append_plan(workspace_path, f"\n调用工具: {tool_name}\n参数: {json.dumps(arguments, ensure_ascii=False)}\n")
                        
                        tool_result = await self.execute_tool(tool_name, arguments)
                        
                        if tool_name == "create_rule" and tool_result.get("success"):
                            created_rule_id = tool_result.get("rule_id")
                        
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call["id"],
                            "content": json.dumps(tool_result, ensure_ascii=False)
                        })
                        
                        workspace_manager.append_plan(workspace_path, f"\n结果: {json.dumps(tool_result, ensure_ascii=False)}\n")
                        
                        if tool_result.get("success") and tool_name == "execute_rule":
                            if tool_result.get("execute_status") == "success":
                                messages.append({"role": "user", "content": "规则执行成功！请确认结果是否符合用户需求，如果符合请说明任务完成。"})
                    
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
