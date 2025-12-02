#!/bin/bash

# 颜色定义
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}🚀 正在启动 笔同 WriterClone 本地源码模式...${NC}"

# 1. 环境检查
# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ 未检测到 Python3，请先安装。${NC}"
    exit 1
fi
# 检查 Node.js
if ! command -v npm &> /dev/null; then
    echo -e "${RED}❌ 未检测到 Node.js/npm，请先安装。${NC}"
    exit 1
fi

# 2. 后端配置与启动
echo -e "${GREEN}📦 [1/4] 正在准备后端环境...${NC}"
cd backend

# 检查配置文件
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        echo "👉 创建默认配置文件..."
        cp .env.example .env
        echo -e "${GREEN}✅ 已创建 backend/.env，请务必编辑该文件填入 LLM_API_KEY！${NC}"
        # 给用户一点时间看提示
        sleep 2
    fi
fi

# 创建并激活虚拟环境
if [ ! -d "venv" ]; then
    echo "👉 创建 Python 虚拟环境..."
    python3 -m venv venv
fi
source venv/bin/activate

# 安装依赖
echo "👉 安装/更新后端依赖..."
pip install -r requirements.txt > /dev/null

# 初始化数据库
echo "⚙️ 初始化数据库..."
# 确保在当前目录下能正确导入 app 模块
export PYTHONPATH=$PYTHONPATH:.
python3 seed_templates.py
python3 seed_styles.py
python3 create_admin.py

# 启动后端
echo -e "${GREEN}🔥 [2/4] 启动后端服务 (Port 8000)...${NC}"
# 使用 nohup 后台运行，或者直接后台运行并记录 PID
uvicorn main:app --reload --port 8000 > /dev/null 2>&1 &
BACKEND_PID=$!
echo "后端 PID: $BACKEND_PID"

# 确保脚本退出时杀死后端进程
trap "echo '正在关闭服务...'; kill $BACKEND_PID; exit" EXIT SIGINT

cd ..

# 3. 前端配置与启动
echo -e "${GREEN}📦 [3/4] 正在准备前端环境...${NC}"
cd frontend

# 安装依赖
if [ ! -d "node_modules" ]; then
    echo "👉 安装前端依赖 (初次运行可能较慢)..."
    npm install
fi

# 4. 启动前端
echo -e "${GREEN}🔥 [4/4] 启动前端服务...${NC}"
echo -e "👉 前端启动后，请在浏览器访问终端显示的 Local 地址 (通常是 http://localhost:5173)"
echo -e "💡 按 Ctrl+C 停止所有服务"

npm run dev
