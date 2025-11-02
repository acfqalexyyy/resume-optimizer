"""
PDF 和 DOCX 简历解析工具
"""
import re
from pathlib import Path
from typing import Dict, Optional
import PyPDF2
from docx import Document


class ResumeParser:
    """简历解析器"""
    
    def parse_file(self, file_path: str) -> str:
        """
        解析简历文件,返回文本内容
        
        Args:
            file_path: 简历文件路径
            
        Returns:
            简历文本内容
        """
        file_path = Path(file_path)
        
        if file_path.suffix.lower() == '.pdf':
            return self._parse_pdf(file_path)
        elif file_path.suffix.lower() in ['.docx', '.doc']:
            return self._parse_docx(file_path)
        else:
            raise ValueError(f"不支持的文件格式: {file_path.suffix}")
    
    def _parse_pdf(self, file_path: Path) -> str:
        """解析 PDF 文件"""
        text = ""
        
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page in pdf_reader.pages:
                    text += page.extract_text()
        except Exception as e:
            raise Exception(f"PDF 解析失败: {e}")
        
        return text
    
    def _parse_docx(self, file_path: Path) -> str:
        """解析 DOCX 文件"""
        try:
            doc = Document(file_path)
            text = "\n".join([para.text for para in doc.paragraphs])
            return text
        except Exception as e:
            raise Exception(f"DOCX 解析失败: {e}")
    
    def structure_resume(self, resume_text: str) -> Dict:
        """
        结构化解析简历内容
        
        Returns:
            {
                "name": "姓名",
                "contact": {"email": "", "phone": ""},
                "education": [...],
                "experience": [...],
                "skills": [...],
                "projects": [...]
            }
        """
        return {
            "name": self._extract_name(resume_text),
            "contact": self._extract_contact(resume_text),
            "education": self._extract_education(resume_text),
            "experience": self._extract_experience(resume_text),
            "skills": self._extract_skills(resume_text),
            "projects": self._extract_projects(resume_text),
            "full_text": resume_text
        }
    
    def _extract_name(self, text: str) -> Optional[str]:
        """提取姓名 (简单实现,实际中可能需要更复杂的逻辑)"""
        # 通常姓名在简历开头
        lines = text.split('\n')
        for line in lines[:5]:
            line = line.strip()
            # 简单规则: 2-4个中文字符
            if re.match(r'^[\u4e00-\u9fa5]{2,4}$', line):
                return line
        return None
    
    def _extract_contact(self, text: str) -> Dict:
        """提取联系方式"""
        contact = {}
        
        # 提取邮箱
        email_pattern = r'[\w\.-]+@[\w\.-]+\.\w+'
        email_match = re.search(email_pattern, text)
        if email_match:
            contact['email'] = email_match.group(0)
        
        # 提取电话
        phone_pattern = r'1[3-9]\d{9}'
        phone_match = re.search(phone_pattern, text)
        if phone_match:
            contact['phone'] = phone_match.group(0)
        
        return contact
    
    def _extract_education(self, text: str) -> list:
        """提取教育背景"""
        education = []
        
        # 查找教育背景部分
        edu_section = self._find_section(text, ["教育背景", "教育经历", "Education"])
        
        if edu_section:
            # 简单实现: 提取学校和学历
            lines = edu_section.split('\n')
            for line in lines:
                if any(keyword in line for keyword in ["大学", "学院", "University", "College"]):
                    education.append(line.strip())
        
        return education
    
    def _extract_experience(self, text: str) -> list:
        """提取工作经验"""
        experience = []
        
        # 查找工作经验部分
        exp_section = self._find_section(
            text, 
            ["工作经验", "工作经历", "Work Experience", "Experience"]
        )
        
        if exp_section:
            # 按段落分割
            paragraphs = exp_section.split('\n\n')
            for para in paragraphs:
                if len(para.strip()) > 20:  # 过滤太短的段落
                    experience.append(para.strip())
        
        return experience
    
    def _extract_skills(self, text: str) -> list:
        """提取技能"""
        skills = []
        
        # 查找技能部分
        skill_section = self._find_section(
            text,
            ["技能", "专业技能", "Skills", "技术栈"]
        )
        
        if skill_section:
            # 提取常见技术关键词
            for category_skills in Config.SKILL_CATEGORIES.values():
                for skill in category_skills:
                    if skill.lower() in skill_section.lower():
                        skills.append(skill)
        
        return list(set(skills))
    
    def _extract_projects(self, text: str) -> list:
        """提取项目经验"""
        projects = []
        
        # 查找项目经验部分
        project_section = self._find_section(
            text,
            ["项目经验", "项目经历", "Projects", "项目"]
        )
        
        if project_section:
            # 按段落分割
            paragraphs = project_section.split('\n\n')
            for para in paragraphs:
                if len(para.strip()) > 30:
                    projects.append(para.strip())
        
        return projects
    
    def _find_section(self, text: str, headers: list) -> Optional[str]:
        """
        查找特定部分的内容
        
        Args:
            text: 全文
            headers: 可能的标题列表
            
        Returns:
            该部分的内容
        """
        lines = text.split('\n')
        
        # 查找标题行
        start_idx = None
        for i, line in enumerate(lines):
            if any(header in line for header in headers):
                start_idx = i + 1
                break
        
        if start_idx is None:
            return None
        
        # 查找下一个标题 (作为结束)
        end_idx = len(lines)
        common_headers = [
            "教育", "工作", "项目", "技能", "获奖", "证书",
            "Education", "Experience", "Projects", "Skills", "Awards"
        ]
        
        for i in range(start_idx, len(lines)):
            if any(header in lines[i] for header in common_headers):
                end_idx = i
                break
        
        return '\n'.join(lines[start_idx:end_idx])


# 需要在 utils 中导入 Config
from backend.config import Config


if __name__ == "__main__":
    # 测试代码
    parser = ResumeParser()
    
    # 测试文本
    test_resume = """
    张三
    Email: zhangsan@example.com
    Phone: 13800138000
    
    教育背景
    2018-2022  XX大学  计算机科学与技术  本科
    
    工作经验
    2022.7-至今  ABC公司  运维工程师
    - 负责Linux服务器日常维护
    - 使用Docker部署应用
    - 编写Shell脚本进行自动化运维
    
    项目经验
    个人博客搭建
    使用Docker + Nginx搭建个人技术博客
    
    技能清单
    Linux, Docker, Python, Shell, Git
    """
    
    result = parser.structure_resume(test_resume)
    
    import json
    print(json.dumps(result, ensure_ascii=False, indent=2))
