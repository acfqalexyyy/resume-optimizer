"""
简历优化器
基于 JD 分析和匹配结果优化简历
"""
from typing import Dict, List
from langchain.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from backend.config import Config


class ResumeOptimizer:
    """简历优化引擎"""
    
    def __init__(self):
        """初始化 LLM"""
        self.llm = ChatOpenAI(
            model=Config.OPENAI_MODEL,
            temperature=0.7,  # 稍微提高创造性
            openai_api_key=Config.OPENAI_API_KEY
        )
    
    def optimize(
        self,
        resume_data: Dict,
        jd_analysis: Dict,
        match_result: Dict
    ) -> Dict:
        """
        优化简历
        
        Returns:
            优化后的简历各部分内容
        """
        return {
            "summary": self._optimize_summary(resume_data, jd_analysis),
            "experience": self._optimize_experience(
                resume_data, jd_analysis, match_result
            ),
            "skills": self._optimize_skills(resume_data, jd_analysis),
            "projects": self._optimize_projects(
                resume_data, jd_analysis, match_result
            ),
            "strengths": self._generate_strengths_section(resume_data, jd_analysis)
        }
    
    def _optimize_summary(
        self,
        resume_data: Dict,
        jd_analysis: Dict
    ) -> str:
        """生成/优化个人总结"""
        
        prompt = ChatPromptTemplate.from_template("""
你是一位资深的简历优化专家,专门帮助IT运维求职者优化简历。

候选人当前技能: {skills}
工作经验: {experience}
项目经历: {projects}

目标职位: {job_title}
职位要求:
- 必备技能: {required_skills}
- 经验要求: {exp_requirement}
- 是否远程: {is_remote}

请为候选人编写一段专业的个人总结(80-120字),要求:
1. 突出与职位最相关的技能和经验
2. 体现学习能力和成长潜力
3. 如果是远程岗位,强调远程协作能力
4. 避免空话套话,用具体事实支撑
5. 即使经验不足也要展现积极态度
6. 使用第一人称,语气专业但不生硬

只返回总结文字,无需标题。
""")
        
        result = self.llm.invoke(
            prompt.format(
                skills=", ".join(resume_data.get('skills', [])[:10]),
                experience="; ".join(resume_data.get('experience', [])[:2]),
                projects="; ".join(resume_data.get('projects', [])[:2]),
                job_title=jd_analysis.get('title', 'IT运维工程师'),
                required_skills=", ".join(jd_analysis.get('required_skills', [])[:8]),
                exp_requirement=jd_analysis.get('experience_years', {}).get('description', ''),
                is_remote="是" if jd_analysis.get('is_remote') else "否"
            )
        ).content
        
        return result.strip()
    
    def _optimize_experience(
        self,
        resume_data: Dict,
        jd_analysis: Dict,
        match_result: Dict
    ) -> List[str]:
        """优化工作经验描述"""
        
        experience_list = resume_data.get('experience', [])
        
        if not experience_list:
            return ["暂无工作经验,但有丰富的个人项目实践"]
        
        optimized = []
        
        for exp in experience_list[:3]:  # 最多优化3段经验
            prompt = ChatPromptTemplate.from_template("""
优化以下工作经验描述,使其更符合目标职位要求:

原始描述:
{original_exp}

目标职位要求的技能: {required_skills}
候选人需要弥补的差距: {gaps}

优化要求:
1. 使用STAR方法重写(Situation-Task-Action-Result)
2. 突出与职位相关的技能和工具使用
3. 量化成果(添加具体数字)
4. 强调解决问题的能力
5. 保持真实性,不夸大

输出格式:
**职位名称** (时间)
- 职责描述1 (包含关键技能和成果)
- 职责描述2 (强调数据)
- 职责描述3 (体现价值)

只输出优化后的内容。
""")
            
            optimized_exp = self.llm.invoke(
                prompt.format(
                    original_exp=exp,
                    required_skills=", ".join(jd_analysis.get('required_skills', [])[:5]),
                    gaps="; ".join([g['detail'] for g in match_result.get('gaps', [])])
                )
            ).content
            
            optimized.append(optimized_exp.strip())
        
        return optimized
    
    def _optimize_skills(
        self,
        resume_data: Dict,
        jd_analysis: Dict
    ) -> Dict[str, List[str]]:
        """
        优化技能列表,按类别组织
        """
        current_skills = set(s.lower() for s in resume_data.get('skills', []))
        required_skills = jd_analysis.get('required_skills', [])
        tech_stack = jd_analysis.get('tech_stack', {})
        
        # 按类别组织技能
        categorized_skills = {}
        
        for category, keywords in Config.SKILL_CATEGORIES.items():
            category_skills = []
            
            for skill in keywords:
                if skill.lower() in current_skills:
                    # 根据是否在职位要求中,标记熟练度
                    if skill in required_skills:
                        category_skills.append(f"{skill} ★★★")  # 必备技能
                    else:
                        category_skills.append(f"{skill} ★★")
            
            if category_skills:
                categorized_skills[category] = category_skills
        
        return categorized_skills
    
    def _optimize_projects(
        self,
        resume_data: Dict,
        jd_analysis: Dict,
        match_result: Dict
    ) -> List[str]:
        """
        优化/扩充项目经验
        特别针对经验薄弱者
        """
        projects = resume_data.get('projects', [])
        
        if not projects:
            return self._generate_placeholder_projects(jd_analysis)
        
        optimized = []
        
        for project in projects[:3]:
            prompt = ChatPromptTemplate.from_template("""
将以下简单的项目描述,转化为专业的简历项目经验:

原始描述: {project}

目标职位要求: {required_skills}
需要弥补的技能差距: {gaps}

请按以下格式重写:

**项目名称**: [给项目起个专业的名字]
**技术栈**: [相关技术,对齐职位要求]
**项目背景**: [1-2句,说明为什么做这个项目]
**主要工作**:
- [工作内容1,体现技术能力]
- [工作内容2,突出解决的问题]  
- [工作内容3,展示学习能力]
**项目成果**: [量化成果,即使是小数据也要写]

要求:
1. 即使是学习项目也要写得专业
2. 突出与职位相关的技术
3. 体现解决问题的思路
4. 适当量化(访问量、运行时间、处理量等)

只输出项目描述。
""")
            
            optimized_project = self.llm.invoke(
                prompt.format(
                    project=project,
                    required_skills=", ".join(jd_analysis.get('required_skills', [])[:5]),
                    gaps=", ".join([g['detail'] for g in match_result.get('gaps', [])[:3]])
                )
            ).content
            
            optimized.append(optimized_project.strip())
        
        return optimized
    
    def _generate_placeholder_projects(self, jd_analysis: Dict) -> List[str]:
        """
        为没有项目的候选人生成项目建议
        """
        required_skills = jd_analysis.get('required_skills', [])[:3]
        
        suggestions = [
            f"💡 建议补充: 使用 {required_skills[0] if required_skills else 'Docker'} 的实践项目",
            "💡 例如: 个人服务器搭建、自动化脚本开发、开源项目贡献等",
            "💡 哪怕是学习项目也可以,重点是展示你的动手能力"
        ]
        
        return suggestions
    
    def _generate_strengths_section(
        self,
        resume_data: Dict,
        jd_analysis: Dict
    ) -> str:
        """
        生成个人优势部分
        """
        strengths = []
        
        # 技术优势
        matched_skills = [
            skill for skill in resume_data.get('skills', [])
            if skill in jd_analysis.get('required_skills', [])
        ]
        
        if matched_skills:
            strengths.append(
                f"✓ 技术能力匹配: 已掌握 {', '.join(matched_skills[:3])} 等核心技能"
            )
        
        # 学习能力
        if resume_data.get('projects'):
            strengths.append(
                "✓ 实践经验丰富: 有多个项目实战经历,善于将理论转化为实践"
            )
        
        # 远程工作
        if jd_analysis.get('is_remote'):
            resume_text = resume_data.get('full_text', '').lower()
            if 'git' in resume_text:
                strengths.append(
                    "✓ 远程协作能力: 熟悉 Git 协作流程,有良好的文档习惯"
                )
        
        return "\n".join(strengths) if strengths else "积极进取,学习能力强"


if __name__ == "__main__":
    # 测试
    optimizer = ResumeOptimizer()
    
    test_resume = {
        "skills": ["Linux", "Docker", "Python", "Shell"],
        "experience": ["2022-至今 运维工程师 负责服务器维护"],
        "projects": ["搭建个人博客"],
        "full_text": "Linux Docker Git..."
    }
    
    test_jd = {
        "title": "Linux运维工程师",
        "required_skills": ["Linux", "Docker", "Kubernetes", "监控"],
        "is_remote": True,
        "experience_years": {"min_years": 2, "description": "2年以上"}
    }
    
    test_match = {
        "gaps": [
            {"detail": "缺少 Kubernetes 经验"}
        ]
    }
    
    result = optimizer.optimize(test_resume, test_jd, test_match)
    
    print("=" * 60)
    print("优化后的简历:")
    print("=" * 60)
    print("\n个人总结:")
    print(result['summary'])
    print("\n技能清单:")
    for category, skills in result['skills'].items():
        print(f"  {category}: {', '.join(skills)}")
