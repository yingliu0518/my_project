---
name: "rule-engine-config"
description: "Guides rule engine configuration for data processing and calculation rules. Invoke when user needs to configure rules, query data sources, or work with rule dialect/SQL/Python code generation."
---

# 规则引擎配置智能体指南

本SKILL指导模型如何使用规则引擎配置接口，帮助业务人员通过自然语言配置数据处理规则和数值计算规则。

## 一、业务背景

规则引擎配置智能体根据口语化规则描述以及场景信息，通过查询场景的数据源和字段含义，调用规则配置接口配置数据处理规则或数值计算规则，实现数据筛选/推理能力。

**解决问题**：规则引擎配置过于IT化，业务人员使用困难。

## 二、外部依赖接口

### 1. 大模型调用接口

**地址**：`POST https://api.llm.com/v1/chat/completions`

**用途**：用于规划/执行/配置等需要推理任务的地方

**请求参数**：
```json
{
  "model": "GLM5.0",
  "messages": [],
  "temperature": 0,
  "stream": false
}
```

**响应**：OpenAI大模型响应格式

---

### 2. 查询场景数据源接口

**地址**：`POST https://service.com/getRuleInputConfig`

**用途**：查询业务场景下已配置的数据源和规则，根据isDataSrc字段判断：
- `isDataSrc=="0"`：该场景下的数据表
- `isDataSrc=="1"`：该场景下配置的规则

**请求参数**：
```json
{
  "ruleScenId": "3934311",
  "w3Account": "a12345789"
}
```

**响应参数**：
```json
[{
  "inputId": null,
  "isDataSrc": "0",
  "phyTable": "dm_rule",
  "ruleType": null,
  "srcSchema": "",
  "tableOrRuleName": "xxx",
  "fieldInfos": [
    {
      "fieldName": "actual_level",
      "fieldType": "nvarchar2",
      "fieldAnno": "实际任职",
      "fieldAnnoDesc": "实际任职",
      "fieldDesc": "xxx"
    }
  ]
}]
```

---

### 3. 配置规则接口（依赖数据表）- 新建规则

**地址**：`POST https://service.com/insertRule`

**用途**：新建某场景下的规则，绑定数据源表，选择字段，使用规则引擎方言配置规则

**请求参数**：
```json
{
  "w3Account": "a12345789",
  "ruleScenId": "1111",
  "ruleName": "规则名称",
  "ruleIntro": "规则介绍",
  "isVisible": "0",
  "ruleSelfDefined": ["xxxxxx"],
  "ruleType": "0",
  "ruleDesc": "规则描述",
  "ruleCorpus": "",
  "isApplyProj": "Y",
  "ruleInput": [
    {
      "isDimension": "0",
      "isDataSrc": "0",
      "schema": "1",
      "phyTableName": "xxxx",
      "tableNmae": "数据表的名称",
      "fieldName": "amt_rg",
      "fieldType": "numberic",
      "fieldAnno": "金额环比",
      "fieldAnnoDesc": "金额环比",
      "filedDesc": null,
      "isMainTable": "1"
    }
  ]
}
```

**响应参数**：
```json
{
  "data": "success",
  "result": "1000",
  "failedReasonEng": "success",
  "failedReasonCHS": "成功",
  "ruleId": "xxxxxx",
  "ruleSeqId": "xxxxx"
}
```

---

### 4. 配置规则接口（依赖规则）- 新建规则

**地址**：`POST https://service.com/insertRule`

**用途**：基于已有规则的结果数据字段配置新规则

**关键区别**：`isDataSrc: "1"` 表示字段来源于规则结果

**请求参数**：
```json
{
  "w3Account": "a12345789",
  "ruleScenId": "1111",
  "ruleName": "规则名称",
  "ruleIntro": "规则介绍",
  "isVisible": "0",
  "ruleSelfDefined": ["xxxxxx"],
  "ruleType": "0",
  "ruleDesc": "规则描述",
  "ruleCorpus": "",
  "isApplyProj": "Y",
  "ruleInput": [
    {
      "isDimension": "0",
      "isDataSrc": "1",
      "schema": null,
      "phyTableName": null,
      "tableNmae": "规则名称1",
      "fieldName": "filename",
      "fieldType": "nvchar2",
      "fieldAnno": "文件名称",
      "fieldAnnoDesc": "文件名称",
      "filedDesc": null,
      "isMainTable": "0",
      "depRuleId": "ruleidxxxx"
    }
  ]
}
```

---

### 5. 配置规则接口 - 修改规则

**地址**：`POST https://service.com/insertRule`

**用途**：修改已有规则，在入参中新增`ruleId`字段

**请求参数**：与新建规则相同，额外增加：
```json
{
  "ruleId": "需要修改的规则Id"
}
```

---

### 6. 配置规则具体方法的生成接口

**地址**：`POST https://service.com/insertRule`

**用途**：将规则方言转换为具体的SQL或Python代码
- 数据处理规则 → SQL代码生成
- 数据计算规则 → Python代码生成

**请求参数**：
```json
{
  "ruleScenId": "1234",
  "ruleId": ["1111"]
}
```

**响应参数**：
```json
{
  "data": null,
  "result": "1000",
  "failedReasonEng": "success",
  "failedReasonCHS": "成功"
}
```

---

### 7. 规则执行接口

**地址**：`POST https://service.com/followUpReminder`

**用途**：执行已配置的规则，调用SQL或Python代码获取数据

**请求参数**：
```json
{
  "ruleId": "1234",
  "xlsxInfo": [
    {
      "xlsxEdmId": "数据文件的Id",
      "sheetName": "数据文件的SHEET页"
    }
  ],
  "sourceSystem": "PMC_AGENT",
  "filterDesc": ""
}
```

**响应参数**：
```json
{
  "data": {
    "resultEdmId": "数据处理结果文件Id",
    "resultContent": "print输出结果",
    "executeStatus": "success"
  },
  "result": "1000",
  "failedReasonEng": "success",
  "failedReasonCHS": "成功"
}
```

---

## 三、规则类型说明

| ruleType | 类型 | 说明 |
|----------|------|------|
| 0 | 数据处理规则 | 生成SQL代码 |
| 1 | 多模态规则 | - |
| 2 | 计算规则 | 生成Python代码 |

## 四、配置流程

1. **查询数据源**：调用`getRuleInputConfig`获取场景下的数据表和已有规则
2. **选择字段**：根据用户业务诉求选择对应的表和字段
3. **配置规则**：
   - 新建规则：调用`insertRule`（不含ruleId）
   - 修改规则：调用`insertRule`（含ruleId）
4. **生成方法**：调用方法生成接口，将方言转换为SQL/Python代码
5. **执行验证**：调用`followUpReminder`执行规则，验证配置是否成功

## 五、规则方言示例

规则方言是规则引擎能理解的表达方式，用于描述数据处理逻辑。

**示例**：
- 筛选条件：`field_name == 'value'`
- 范围条件：`amount > 1000 AND amount < 5000`
- 聚合操作：`SUM(amount) GROUP BY department`

## 六、注意事项

1. 配置规则前必须先查询数据源，了解可用字段
2. 规则方言需要准确表达业务逻辑
3. 必须执行方法生成接口后，规则才能真正运行
4. 通过执行接口验证规则配置是否成功
5. `isVisible: "0"` 对他人不可见，`"1"` 对他人可见
6. `isApplyProj: "Y"` 表示对单项目生效
