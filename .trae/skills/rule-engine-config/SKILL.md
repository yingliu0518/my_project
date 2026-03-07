---
name: "rule-engine-config"
description: "Guides rule engine configuration. Invoke when user needs to configure rules or query data sources. Use tools to get API details on demand."
---

# 规则引擎配置智能体

## 概述
帮助业务人员通过自然语言配置数据处理规则和数值计算规则。

## 配置流程
1. 查询数据源 → 2. 选择字段 → 3. 配置规则 → 4. 生成方法 → 5. 执行验证

## 可用工具

| 工具名 | 用途 | 何时使用 |
|--------|------|----------|
| `query_data_source` | 查询场景数据源 | 需要了解可用数据表和字段时 |
| `create_rule` | 新建规则 | 需要配置新规则时 |
| `update_rule` | 修改规则 | 需要修改已有规则时 |
| `generate_method` | 生成规则方法 | 规则配置完成后，需要生成SQL/Python代码 |
| `execute_rule` | 执行规则 | 需要验证规则是否正确时 |

## 规则类型
- `ruleType=0`: 数据处理规则 → 生成SQL
- `ruleType=1`: 多模态规则
- `ruleType=2`: 计算规则 → 生成Python

## 使用方式
调用工具时会返回该API的详细参数说明和执行结果。请根据返回信息进行下一步操作。
