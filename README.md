# IT 运维远程岗位简历优化系统

## 项目简介

这是一个专为 IT 运维远程岗位求职者设计的 AI 驱动简历优化工具，特别适合经验相对薄弱的求职者。

### 核心功能

1. **JD 智能分析** - 自动抓取并深度解析职位描述
2. **简历匹配评分** - 多维度评估简历与职位的匹配度
3. **AI 简历优化** - 生成优化后的 DOCX 简历文件
4. **面试准备资料** - 基于 Notion 问答库生成个性化面试问答

### 技术栈

- **后端**: FastAPI, LangChain
- **前端**: Streamlit
- **AI**: OpenAI GPT-4 / 本地 Ollama
- **向量数据库**: FAISS
- **文档处理**: python-docx, PyPDF2

## 项目结构

```
resume-optimizer/
├── backend/
│   ├── api/                 # FastAPI 路由
│   ├── core/                # 核心业务逻辑
│   │   ├── jd_analyzer.py
│   │   ├── resume_matcher.py
│   │   ├── resume_optimizer.py
│   │   └── interview_coach.py
│   ├── database/            # 数据库相关
│   │   └── vector_store.py
│   ├── utils/               # 工具函数
│   │   ├── pdf_parser.py
│   │   ├── docx_generator.py
│   │   └── web_scraper.py
│   └── config.py            # 配置文件
├── frontend/
│   └── streamlit_app.py     # Streamlit 界面
├── data/
│   ├── resumes/             # 简历库（可选）
│   ├── notion_export/       # Notion 导出的问答库
│   └── vectorstore/         # FAISS 向量库
├── requirements.txt         # Python 依赖
├── .env.example             # 环境变量示例
└── README.md
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并填入你的配置：

```bash
cp .env.example .env
```

编辑 `.env`：
```
OPENAI_API_KEY=your_api_key_here
# 或使用本地 Ollama
USE_LOCAL_LLM=false
```

### 3. 准备 Notion 问答库

从 Notion 导出你的问答库：
1. 选择问答库页面
2. 点击右上角 "..." → Export
3. Format: Markdown & CSV
4. Include subpages: ✓
5. 解压到 `data/notion_export/` 目录

### 4. 处理问答库（首次运行）

```bash
python -m backend.utils.notion_processor
```

### 5. 启动应用

```bash
streamlit run frontend/streamlit_app.py
```

访问 http://localhost:8501

## 使用流程

1. 输入职位 URL 或粘贴职位描述
2. 上传你的简历 (PDF/DOCX)
3. 点击"开始分析"
4. 查看匹配度报告
5. 下载优化后的简历
6. 查看个性化面试准备资料

## 针对经验薄弱者的优化策略

系统会自动：
- 将个人项目转化为专业项目经验
- 突出学习能力和成长潜力
- 强化远程工作相关能力
- 为技能缺口提供应对策略

## 开发计划

- [x] 第 1 周：基础框架搭建
- [x] 第 2 周：核心功能开发
- [ ] 第 3 周：优化和测试
- [ ] 未来：批量处理、用户系统

## License

MIT License
