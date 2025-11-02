"""
简历匹配度评分模块
多维度评估简历与职位的匹配程度
"""
from typing import Dict, List
import re


class ResumeMatcher:
    """简历匹配评分器"""
    
    def calculate_match(
        self, 
        resume_data: Dict, 
        jd_analysis: Dict
    ) -> Dict:
        """
        计算简历与职位的匹配度
        
        Args:
            resume_data: 结构化简历数据
            jd_analysis: JD 分析结果
            
        Returns:
            匹配度分析结果
        """
        # 各维度评分
        scores = {
            "skill_coverage": self._calculate_skill_coverage(
                resume_data, jd_analysis
            ),
            "experience_match": self._calculate_experience_match(
                resume_data, jd_analysis
            ),
            "keyword_density": self._calculate_keyword_density(
                resume_data, jd_analysis
            ),
            "remote_readiness": self._assess_remote_readiness(
                resume_data, jd_analysis
            ),
            "education_match": self._check_education_match(
                resume_data, jd_analysis
            )
        }
        
        # 加权计算总分
        weights = {
            "skill_coverage": 0.40,      # 技能覆盖率 40%
            "experience_match": 0.25,    # 经验匹配度 25%
            "keyword_density": 0.15,     # 关键词密度 15%
            "remote_readiness": 0.10,    # 远程工作准备度 10%
            "education_match": 0.10      # 学历匹配 10%
        }
        
        total_score = sum(
            scores[key] * weights[key] for key in scores.keys()
        )
        
        # 识别优势和差距
        strengths = self._identify_strengths(resume_data, jd_analysis)
        gaps = self._identify_gaps(resume_data, jd_analysis, scores)
        
        return {
            "total_score": round(total_score, 2),
            "breakdown": scores,
            "weights": weights,
            "strengths": strengths,
            "gaps": gaps,
            "recommendations": self._generate_recommendations(gaps)
        }
    
    def _calculate_skill_coverage(
        self, 
        resume_data: Dict, 
        jd_analysis: Dict
    ) -> float:
        """
        计算技能覆盖率
        
        Returns:
            0-100 的分数
        """
        resume_skills = set(
            skill.lower() for skill in resume_data.get('skills', [])
        )
        resume_text_lower = resume_data.get('full_text', '').lower()
        
        required_skills = jd_analysis.get('required_skills', [])
        preferred_skills = jd_analysis.get('preferred_skills', [])
        
        if not required_skills:
            return 80.0  # 如果没有明确要求,给个基础分
        
        # 检查必备技能
        required_matched = 0
        for skill in required_skills:
            if skill.lower() in resume_skills or skill.lower() in resume_text_lower:
                required_matched += 1
        
        required_coverage = (required_matched / len(required_skills)) * 100
        
        # 检查优先技能 (加分项)
        preferred_matched = 0
        if preferred_skills:
            for skill in preferred_skills:
                if skill.lower() in resume_skills or skill.lower() in resume_text_lower:
                    preferred_matched += 1
            preferred_bonus = (preferred_matched / len(preferred_skills)) * 20
        else:
            preferred_bonus = 0
        
        # 必备技能占80%,优先技能占20%
        score = min(required_coverage * 0.8 + preferred_bonus, 100)
        
        return round(score, 2)
    
    def _calculate_experience_match(
        self,
        resume_data: Dict,
        jd_analysis: Dict
    ) -> float:
        """
        计算经验匹配度
        
        Returns:
            0-100 的分数
        """
        exp_requirement = jd_analysis.get('experience_years', {})
        min_years = exp_requirement.get('min_years', 0)
        
        if min_years == 0:
            return 85.0  # 没有明确要求,给个不错的分数
        
        # 从简历中提取经验年限 (简化实现)
        resume_text = resume_data.get('full_text', '')
        
        # 查找工作时间范围
        year_patterns = [
            r'(\d{4})\s*[-~至]\s*(\d{4}|至今|现在)',
            r'(\d+)\s*年[以上]*[工作]*经验',
        ]
        
        total_years = 0
        for pattern in year_patterns:
            matches = re.findall(pattern, resume_text)
            for match in matches:
                if '至今' in match[1] or '现在' in match[1]:
                    # 计算到现在的年限
                    from datetime import datetime
                    start_year = int(match[0])
                    current_year = datetime.now().year
                    years = current_year - start_year
                    total_years = max(total_years, years)
                elif match[1].isdigit():
                    start_year = int(match[0])
                    end_year = int(match[1])
                    years = end_year - start_year
                    total_years = max(total_years, years)
        
        if total_years == 0:
            # 如果提取不到,查找是否有"X年经验"的描述
            exp_match = re.search(r'(\d+)\s*年', resume_text)
            if exp_match:
                total_years = int(exp_match.group(1))
        
        # 评分逻辑
        if total_years >= min_years:
            # 达到要求,满分
            score = 100
        elif total_years >= min_years * 0.7:
            # 达到70%以上,给高分
            score = 70 + (total_years / min_years) * 30
        else:
            # 不足,按比例打分
            score = (total_years / min_years) * 70
        
        return round(min(score, 100), 2)
    
    def _calculate_keyword_density(
        self,
        resume_data: Dict,
        jd_analysis: Dict
    ) -> float:
        """
        计算关键词密度
        评估简历中包含职位相关关键词的程度
        """
        resume_text = resume_data.get('full_text', '').lower()
        
        # 收集所有关键词
        all_keywords = []
        all_keywords.extend(jd_analysis.get('required_skills', []))
        all_keywords.extend(jd_analysis.get('preferred_skills', []))
        
        # 从技术栈中提取
        tech_stack = jd_analysis.get('tech_stack', {})
        for skills in tech_stack.values():
            all_keywords.extend(skills)
        
        if not all_keywords:
            return 75.0
        
        # 去重
        all_keywords = list(set(all_keywords))
        
        # 计算出现次数
        keyword_counts = {}
        for keyword in all_keywords:
            count = resume_text.count(keyword.lower())
            if count > 0:
                keyword_counts[keyword] = count
        
        # 评分: 出现的关键词种类 / 总关键词数
        coverage = len(keyword_counts) / len(all_keywords)
        
        # 考虑频次 (但不过度奖励堆砌)
        avg_frequency = sum(min(count, 3) for count in keyword_counts.values()) / len(all_keywords)
        
        score = (coverage * 70) + (avg_frequency * 10)
        
        return round(min(score, 100), 2)
    
    def _assess_remote_readiness(
        self,
        resume_data: Dict,
        jd_analysis: Dict
    ) -> float:
        """
        评估远程工作准备度
        """
        if not jd_analysis.get('is_remote', False):
            # 如果不是远程岗位,这项不重要
            return 50.0
        
        resume_text = resume_data.get('full_text', '').lower()
        
        score = 0
        
        # 检查远程工作经验
        remote_exp_keywords = [
            '远程', 'remote', '在家办公', '居家', '异地'
        ]
        if any(kw in resume_text for kw in remote_exp_keywords):
            score += 30
        
        # 检查协作工具使用
        collab_tools = ['git', 'github', 'gitlab', 'jira', 'confluence', 
                       'slack', 'zoom', 'teams', '钉钉']
        tools_found = sum(1 for tool in collab_tools if tool in resume_text)
        score += min(tools_found * 10, 40)
        
        # 检查文档能力
        doc_keywords = ['文档', '技术文档', 'markdown', 'wiki']
        if any(kw in resume_text for kw in doc_keywords):
            score += 15
        
        # 检查自我驱动/自律相关描述
        self_mgmt = ['自我驱动', '自律', '自主', '独立']
        if any(kw in resume_text for kw in self_mgmt):
            score += 15
        
        return round(min(score, 100), 2)
    
    def _check_education_match(
        self,
        resume_data: Dict,
        jd_analysis: Dict
    ) -> float:
        """
        检查学历匹配度
        """
        required_edu = jd_analysis.get('education', '未明确要求')
        
        if required_edu == '未明确要求':
            return 80.0
        
        resume_edu = resume_data.get('education', [])
        resume_text = ' '.join(resume_edu).lower()
        
        # 学历等级
        edu_levels = {
            '博士': 5,
            '硕士': 4, '研究生': 4,
            '本科': 3, '学士': 3,
            '大专': 2, '专科': 2
        }
        
        required_level = edu_levels.get(required_edu, 2)
        
        # 查找简历中的学历
        resume_level = 0
        for edu, level in edu_levels.items():
            if edu in resume_text:
                resume_level = max(resume_level, level)
        
        if resume_level >= required_level:
            return 100.0
        elif resume_level == required_level - 1:
            return 70.0
        else:
            return 40.0
    
    def _identify_strengths(
        self,
        resume_data: Dict,
        jd_analysis: Dict
    ) -> List[str]:
        """识别候选人的优势"""
        strengths = []
        
        resume_skills = set(s.lower() for s in resume_data.get('skills', []))
        required_skills = [s.lower() for s in jd_analysis.get('required_skills', [])]
        
        # 检查核心技能
        matched_core_skills = [
            skill for skill in required_skills if skill in resume_skills
        ]
        
        if len(matched_core_skills) >= len(required_skills) * 0.7:
            strengths.append(
                f"核心技能匹配度高: 已掌握 {len(matched_core_skills)}/{len(required_skills)} 项必备技能"
            )
        
        # 检查项目经验
        projects = resume_data.get('projects', [])
        if len(projects) >= 2:
            strengths.append(f"有丰富的项目经验 ({len(projects)}个项目)")
        
        # 检查远程工作准备
        if jd_analysis.get('is_remote'):
            resume_text = resume_data.get('full_text', '').lower()
            if 'git' in resume_text and ('文档' in resume_text or 'markdown' in resume_text):
                strengths.append("具备远程协作能力 (Git + 文档化)")
        
        return strengths
    
    def _identify_gaps(
        self,
        resume_data: Dict,
        jd_analysis: Dict,
        scores: Dict
    ) -> List[Dict]:
        """识别差距"""
        gaps = []
        
        # 技能差距
        if scores['skill_coverage'] < 70:
            resume_skills = set(s.lower() for s in resume_data.get('skills', []))
            resume_text = resume_data.get('full_text', '').lower()
            required_skills = jd_analysis.get('required_skills', [])
            
            missing_skills = [
                skill for skill in required_skills
                if skill.lower() not in resume_skills and skill.lower() not in resume_text
            ]
            
            if missing_skills:
                gaps.append({
                    "type": "技能缺失",
                    "severity": "高",
                    "detail": f"缺少关键技能: {', '.join(missing_skills[:5])}",
                    "suggestion": "建议在简历中补充这些技能,或在求职信中说明学习计划"
                })
        
        # 经验差距
        if scores['experience_match'] < 60:
            gaps.append({
                "type": "经验不足",
                "severity": "中",
                "detail": f"工作年限可能未达到要求",
                "suggestion": "突出项目成果和学习能力,弥补经验不足"
            })
        
        # 远程工作准备度
        if jd_analysis.get('is_remote') and scores['remote_readiness'] < 60:
            gaps.append({
                "type": "远程工作能力",
                "severity": "中",
                "detail": "简历中较少体现远程协作能力",
                "suggestion": "补充 Git、文档化、异步沟通等相关经验"
            })
        
        return gaps
    
    def _generate_recommendations(self, gaps: List[Dict]) -> List[str]:
        """基于差距生成优化建议"""
        recommendations = []
        
        for gap in gaps:
            recommendations.append(gap['suggestion'])
        
        if not recommendations:
            recommendations.append("简历整体匹配度良好,建议针对性优化项目描述")
        
        return recommendations


if __name__ == "__main__":
    # 测试代码
    matcher = ResumeMatcher()
    
    # 模拟数据
    resume_data = {
        "skills": ["Linux", "Docker", "Python", "Shell", "Git"],
        "experience": ["2022.7-至今  运维工程师"],
        "projects": ["个人博客搭建"],
        "education": ["本科"],
        "full_text": "Linux Docker Python Shell Git 2022年至今 运维工程师 个人博客"
    }
    
    jd_analysis = {
        "required_skills": ["Linux", "Docker", "Kubernetes", "Python"],
        "preferred_skills": ["Ansible", "Prometheus"],
        "experience_years": {"min_years": 2, "max_years": None},
        "is_remote": True,
        "education": "本科"
    }
    
    result = matcher.calculate_match(resume_data, jd_analysis)
    
    import json
    print(json.dumps(result, ensure_ascii=False, indent=2))
