"""
向量存储模块
用于问答库的语义检索
"""
import json
from pathlib import Path
from typing import List, Dict, Optional
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import FAISS
from langchain.docstore.document import Document
from backend.config import Config


class QAVectorStore:
    """问答库向量检索系统"""
    
    def __init__(self, qa_data_path: Optional[str] = None):
        """
        初始化向量存储
        
        Args:
            qa_data_path: 问答数据 JSON 文件路径
        """
        self.embeddings = OpenAIEmbeddings(
            openai_api_key=Config.OPENAI_API_KEY
        ) if not Config.USE_LOCAL_LLM else None
        
        self.vectorstore = None
        self.qa_data = None
        
        if qa_data_path:
            self.load_qa_data(qa_data_path)
    
    def load_qa_data(self, qa_data_path: str):
        """加载问答数据"""
        with open(qa_data_path, 'r', encoding='utf-8') as f:
            self.qa_data = json.load(f)
        
        print(f"📚 加载了 {self.qa_data['total_count']} 个问答对")
    
    def build_vectorstore(self, force_rebuild: bool = False):
        """
        构建向量数据库
        
        Args:
            force_rebuild: 是否强制重建 (即使已存在)
        """
        vectorstore_path = Config.VECTORSTORE_PATH / "qa_faiss"
        
        # 检查是否已存在
        if vectorstore_path.exists() and not force_rebuild:
            print("📂 加载已有向量库...")
            self.vectorstore = FAISS.load_local(
                str(vectorstore_path),
                self.embeddings,
                allow_dangerous_deserialization=True  # FAISS 需要这个参数
            )
            print("✅ 向量库加载完成")
            return
        
        if not self.qa_data:
            raise ValueError("请先加载问答数据 (load_qa_data)")
        
        print("🔨 构建向量数据库...")
        
        documents = []
        for qa in self.qa_data['qa_pairs']:
            # 将问题和答案组合成文档
            doc_text = f"问题: {qa['question']}\n回答: {qa['answer']}"
            
            metadata = {
                "category": qa['category'],
                "source_file": qa['source_file'],
                "question": qa['question'],
                "answer": qa['answer']
            }
            
            documents.append(
                Document(page_content=doc_text, metadata=metadata)
            )
        
        # 创建 FAISS 向量库
        self.vectorstore = FAISS.from_documents(
            documents,
            self.embeddings
        )
        
        # 保存到本地
        vectorstore_path.parent.mkdir(parents=True, exist_ok=True)
        self.vectorstore.save_local(str(vectorstore_path))
        
        print(f"✅ 向量库已保存: {vectorstore_path}")
    
    def search_relevant_qa(
        self,
        query: str,
        top_k: int = 15,
        category_filter: Optional[str] = None
    ) -> List[Dict]:
        """
        根据查询检索相关问答
        
        Args:
            query: 查询文本 (通常是职位描述或职位画像)
            top_k: 返回结果数量
            category_filter: 分类过滤 (可选)
            
        Returns:
            相关问答列表
        """
        if not self.vectorstore:
            raise ValueError("向量库未初始化,请先调用 build_vectorstore()")
        
        # 向量检索
        results = self.vectorstore.similarity_search(
            query,
            k=top_k * 2  # 多检索一些,后面过滤
        )
        
        qa_results = []
        seen_questions = set()  # 去重
        
        for doc in results:
            question = doc.metadata['question']
            
            # 去重
            if question in seen_questions:
                continue
            
            # 分类过滤
            if category_filter and doc.metadata['category'] != category_filter:
                continue
            
            qa_results.append({
                "question": question,
                "answer": doc.metadata['answer'],
                "category": doc.metadata['category'],
                "source": doc.metadata['source_file']
            })
            
            seen_questions.add(question)
            
            if len(qa_results) >= top_k:
                break
        
        return qa_results
    
    def search_by_category(
        self,
        category: str,
        top_k: int = 10
    ) -> List[Dict]:
        """
        按分类检索问答
        
        Args:
            category: 分类名称
            top_k: 返回数量
        """
        if not self.qa_data:
            return []
        
        category_qa = [
            qa for qa in self.qa_data['qa_pairs']
            if qa['category'] == category
        ]
        
        return category_qa[:top_k]
    
    def get_all_categories(self) -> List[str]:
        """获取所有分类"""
        if not self.qa_data:
            return []
        
        return list(self.qa_data['categories'].keys())


if __name__ == "__main__":
    # 测试代码
    import sys
    
    # 检查是否有问答数据
    qa_file = "./data/qa_database.json"
    if not Path(qa_file).exists():
        print("⚠️  未找到问答数据,请先运行 notion_processor.py")
        sys.exit(1)
    
    # 初始化
    qa_store = QAVectorStore(qa_file)
    
    # 构建向量库
    qa_store.build_vectorstore()
    
    # 测试检索
    test_query = """
    职位: Linux运维工程师
    技能: Linux, Docker, Kubernetes, 监控系统
    经验: 3年以上
    """
    
    results = qa_store.search_relevant_qa(test_query, top_k=5)
    
    print("\n🔍 检索结果:")
    for i, qa in enumerate(results, 1):
        print(f"\n{i}. [{qa['category']}] {qa['question']}")
        print(f"   {qa['answer'][:100]}...")
