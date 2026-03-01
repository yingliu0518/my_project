#!/bin/bash

echo "=== 交互智能体项目初始化脚本 ==="

cd "$(dirname "$0")"

if [ ! -d "venv" ]; then
    echo "创建Python虚拟环境..."
    python3.11 -m venv venv
fi

echo "激活虚拟环境..."
source venv/bin/activate

echo "安装依赖..."
pip install -r requirements.txt

echo "设置环境变量..."
if [ -f ".env" ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

echo "初始化数据库..."
python -c "from app.database import init_db; import asyncio; asyncio.run(init_db())"

echo "写入测试数据..."
python -c "from app.init_data import init_test_data; import asyncio; asyncio.run(init_test_data())"

echo "=== 初始化完成 ==="
echo "启动服务: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
