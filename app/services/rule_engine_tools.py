from typing import Dict, Any, List, Optional
from app.services.rule_engine_service import rule_engine_service


class RuleEngineTools:
    """
    规则引擎工具集 - 渐进式披露设计
    每个工具返回API说明和执行结果，模型按需调用
    """
    
    @staticmethod
    def get_tool_definitions() -> List[Dict[str, Any]]:
        return [
            {
                "type": "function",
                "function": {
                    "name": "query_data_source",
                    "description": "查询场景数据源，获取可用数据表和字段信息。返回数据表列表、字段名称、字段类型和字段含义。",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "rule_scen_id": {
                                "type": "string",
                                "description": "业务场景ID"
                            },
                            "w3_account": {
                                "type": "string",
                                "description": "用户账号"
                            }
                        },
                        "required": ["rule_scen_id", "w3_account"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "create_rule",
                    "description": "新建规则。将用户自然语言转换为规则方言并配置规则。返回规则ID和配置结果。",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "rule_scen_id": {"type": "string", "description": "业务场景ID"},
                            "rule_name": {"type": "string", "description": "规则名称"},
                            "rule_intro": {"type": "string", "description": "规则介绍"},
                            "rule_type": {"type": "string", "enum": ["0", "1", "2"], "description": "0=数据处理规则(SQL), 1=多模态规则, 2=计算规则(Python)"},
                            "rule_self_defined": {"type": "array", "items": {"type": "string"}, "description": "规则方言，如 ['field1 == \"value\"', 'field2 > 100']"},
                            "rule_desc": {"type": "string", "description": "规则描述"},
                            "rule_input": {
                                "type": "array",
                                "items": {"type": "object"},
                                "description": "规则依赖的字段数组"
                            },
                            "w3_account": {"type": "string", "description": "用户账号"},
                            "is_visible": {"type": "string", "enum": ["0", "1"], "description": "0=对他人不可见, 1=对他人可见"}
                        },
                        "required": ["rule_scen_id", "rule_name", "rule_type", "rule_self_defined", "rule_input", "w3_account"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "update_rule",
                    "description": "修改已有规则。参数与create_rule相同，额外需要rule_id。",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "rule_id": {"type": "string", "description": "需要修改的规则ID"},
                            "rule_scen_id": {"type": "string", "description": "业务场景ID"},
                            "rule_name": {"type": "string", "description": "规则名称"},
                            "rule_type": {"type": "string", "enum": ["0", "1", "2"]},
                            "rule_self_defined": {"type": "array", "items": {"type": "string"}},
                            "rule_input": {"type": "array", "items": {"type": "object"}},
                            "w3_account": {"type": "string"}
                        },
                        "required": ["rule_id", "rule_scen_id", "rule_name", "rule_type", "rule_self_defined", "rule_input", "w3_account"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "generate_method",
                    "description": "生成规则方法。将规则方言转换为SQL或Python代码。ruleType=0生成SQL，ruleType=2生成Python。",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "rule_scen_id": {"type": "string", "description": "场景ID"},
                            "rule_ids": {"type": "array", "items": {"type": "string"}, "description": "需要生成方法的规则ID列表"}
                        },
                        "required": ["rule_scen_id", "rule_ids"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "execute_rule",
                    "description": "执行规则，验证配置是否正确。返回执行结果数据。",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "rule_id": {"type": "string", "description": "需要执行的规则ID"},
                            "xlsx_info": {"type": "array", "items": {"type": "object"}, "description": "数据文件信息(计算规则用)"},
                            "filter_desc": {"type": "string", "description": "过滤条件描述"}
                        },
                        "required": ["rule_id"]
                    }
                }
            }
        ]

    @staticmethod
    async def query_data_source(rule_scen_id: str, w3_account: str) -> Dict[str, Any]:
        result = await rule_engine_service.get_rule_input_config(rule_scen_id, w3_account)
        
        data_sources = [item for item in result if item.get("isDataSrc") == "0"]
        existing_rules = [item for item in result if item.get("isDataSrc") == "1"]
        
        return {
            "success": True,
            "data_sources": [
                {
                    "table_name": ds.get("tableOrRuleName"),
                    "phy_table": ds.get("phyTable"),
                    "fields": [
                        {
                            "name": f.get("fieldName"),
                            "type": f.get("fieldType"),
                            "description": f.get("fieldAnno")
                        }
                        for f in ds.get("fieldInfos", [])
                    ]
                }
                for ds in data_sources
            ],
            "existing_rules": [
                {
                    "rule_name": r.get("tableOrRuleName"),
                    "rule_type": r.get("ruleType"),
                    "fields": [f.get("fieldName") for f in r.get("fieldInfos", [])]
                }
                for r in existing_rules
            ],
            "hint": "请根据用户需求选择合适的数据表和字段，然后调用create_rule工具配置规则。"
        }

    @staticmethod
    async def create_rule(
        rule_scen_id: str,
        rule_name: str,
        rule_type: str,
        rule_self_defined: List[str],
        rule_input: List[Dict[str, Any]],
        w3_account: str,
        rule_intro: str = "",
        rule_desc: str = "",
        is_visible: str = "0"
    ) -> Dict[str, Any]:
        result = await rule_engine_service.insert_rule(
            w3_account=w3_account,
            rule_scen_id=rule_scen_id,
            rule_name=rule_name,
            rule_intro=rule_intro,
            rule_self_defined=rule_self_defined,
            rule_type=rule_type,
            rule_desc=rule_desc,
            rule_input=rule_input,
            is_visible=is_visible
        )
        
        if result.get("result") == "1000":
            return {
                "success": True,
                "rule_id": result.get("ruleId"),
                "rule_seq_id": result.get("ruleSeqId"),
                "message": "规则创建成功",
                "next_step": "请调用generate_method工具生成规则方法，然后调用execute_rule验证规则。"
            }
        else:
            return {
                "success": False,
                "error": result.get("failedReasonCHS", "未知错误"),
                "hint": "请检查规则参数是否正确，特别是rule_self_defined规则方言格式。"
            }

    @staticmethod
    async def update_rule(
        rule_id: str,
        rule_scen_id: str,
        rule_name: str,
        rule_type: str,
        rule_self_defined: List[str],
        rule_input: List[Dict[str, Any]],
        w3_account: str,
        **kwargs
    ) -> Dict[str, Any]:
        result = await rule_engine_service.insert_rule(
            w3_account=w3_account,
            rule_scen_id=rule_scen_id,
            rule_name=rule_name,
            rule_intro=kwargs.get("rule_intro", ""),
            rule_self_defined=rule_self_defined,
            rule_type=rule_type,
            rule_desc=kwargs.get("rule_desc", ""),
            rule_input=rule_input,
            rule_id=rule_id
        )
        
        if result.get("result") == "1000":
            return {
                "success": True,
                "rule_id": result.get("ruleId"),
                "message": "规则修改成功",
                "next_step": "请调用generate_method重新生成规则方法。"
            }
        else:
            return {
                "success": False,
                "error": result.get("failedReasonCHS", "未知错误")
            }

    @staticmethod
    async def generate_method(rule_scen_id: str, rule_ids: List[str]) -> Dict[str, Any]:
        result = await rule_engine_service.generate_rule_method(rule_scen_id, rule_ids)
        
        if result.get("result") == "1000":
            return {
                "success": True,
                "message": "规则方法生成成功，已生成SQL或Python代码",
                "next_step": "请调用execute_rule执行规则验证结果。"
            }
        else:
            return {
                "success": False,
                "error": result.get("failedReasonCHS", "方法生成失败")
            }

    @staticmethod
    async def execute_rule(
        rule_id: str,
        xlsx_info: Optional[List[Dict[str, str]]] = None,
        filter_desc: str = ""
    ) -> Dict[str, Any]:
        result = await rule_engine_service.execute_rule(rule_id, xlsx_info, filter_desc)
        
        if result.get("result") == "1000":
            data = result.get("data", {})
            return {
                "success": True,
                "execute_status": data.get("executeStatus"),
                "result_edm_id": data.get("resultEdmId"),
                "result_content": data.get("resultContent"),
                "message": "规则执行成功",
                "hint": "请检查执行结果是否符合用户需求。如果不符合，可以调用update_rule修改规则。"
            }
        else:
            return {
                "success": False,
                "error": result.get("failedReasonCHS", "执行失败"),
                "hint": "请检查规则配置是否正确，或调用update_rule修改规则。"
            }


rule_engine_tools = RuleEngineTools()
