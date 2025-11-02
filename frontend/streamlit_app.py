"""
Streamlit 前端应用
IT 运维远程岗位简历优化系统
"""
import streamlit as st
import sys
from pathlib import Path

# 添加后端路径
sys.path.append(str(Path(__file__).parent.parent))

from backend.core.jd_analyzer import JDAnalyzer
from backend.core.resume_matcher import ResumeMatcher
from backend.core.resume_optimizer import ResumeOptimizer
from backend.utils.pdf_parser import ResumeParser
from backend.database.vector_store import QAVectorStore
from backend.config import Config

# 页面配置
st.set_page_config(
    page_title="IT运维简历优化器",
    page_icon="📝",
    layout="wide"
)

# 标题
st.title("🚀 IT 运维远程岗位简历优化系统")
st.markdown("---")

# 侧边栏 - 系统说明
with st.sidebar:
    st.header("📚 使用指南")
    st.markdown("""
    ### 操作步骤:
    1. **输入职位信息** - 粘贴 JD 或输入 URL
    2. **上传简历** - PDF 或 DOCX 格式
    3. **点击分析** - 获取匹配度报告
    4. **下载优化简历** - 一键生成优化版本
    5. **查看面试准备** - 个性化问答
    
    ### 适用人群:
    - IT 运维求职者
    - 经验相对薄弱者
    - 远程工作机会寻求者
    
    ### 特色功能:
    - ✅ 多维度匹配评分
    - ✅ AI 驱动简历优化
    - ✅ 针对经验薄弱者优化
    - ✅ 个性化面试准备
    """)
    
    st.markdown("---")
    st.info("💡 提示: 首次使用需要初始化问答库")

# 主界面
# 步骤 1: 输入职位描述
st.header("📋 步骤 1: 输入职位描述")

col1, col2 = st.columns([3, 1])

with col1:
    jd_text = st.text_area(
        "粘贴职位描述 (JD)",
        height=200,
        placeholder="""示例:
岗位: Linux运维工程师 (远程)
要求:
- 3年以上 Linux 系统管理经验
- 熟悉 Docker、Kubernetes
- 掌握 Shell、Python 脚本
- 有监控系统搭建经验
..."""
    )

with col2:
    st.write("或")
    jd_url = st.text_input(
        "职位URL",
        placeholder="https://..."
    )
    
    if st.button("🔍 从URL抓取"):
        st.warning("⚠️ URL抓取功能需要额外开发 (使用 Selenium)")

# 步骤 2: 上传简历
st.header("📄 步骤 2: 上传简历")

uploaded_file = st.file_uploader(
    "选择简历文件",
    type=['pdf', 'docx', 'doc'],
    help="支持 PDF 和 Word 格式"
)

# 步骤 3: 分析
st.markdown("---")

if st.button("🎯 开始分析", type="primary"):
    if not jd_text:
        st.error("❌ 请先输入职位描述")
    elif not uploaded_file:
        st.error("❌ 请先上传简历")
    else:
        with st.spinner("🔄 分析中,请稍候..."):
            try:
                # 1. 分析 JD
                st.info("📊 正在分析职位要求...")
                jd_analyzer = JDAnalyzer()
                jd_analysis = jd_analyzer.analyze(jd_text)
                
                # 2. 解析简历
                st.info("📝 正在解析简历...")
                # 保存上传的文件
                temp_file = Path(f"./temp_{uploaded_file.name}")
                temp_file.write_bytes(uploaded_file.getvalue())
                
                resume_parser = ResumeParser()
                resume_text = resume_parser.parse_file(str(temp_file))
                resume_data = resume_parser.structure_resume(resume_text)
                
                # 清理临时文件
                temp_file.unlink()
                
                # 3. 匹配评分
                st.info("🎯 正在计算匹配度...")
                matcher = ResumeMatcher()
                match_result = matcher.calculate_match(resume_data, jd_analysis)
                
                # 4. 生成优化建议
                st.info("✨ 正在生成优化方案...")
                optimizer = ResumeOptimizer()
                optimized_resume = optimizer.optimize(
                    resume_data,
                    jd_analysis,
                    match_result
                )
                
                # 保存到 session_state
                st.session_state['jd_analysis'] = jd_analysis
                st.session_state['resume_data'] = resume_data
                st.session_state['match_result'] = match_result
                st.session_state['optimized_resume'] = optimized_resume
                
                st.success("✅ 分析完成!")
                
            except Exception as e:
                st.error(f"❌ 分析失败: {str(e)}")
                import traceback
                st.code(traceback.format_exc())

