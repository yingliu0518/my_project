import os
import uuid
from datetime import datetime
from typing import Optional

WORKSPACE_BASE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "workspaces")


class WorkspaceManager:
    def __init__(self, base_dir: str = WORKSPACE_BASE_DIR):
        self.base_dir = base_dir
        self._ensure_base_dir()

    def _ensure_base_dir(self):
        if not os.path.exists(self.base_dir):
            os.makedirs(self.base_dir, exist_ok=True)

    def create_workspace(self, task_id: Optional[str] = None) -> str:
        if task_id:
            workspace_name = f"task_{task_id}"
        else:
            workspace_name = f"task_{uuid.uuid4().hex[:8]}"
        
        workspace_path = os.path.join(self.base_dir, workspace_name)
        
        if not os.path.exists(workspace_path):
            os.makedirs(workspace_path, exist_ok=True)
        
        return workspace_path

    def get_plan_file_path(self, workspace_path: str) -> str:
        return os.path.join(workspace_path, "plan.txt")

    def init_plan_file(self, workspace_path: str, user_request: str) -> str:
        plan_file = self.get_plan_file_path(workspace_path)
        
        initial_content = f"""# 规则引擎配置任务计划

## 任务信息
- 创建时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- 工作空间: {workspace_path}

## 用户请求
{user_request}

## 执行计划
| 步骤 | 状态 | 描述 | 结果 |
|------|------|------|------|
| 1 | 待执行 | 查询场景数据源 | - |
| 2 | 待执行 | 分析用户需求选择字段 | - |
| 3 | 待执行 | 配置规则 | - |
| 4 | 待执行 | 生成规则方法 | - |
| 5 | 待执行 | 执行规则验证 | - |

## 执行日志

"""
        with open(plan_file, 'w', encoding='utf-8') as f:
            f.write(initial_content)
        
        return plan_file

    def update_plan_file(self, workspace_path: str, step: int, status: str, description: str, result: str):
        plan_file = self.get_plan_file_path(workspace_path)
        
        if os.path.exists(plan_file):
            with open(plan_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            log_entry = f"""
### 步骤 {step}: {description}
- 状态: {status}
- 时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- 结果: {result}

"""
            with open(plan_file, 'a', encoding='utf-8') as f:
                f.write(log_entry)

    def append_plan(self, workspace_path: str, content: str):
        plan_file = self.get_plan_file_path(workspace_path)
        
        with open(plan_file, 'a', encoding='utf-8') as f:
            f.write(content + "\n")

    def read_plan(self, workspace_path: str) -> str:
        plan_file = self.get_plan_file_path(workspace_path)
        
        if os.path.exists(plan_file):
            with open(plan_file, 'r', encoding='utf-8') as f:
                return f.read()
        return ""


workspace_manager = WorkspaceManager()
