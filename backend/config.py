"""
配置管理模块
从环境变量加载配置
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Config:
    """全局配置类"""
    
    # 项目根目录
    BASE_DIR = Path(__file__).parent.parent
    
    # OpenAI 配置
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4-turbo-preview")
    
    # 本地 LLM 配置
    USE_LOCAL_LLM = os.getenv("USE_LOCAL_LLM", "false").lower() == "true"
    LOCAL_MODEL_NAME = os.getenv("LOCAL_MODEL_NAME", "llama2")
    
    # 路径配置
    VECTORSTORE_PATH = Path(os.getenv("VECTORSTORE_PATH", "./data/vectorstore"))
    NOTION_EXPORT_PATH = Path(os.getenv("NOTION_EXPORT_PATH", "./data/notion_export"))
    RESUME_LIBRARY_PATH = Path(os.getenv("RESUME_LIBRARY_PATH", "./data/resumes"))
    
    # 日志配置
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    
    # IT 运维关键词
    IT_OPS_KEYWORDS = os.getenv(
        "IT_OPS_KEYWORDS",
        "Linux,Docker,Kubernetes,Ansible,Prometheus,Grafana,ELK,CI/CD,Shell,Python"
    ).split(",")
    
    # 远程工作关键词
    REMOTE_KEYWORDS = os.getenv(
        "REMOTE_KEYWORDS",
        "remote,远程,异步沟通,自我驱动,在线协作,Slack,Zoom,文档化"
    ).split(",")
    
    # IT 运维技能分类（用于 JD 分析）
    SKILL_CATEGORIES = {
        "操作系统": ["Linux", "CentOS", "Ubuntu", "Red Hat", "Windows Server"],
        "容器化": ["Docker", "Kubernetes", "K8s", "容器编排", "Helm"],
        "监控告警": ["Prometheus", "Grafana", "Zabbix", "Nagios", "监控系统"],
        "日志分析": ["ELK", "Elasticsearch", "Logstash", "Kibana", "Filebeat"],
        "自动化运维": ["Ansible", "Puppet", "Chef", "SaltStack", "自动化脚本"],
        "CI/CD": ["Jenkins", "GitLab CI", "GitHub Actions", "Travis CI"],
        "云平台": ["AWS", "Azure", "阿里云", "腾讯云", "云服务"],
        "脚本语言": ["Shell", "Bash", "Python", "PowerShell"],
        "版本控制": ["Git", "GitHub", "GitLab", "SVN"],
        "网络": ["TCP/IP", "DNS", "负载均衡", "Nginx", "防火墙"],
        "数据库": ["MySQL", "PostgreSQL", "Redis", "MongoDB"],
        "安全": ["SSL/TLS", "VPN", "安全加固", "权限管理"]
    }
    
    # 远程工作能力指标
    REMOTE_WORK_INDICATORS = {
        "协作工具": ["Jira", "Confluence", "Slack", "Teams", "钉钉", "飞书"],
        "文档能力": ["技术文档", "Wiki", "Markdown", "文档化"],
        "自我管理": ["自我驱动", "时间管理", "目标管理", "OKR"],
        "异步沟通": ["异步协作", "邮件沟通", "工单系统"],
        "远程工具": ["VPN", "远程桌面", "SSH", "远程调试"]
    }
    
    @classmethod
    def validate(cls):
        """验证配置"""
        if not cls.USE_LOCAL_LLM and not cls.OPENAI_API_KEY:
            raise ValueError(
                "请设置 OPENAI_API_KEY 或启用本地 LLM (USE_LOCAL_LLM=true)"
            )
        
        # 创建必要的目录
        cls.VECTORSTORE_PATH.mkdir(parents=True, exist_ok=True)
        cls.NOTION_EXPORT_PATH.mkdir(parents=True, exist_ok=True)
        cls.RESUME_LIBRARY_PATH.mkdir(parents=True, exist_ok=True)
        
        return True

# 验证配置
try:
    Config.validate()
except ValueError as e:
    print(f"⚠️  配置警告: {e}")