# 显示结果
if 'match_result' in st.session_state:
    st.markdown("---")
    st.header("📊 分析结果")
    
    # Tab 布局
    tab1, tab2, tab3, tab4 = st.tabs([
        "📈 匹配度报告",
        "✨ 优化建议", 
        "💼 面试准备",
        "📥 下载简历"
    ])
    
    # Tab 1: 匹配度报告
    with tab1:
        match_result = st.session_state['match_result']
        jd_analysis = st.session_state['jd_analysis']
        
        # 总分展示
        col1, col2, col3 = st.columns(3)
        
        with col1:
            score = match_result['total_score']
            color = "🟢" if score >= 70 else "🟡" if score >= 50 else "🔴"
            st.metric(
                "总体匹配度",
                f"{score}分",
                delta=f"{color} {'优秀' if score >= 70 else '良好' if score >= 50 else '需提升'}"
            )
        
        with col2:
            st.metric(
                "职位",
                jd_analysis.get('title', 'N/A')
            )
        
        with col3:
            remote_status = "✅ 支持远程" if jd_analysis.get('is_remote') else "❌ 非远程"
            st.metric("工作方式", remote_status)
        
        st.markdown("---")
        
        # 各维度得分
        st.subheader("📊 各维度评分")
        
        breakdown = match_result['breakdown']
        weights = match_result['weights']
        
        for key, score in breakdown.items():
            label_map = {
                "skill_coverage": "技能覆盖率",
                "experience_match": "经验匹配度",
                "keyword_density": "关键词密度",
                "remote_readiness": "远程工作准备度",
                "education_match": "学历匹配"
            }
            
            label = label_map.get(key, key)
            weight = weights.get(key, 0) * 100
            
            col_label, col_score, col_bar = st.columns([2, 1, 4])
            
            with col_label:
                st.write(f"**{label}**")
                st.caption(f"权重: {weight:.0f}%")
            
            with col_score:
                st.write(f"{score:.1f} 分")
            
            with col_bar:
                st.progress(score / 100)
        
        st.markdown("---")
        
        # 优势与差距
        col_strength, col_gap = st.columns(2)
        
        with col_strength:
            st.subheader("💪 你的优势")
            strengths = match_result.get('strengths', [])
            if strengths:
                for strength in strengths:
                    st.success(f"✓ {strength}")
            else:
                st.info("继续加油!")
        
        with col_gap:
            st.subheader("⚠️ 需要改进")
            gaps = match_result.get('gaps', [])
            if gaps:
                for gap in gaps:
                    with st.expander(f"{gap['type']} [{gap['severity']}]"):
                        st.write(f"**问题**: {gap['detail']}")
                        st.write(f"**建议**: {gap['suggestion']}")
            else:
                st.success("没有明显短板!")
    
    # Tab 2: 优化建议
    with tab2:
        optimized = st.session_state['optimized_resume']
        
        st.subheader("✨ 优化后的简历内容")
        
        # 个人总结
        st.markdown("### 📝 个人总结")
        st.info(optimized['summary'])
        
        # 技能清单
        st.markdown("### 🛠️ 技能清单")
        skills = optimized.get('skills', {})
        if skills:
            for category, skill_list in skills.items():
                st.write(f"**{category}**: {', '.join(skill_list)}")
        else:
            st.write("（保持原有技能列表）")
        
        # 工作经验
        st.markdown("### 💼 工作经验")
        for i, exp in enumerate(optimized.get('experience', []), 1):
            with st.expander(f"经历 {i}", expanded=i==1):
                st.markdown(exp)
        
        # 项目经验
        st.markdown("### 🚀 项目经验")
        for i, proj in enumerate(optimized.get('projects', []), 1):
            with st.expander(f"项目 {i}", expanded=i==1):
                st.markdown(proj)
        
        # 个人优势
        st.markdown("### 🌟 个人优势")
        st.success(optimized.get('strengths', ''))
    
    # Tab 3: 面试准备
    with tab3:
        st.subheader("💼 面试准备资料")
        
        # 初始化问答库
        qa_file = Path("./data/qa_database.json")
        
        if not qa_file.exists():
            st.warning("""
            ⚠️ 问答库未初始化
            
            请先完成以下步骤:
            1. 从 Notion 导出问答库 (Markdown格式)
            2. 放到 `data/notion_export/` 目录
            3. 运行: `python -m backend.utils.notion_processor`
            """)
        else:
            try:
                # 加载问答库
                qa_store = QAVectorStore(str(qa_file))
                
                # 构建向量库 (如果需要)
                if not (Config.VECTORSTORE_PATH / "qa_faiss").exists():
                    with st.spinner("🔨 首次使用,正在构建问答库索引..."):
                        qa_store.build_vectorstore()
                else:
                    qa_store.build_vectorstore()
                
                # 生成职位画像用于检索
                job_profile = jd_analyzer.generate_job_profile(
                    st.session_state['jd_analysis']
                )
                
                # 检索相关问答
                relevant_qa = qa_store.search_relevant_qa(
                    job_profile,
                    top_k=15
                )
                
                st.success(f"✅ 为你找到 {len(relevant_qa)} 个相关面试问题")
                
                # 显示问答
                for i, qa in enumerate(relevant_qa, 1):
                    with st.expander(
                        f"❓ {i}. [{qa['category']}] {qa['question']}",
                        expanded=(i <= 3)  # 展开前3个
                    ):
                        st.markdown(f"**参考回答:**\n\n{qa['answer']}")
                        st.caption(f"来源: {qa['source']}")
                        
                        # 个性化提示
                        if i <= 5:
                            st.info("💡 **个性化建议**: 结合你的实际经历调整回答")
            
            except Exception as e:
                st.error(f"加载问答库失败: {e}")
    
    # Tab 4: 下载简历
    with tab4:
        st.subheader("📥 下载优化后的简历")
        
        st.info("""
        💡 **下载说明**:
        - 文本版: 复制下方内容自行排版
        - DOCX版: 需要额外开发 (使用 python-docx 生成)
        - PDF版: 需要额外开发 (使用 ReportLab)
        """)
        
        # 生成文本版简历
        text_resume = f"""
{optimized['summary']}

## 技能清单
{chr(10).join(f"**{cat}**: {', '.join(skills)}" for cat, skills in optimized.get('skills', {}).items())}

## 工作经验
{chr(10).join(optimized.get('experience', []))}

## 项目经验
{chr(10).join(optimized.get('projects', []))}

## 个人优势
{optimized.get('strengths', '')}
"""
        
        st.text_area(
            "优化后的简历 (文本格式)",
            text_resume,
            height=400
        )
        
        # 下载按钮
        st.download_button(
            label="📄 下载文本版",
            data=text_resume,
            file_name="optimized_resume.txt",
            mime="text/plain"
        )
        
        st.warning("🚧 DOCX 和 PDF 格式下载功能开发中...")

# 页脚
st.markdown("---")
st.caption("Made with ❤️ for IT Ops Job Seekers | Powered by OpenAI GPT-4")
