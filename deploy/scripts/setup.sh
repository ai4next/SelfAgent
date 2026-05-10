#!/bin/bash
# AI 数字分身 IP 孵化器 - 开发环境初始化脚本
set -e

echo "===== AI Digital Twin - 环境初始化 ====="

# 检查 Python 版本
python3 --version || { echo "需要 Python 3.11+"; exit 1; }

# 创建虚拟环境
if [ ! -d ".venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv .venv
fi

source .venv/bin/activate

# 安装依赖
echo "安装 Python 依赖..."
cd backend
pip install --upgrade pip
pip install -e ".[dev]"
cd ..

# 复制环境配置
if [ ! -f "backend/.env" ]; then
    echo "创建 .env 文件..."
    cp backend/.env.example backend/.env 2>/dev/null || cat > backend/.env <<EOF
DEBUG=true
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/ai_digital_twin
REDIS_URL=redis://localhost:6379/0
LLM_API_KEY=your-api-key-here
LLM_BASE_URL=https://api.deepseek.com/v1
SECRET_KEY=dev-secret-key-change-in-production
EOF
fi

# 启动基础设施
echo "启动 Docker 基础设施 (PostgreSQL, Redis, Milvus...)"
docker compose -f deploy/docker-compose/dev.yml up -d

echo ""
echo "===== 初始化完成 ====="
echo "运行后端:  make dev"
echo "API文档:   http://localhost:8000/docs"
echo "健康检查:  curl http://localhost:8000/health"