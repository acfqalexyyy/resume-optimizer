# ⚡ 快速开始清单

## 📥 第一步: 下载和解压

```bash
# 下载完成后
tar -xzf resume-optimizer-complete.tar.gz
cd resume-optimizer
```

## ⚙️ 第二步: 安装 (5 分钟)

```bash
# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

## 🔑 第三步: 配置 API Key (2 分钟)

```bash
# 复制配置文件
cp .env.example .env

# 编辑 .env 文件,修改以下行:
# OPENAI_API_KEY=你的API密钥
```

**获取 OpenAI API Key:**
1. 访问 https://platform.openai.com/api-keys
2. 登录/注册账号
3. 创建新的 API Key
4. 复制并粘贴到 .env 文件

**或使用本地免费 LLM (Ollama):**
```bash
# .env 中设置:
USE_LOCAL_LLM=true

# 安装 Ollama: https://ollama.ai
ollama pull llama2
```

## 🚀 第四步: 启动应用 (1 分钟)

```bash
# 方式 1: 使用启动脚本
./start.sh

# 方式 2: 直接启动
streamlit run frontend/streamlit_app.py
```

浏览器会自动打开 http://localhost:8501

## 📚 第五步: (可选) 准备 Notion 问答库

**如果你有 Notion 问答库:**

```bash
# 1. 从 Notion 导出 (Markdown 格式)
# 2. 解压到项目目录
unzip 你的导出文件.zip -d data/notion_export/

# 3. 处理问答库
python -m backend.utils.notion_processor

# 4. 重启应用即可使用
```

**如果没有问答库:**
- 可以先使用其他功能 (JD分析、简历匹配、优化建议)
- 面试准备功能需要问答库才能使用

---

## ✅ 验证安装

**检查清单:**
- [ ] Python 3.8+ 已安装 (`python3 --version`)
- [ ] 依赖安装成功 (无报错)
- [ ] .env 文件已配置 API Key
- [ ] Streamlit 应用能正常启动
- [ ] 浏览器能打开界面

---

## 🎯 第一次使用

### 准备材料:
1. **一份职位描述 (JD)**
   - 从招聘网站复制完整 JD
   - 包含技能要求、工作职责等

2. **你的简历**
   - PDF 或 DOCX 格式
   - 确保是文字版 (非扫描件)

### 操作步骤:
1. 粘贴 JD 到输入框
2. 上传简历文件
3. 点击"开始分析"
4. 等待 20-30 秒
5. 查看匹配度报告
6. 查看优化建议
7. 下载优化后的简历

---

## 💡 快速测试

**使用示例数据测试:**

**示例 JD (复制到应用中):**
```
岗位名称: Linux运维工程师 (远程)

职位要求:
1. 3年以上Linux系统运维经验
2. 精通Docker、Kubernetes容器技术
3. 熟悉Prometheus、Grafana等监控工具
4. 熟练使用Shell、Python编写自动化脚本
5. 有CI/CD流程搭建经验者优先
6. 本科及以上学历

薪资范围: 15K-25K
工作地点: 远程办公
```

**创建测试简历 (test_resume.txt):**
```
张三
邮箱: test@example.com
电话: 13800138000

教育背景
2018-2022 XX大学 计算机科学 本科

工作经验
2022.7-至今 ABC公司 运维工程师
- 负责Linux服务器日常维护
- 使用Docker部署应用
- 编写Shell脚本自动化运维

项目经验
个人博客搭建
使用Docker+Nginx搭建个人技术博客

技能
Linux, Docker, Python, Shell, Git
```

将测试简历保存为 PDF,然后上传测试!

---

## ⏱️ 预计时间

| 步骤 | 时间 |
|-----|-----|
| 下载解压 | 1 分钟 |
| 安装依赖 | 3-5 分钟 |
| 配置 API | 2 分钟 |
| 启动应用 | 1 分钟 |
| 第一次分析 | 1 分钟 |
| **总计** | **8-10 分钟** |

---

## ❓ 遇到问题?

### 常见问题速查:

**1. 命令不存在 / 找不到模块**
```bash
# 确认激活了虚拟环境
source venv/bin/activate
```

**2. API Key 错误**
```bash
# 检查 .env 文件
cat .env | grep OPENAI_API_KEY
# 确保没有空格,格式正确
```

**3. 端口已被占用**
```bash
# 更换端口启动
streamlit run frontend/streamlit_app.py --server.port 8502
```

**4. 简历解析失败**
- 确保是文字版 PDF (非扫描)
- 尝试转换为 DOCX 格式
- 检查文件是否损坏

---

## 📖 更多文档

- `README.md` - 项目概览
- `GUIDE.md` - 详细使用指南
- `PROJECT_SUMMARY.md` - 项目总结
- 代码注释 - 开发文档

---

## 🎉 准备好了!

完成以上步骤后,你就可以开始使用了!

**建议流程:**
1. 先用测试数据熟悉功能
2. 然后用真实简历和 JD 测试
3. 根据建议优化简历
4. 持续迭代改进

**祝你求职顺利!** 🚀

有问题随时查看文档或重新询问我!
