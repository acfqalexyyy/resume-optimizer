"""
职位描述(JD)分析器
负责解析职位描述,提取关键信息
"""
import re
from typing import Dict, List, Optional
from langchain.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from backend.config import Config


class JDAnalyzer:
    """职位描述分析器"""
    
    def __init__(self):
        """初始化 LLM"""
        if Config.USE_LOCAL_LLM:
            # 使用本地 Ollama
            from langchain.llms import Ollama
            self.llm = Ollama(model=Config.LOCAL_MODEL_NAME)
        else:
            # 使用 OpenAI
            self.llm = ChatOpenAI(
                model=Config.OPENAI_MODEL,
                temperature=0.3,
                openai_api_key=Config.OPENAI_API_KEY
            )
    
    def analyze(self, jd_text: str) -> Dict:
        """
        全面分析职位描述
        
        Args:
            jd_text: 职位描述文本
            
        Returns:
            分析结果字典
        """
        return {
            "title": self._extract_title(jd_text),
            "company": self._extract_company(jd_text),
            "required_skills": self._extract_skills(jd_text, level="required"),
            "preferred_skills": self._extract_skills(jd_text, level="preferred"),
            "experience_years": self._extract_experience(jd_text),
            "education": self._extract_education(jd_text),
            "is_remote": self._check_remote(jd_text),
            "remote_indicators": self._extract_remote_indicators(jd_text),
            "tech_stack": self._categorize_tech_stack(jd_text),
            "responsibilities": self._extract_responsibilities(jd_text),
            "salary_range": self._extract_salary(jd_text),
            "location": self._extract_location(jd_text)
        }
    
    def _extract_title(self, jd_text: str) -> str:
        """提取职位标题"""
        prompt = ChatPromptTemplate.from_template(
            "从以下职位描述中提取职位名称,只返回职位名称:\n\n{jd_text}"
        )
        result = self.llm.invoke(prompt.format(jd_text=jd_text[:500])).content
        return result.strip()
    
    def _extract_company(self, jd_text: str) -> Optional[str]:
        """提取公司名称"""
        # 常见模式
        patterns = [
            r'公司[名称]*[：:]\s*([^\n]+)',
            r'([^\n]+)(?:公司|科技|集团)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, jd_text)
            if match:
                return match.group(1).strip()
        
        return None
    
    def _extract_skills(self, jd_text: str, level: str = "required") -> List[str]:
        """
        提取技能要求
        
        Args:
            jd_text: 职位描述
            level: "required" 或 "preferred"
        """
        level_map = {
            "required": "必备技能、硬性要求、必须掌握",
            "preferred": "优先考虑、加分项、最好具备"
        }
        
        prompt = ChatPromptTemplate.from_template(
            """从以下职位描述中提取{level}的技能要求。
            
职位描述:
{jd_text}

请提取所有{level_desc}的技术技能,以 JSON 数组格式返回。
只返回技能列表,每个技能用简短的词语表示。

示例输出格式:
["Linux", "Docker", "Kubernetes", "Python", "Shell脚本"]

输出:"""
        )
        
        result = self.llm.invoke(
            prompt.format(
                level=level,
                level_desc=level_map[level],
                jd_text=jd_text
            )
        ).content
        
        # 解析 JSON
        try:
            import json
            # 移除可能的 markdown 代码块标记
            result = result.replace("```json", "").replace("```", "").strip()
            skills = json.loads(result)
            return skills if isinstance(skills, list) else []
        except:
            # 如果解析失败,尝试简单分割
            return [s.strip() for s in result.split(",") if s.strip()]
    
    def _extract_experience(self, jd_text: str) -> Dict:
        """提取经验要求"""
        # 使用正则提取年限
        patterns = [
            r'(\d+)[年\-~]+(\d*)\s*年[以上]*经验',
            r'(\d+)\+?\s*years?\s+experience',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, jd_text, re.IGNORECASE)
            if match:
                min_years = int(match.group(1))
                max_years = int(match.group(2)) if match.group(2) else None
                return {
                    "min_years": min_years,
                    "max_years": max_years,
                    "description": match.group(0)
                }
        
        return {"min_years": 0, "max_years": None, "description": "未明确要求"}
    
    def _extract_education(self, jd_text: str) -> str:
        """提取学历要求"""
        education_levels = ["博士", "硕士", "研究生", "本科", "学士", "大专", "专科"]
        
        for level in education_levels:
            if level in jd_text:
                return level
        
        return "未明确要求"
    
    def _check_remote(self, jd_text: str) -> bool:
        """检查是否支持远程"""
        remote_keywords = [
            "远程", "remote", "在家办公", "WFH", "work from home",
            "居家办公", "异地", "全球", "不限地点"
        ]
        
        jd_lower = jd_text.lower()
        return any(keyword.lower() in jd_lower for keyword in remote_keywords)
    
    def _extract_remote_indicators(self, jd_text: str) -> List[str]:
        """提取远程工作相关指标"""
        indicators = []
        
        for category, keywords in Config.REMOTE_WORK_INDICATORS.items():
            for keyword in keywords:
                if keyword in jd_text:
                    indicators.append(keyword)
        
        return list(set(indicators))
    
    def _categorize_tech_stack(self, jd_text: str) -> Dict[str, List[str]]:
        """
        将技能按类别分组
        """
        categorized = {}
        
        for category, keywords in Config.SKILL_CATEGORIES.items():
            found_skills = []
            for keyword in keywords:
                if keyword.lower() in jd_text.lower():
                    found_skills.append(keyword)
            
            if found_skills:
                categorized[category] = found_skills
        
        return categorized
    
    def _extract_responsibilities(self, jd_text: str) -> List[str]:
        """提取岗位职责"""
        prompt = ChatPromptTemplate.from_template(
            """从以下职位描述中提取主要职责,以列表形式返回(每条30字以内):

{jd_text}

只返回职责列表,格式如下:
["职责1", "职责2", "职责3"]"""
        )
        
        result = self.llm.invoke(prompt.format(jd_text=jd_text)).content
        
        try:
            import json
            result = result.replace("```json", "").replace("```", "").strip()
            responsibilities = json.loads(result)
            return responsibilities[:5]  # 最多返回5条
        except:
            return []
    
    def _extract_salary(self, jd_text: str) -> Optional[str]:
        """提取薪资范围"""
        patterns = [
            r'(\d+)[k|K]\s*[-~]\s*(\d+)[k|K]',
            r'(\d+)万\s*[-~]\s*(\d+)万',
            r'月薪\s*[:：]\s*(\d+)\s*[-~]\s*(\d+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, jd_text)
            if match:
                return match.group(0)
        
        return None
    
    def _extract_location(self, jd_text: str) -> Optional[str]:
        """提取工作地点"""
        # 常见城市
        cities = [
            "北京", "上海", "深圳", "广州", "杭州", "成都",
            "南京", "武汉", "西安", "苏州", "远程", "不限"
        ]
        
        for city in cities:
            if city in jd_text:
                return city
        
        return None
    
    def generate_job_profile(self, jd_analysis: Dict) -> str:
        """
        生成职位画像总结
        用于后续的向量检索
        """
        profile_parts = [
            f"职位: {jd_analysis['title']}",
            f"必备技能: {', '.join(jd_analysis['required_skills'][:10])}",
        ]
        
        if jd_analysis['preferred_skills']:
            profile_parts.append(
                f"优先技能: {', '.join(jd_analysis['preferred_skills'][:5])}"
            )
        
        if jd_analysis['experience_years']['min_years'] > 0:
            profile_parts.append(
                f"经验要求: {jd_analysis['experience_years']['min_years']}年以上"
            )
        
        if jd_analysis['is_remote']:
            profile_parts.append("支持远程工作")
        
        return "\n".join(profile_parts)


if __name__ == "__main__":
    # 测试代码
    analyzer = JDAnalyzer()
    
    test_jd = """
    岗位名称: Linux运维工程师(远程)
    
    职位要求:
    1. 3年以上Linux系统运维经验
    2. 精通Docker、Kubernetes容器技术
    3. 熟悉Prometheus、Grafana等监控工具
    4. 熟练使用Shell、Python编写自动化脚本
    5. 有CI/CD流程搭建经验者优先
    6. 本科及以上学历
    
    薪资: 15K-25K
    工作地点: 远程
    """
    
    result = analyzer.analyze(test_jd)
    
    import json
    print(json.dumps(result, ensure_ascii=False, indent=2))
