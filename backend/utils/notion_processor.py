"""
Notion 导出的 Markdown 问答库处理工具
"""
import re
import json
from pathlib import Path
from typing import List, Dict
from collections import defaultdict


class NotionQAProcessor:
    """处理从 Notion 导出的 Markdown 问答库"""
    
    def __init__(self, export_path: str):
        """
        初始化处理器
        
        Args:
            export_path: Notion 导出文件夹路径
        """
        self.export_path = Path(export_path)
        self.qa_pairs = []
    
    def process_all_markdown(self) -> List[Dict]:
        """
        批量处理所有 Markdown 文件
        
        Returns:
            问答对列表
        """
        if not self.export_path.exists():
            print(f"⚠️  路径不存在: {self.export_path}")
            print(f"请先从 Notion 导出问答库到此目录")
            return []
        
        md_files = list(self.export_path.rglob("*.md"))
        
        print(f"📂 找到 {len(md_files)} 个 Markdown 文件")
        
        for md_file in md_files:
            try:
                qa_pairs = self.parse_markdown_file(md_file)
                self.qa_pairs.extend(qa_pairs)
                print(f"✓ {md_file.name}: {len(qa_pairs)} 个问答")
            except Exception as e:
                print(f"✗ {md_file.name}: 解析失败 - {e}")
        
        print(f"\n📊 总共解析 {len(self.qa_pairs)} 个问答对")
        
        return self.qa_pairs
    
    def parse_markdown_file(self, md_file: Path) -> List[Dict]:
        """
        解析单个 Markdown 文件
        
        支持多种格式:
        1. **问题:** ... **回答:** ...
        2. ## Q: ... A: ...
        3. Q: ... A: ...
        """
        with open(md_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        qa_pairs = []
        
        # 尝试多种解析模式
        patterns = [
            # 模式1: **问题:** ... **回答:** ...
            r'\*\*问题[:\:：]?\*\*\s*(.+?)\s*\*\*回答[:\:：]?\*\*\s*(.+?)(?=\*\*问题|\*\*Q:|$)',
            
            # 模式2: **Q:** ... **A:** ...
            r'\*\*Q[:\:：]?\*\*\s*(.+?)\s*\*\*A[:\:：]?\*\*\s*(.+?)(?=\*\*Q:|\*\*问题:|$)',
            
            # 模式3: Q: ... A: ... (不加粗)
            r'Q[:\:：]\s*(.+?)\s*A[:\:：]\s*(.+?)(?=Q:|$)',
            
            # 模式4: 问题: ... 回答: ...
            r'问题[:\:：]\s*(.+?)\s*回答[:\:：]\s*(.+?)(?=问题:|$)',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, content, re.DOTALL | re.MULTILINE)
            if matches:
                for q, a in matches:
                    qa_pairs.append({
                        "question": q.strip(),
                        "answer": a.strip(),
                        "source_file": md_file.name,
                        "category": self._extract_category(md_file)
                    })
                break  # 找到匹配就停止
        
        # 如果都没匹配到,尝试按标题分割
        if not qa_pairs:
            qa_pairs = self._parse_by_headers(content, md_file)
        
        return qa_pairs
    
    def _parse_by_headers(self, content: str, md_file: Path) -> List[Dict]:
        """
        按 Markdown 标题分割内容
        假设每个二级标题是一个问题
        """
        qa_pairs = []
        
        # 分割二级标题
        sections = re.split(r'\n## (.+?)\n', content)
        
        for i in range(1, len(sections), 2):
            if i + 1 < len(sections):
                question = sections[i].strip()
                answer = sections[i + 1].strip()
                
                if len(question) > 3 and len(answer) > 10:
                    qa_pairs.append({
                        "question": question,
                        "answer": answer,
                        "source_file": md_file.name,
                        "category": self._extract_category(md_file)
                    })
        
        return qa_pairs
    
    def _extract_category(self, md_file: Path) -> str:
        """
        从文件路径提取分类
        
        例如: "面试准备/行为面试/团队协作.md" -> "行为面试"
        """
        parts = md_file.parts
        
        # 尝试从路径中提取分类
        if len(parts) >= 2:
            # 倒数第二个部分可能是分类
            category = parts[-2]
            
            # 过滤掉常见的导出文件夹名
            if category not in ['notion_export', 'export', 'data']:
                return category
        
        # 尝试从文件名提取
        filename = md_file.stem
        
        # 常见分类关键词
        category_keywords = {
            "行为面试": ["行为", "behavioral", "软技能"],
            "技术面试": ["技术", "technical", "编程", "算法"],
            "情景面试": ["情景", "situational", "案例"],
            "运维相关": ["运维", "ops", "devops", "linux"],
            "远程工作": ["远程", "remote", "wfh"],
            "通用问题": ["通用", "general", "常见"]
        }
        
        for category, keywords in category_keywords.items():
            if any(kw in filename.lower() for kw in keywords):
                return category
        
        return "通用"
    
    def save_to_json(self, output_path: str):
        """保存为 JSON 文件"""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 按分类分组
        categorized = self._group_by_category()
        
        data = {
            "total_count": len(self.qa_pairs),
            "categories": {cat: len(pairs) for cat, pairs in categorized.items()},
            "qa_pairs": self.qa_pairs,
            "categorized": categorized
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"\n💾 已保存到: {output_path}")
        print(f"📊 分类统计:")
        for cat, count in data['categories'].items():
            print(f"   - {cat}: {count} 个问答")
    
    def _group_by_category(self) -> Dict[str, List[Dict]]:
        """按分类分组"""
        categorized = defaultdict(list)
        
        for qa in self.qa_pairs:
            categorized[qa['category']].append(qa)
        
        return dict(categorized)
    
    def export_sample(self, output_path: str, sample_size: int = 10):
        """
        导出样本数据供测试
        
        Args:
            output_path: 输出路径
            sample_size: 每个分类的样本数量
        """
        categorized = self._group_by_category()
        
        sample_data = {}
        for category, qa_list in categorized.items():
            sample_data[category] = qa_list[:sample_size]
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(sample_data, f, ensure_ascii=False, indent=2)
        
        print(f"📄 样本数据已保存: {output_path}")


def create_sample_notion_export():
    """
    创建示例 Notion 导出文件
    用于测试
    """
    sample_content = """# 面试问答库

## 介绍一下你自己

**问题:** 请做一个简单的自我介绍

**回答:** 
您好,我是一名IT运维工程师,有X年的Linux系统管理经验。我熟悉Docker容器化技术,能够使用Shell和Python编写自动化脚本。在之前的工作中,我主要负责服务器的日常维护、监控告警系统的搭建以及CI/CD流程的优化。我热衷于学习新技术,经常在个人博客上分享运维经验。

## 为什么选择运维岗位

**问题:** 为什么选择做运维工程师?

**回答:**
我选择运维岗位主要有几个原因:
1. 我喜欢解决实际问题,运维工作能让我接触到各种技术挑战
2. 我对系统稳定性和性能优化很感兴趣
3. 运维是一个需要持续学习的领域,这符合我的职业发展期望
4. 我享受保障服务稳定运行带来的成就感

## 描述一次线上故障处理经历

**问题:** 请描述一次你处理线上故障的经历

**回答:**
有一次我们的Web服务突然响应变慢,用户无法正常访问。我采用了以下步骤排查:

1. **发现问题**: 监控告警显示服务器CPU使用率异常
2. **初步排查**: 通过 top 命令发现某个进程占用大量CPU
3. **定位原因**: 分析日志发现是数据库查询导致的慢查询
4. **临时解决**: 重启服务缓解压力,添加数据库索引
5. **长期优化**: 优化SQL查询,增加缓存机制

最终在30分钟内恢复服务,并确保问题不再复现。这次经历让我深刻认识到监控和快速响应的重要性。
"""
    
    # 创建示例文件
    output_dir = Path("./data/notion_export_sample")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    categories = {
        "行为面试": sample_content,
        "技术面试": """# 技术问题

**问题:** 解释一下 Docker 和虚拟机的区别

**回答:**
Docker 和虚拟机的主要区别:

1. **资源占用**: Docker 更轻量,共享宿主机内核;虚拟机需要完整的OS
2. **启动速度**: Docker 秒级启动;虚拟机需要分钟级
3. **隔离性**: 虚拟机隔离性更强;Docker 进程级隔离
4. **使用场景**: Docker 适合微服务;虚拟机适合需要完全隔离的场景

我在实际工作中主要使用 Docker 进行应用部署,因为它更灵活快速。
"""
    }
    
    for category, content in categories.items():
        file_path = output_dir / f"{category}.md"
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
    
    print(f"✅ 示例文件已创建: {output_dir}")
    
    return str(output_dir)


if __name__ == "__main__":
    # 创建示例数据
    sample_path = create_sample_notion_export()
    
    # 测试处理
    processor = NotionQAProcessor(sample_path)
    qa_pairs = processor.process_all_markdown()
    
    # 保存结果
    processor.save_to_json("./data/qa_database.json")
    
    # 导出样本
    processor.export_sample("./data/qa_sample.json", sample_size=5)
