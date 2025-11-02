#!/bin/bash
# 快速启动脚本

echo "🚀 IT 运维简历优化系统 - 启动中..."
echo ""

# 检查 Python 版本
python_version=$(python3 --version 2>&1 | grep -oP '\d+\.\d+')
required_version="3.8"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then 
    echo "❌ Python 版本过低,需要 3.8+, 当前: $python_version"
    exit 1
fi

echo "✅ Python 版本检查通过: $python_version"

# 检查是否已安装依赖
if [ ! -d "venv" ]; then
    echo "📦 首次运行,创建虚拟环境..."
    python3 -m venv venv
    source venv/bin/activate
    pip install --upgrade pip
    pip install -r requirements.txt
    
    echo "✅ 依赖安装完成"
else
    echo "✅ 虚拟环境已存在"
    source venv/bin/activate
fi

# 检查环境变量
if [ ! -f ".env" ]; then
    echo "⚠️  未找到 .env 文件"
    echo "📝 请复制 .env.example 为 .env 并填入你的 OpenAI API Key"
    echo ""
    echo "快速设置:"
    echo "  cp .env.example .env"
    echo "  # 然后编辑 .env 文件填入 API Key"
    exit 1
fi

echo "✅ 环境变量配置正常"

# 检查问答库
if [ ! -f "data/qa_database.json" ]; then
    echo ""
    echo "📚 问答库未初始化"
    echo "如果你有 Notion 问答库,请按以下步骤操作:"
    echo "  1. 从 Notion 导出为 Markdown"
    echo "  2. 解压到 data/notion_export/"
    echo "  3. 运行: python -m backend.utils.notion_processor"
    echo ""
    echo "暂时跳过问答库初始化,你仍可以使用其他功能"
    echo ""
fi

# 启动应用
echo ""
echo "🌐 启动 Streamlit 应用..."
echo "📱 浏览器将自动打开 http://localhost:8501"
echo ""
echo "按 Ctrl+C 停止服务"
echo "=========================================="
echo ""

streamlit run frontend/streamlit_app.py
