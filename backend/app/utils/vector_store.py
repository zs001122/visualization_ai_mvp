"""
向量检索模块框架
负责模板的向量化存储和检索
"""

import json
import os
import httpx
from typing import List, Dict, Any, Optional
from pathlib import Path
try:
    from langchain_community.vectorstores import Chroma
    from langchain_community.embeddings import OpenAIEmbeddings
except ImportError:
    # Fallback for older versions
    from langchain.vectorstores import Chroma
    from langchain.embeddings import OpenAIEmbeddings

# 加载环境变量
from dotenv import load_dotenv
load_dotenv()
try:
    from langchain_core.documents import Document
except ImportError:
    from langchain.schema import Document
from langchain.embeddings.base import Embeddings


class CustomEmbeddings(Embeddings):
    """自定义 Embedding 类，调用远程 Embedding API"""
    
    def __init__(self, url: str = None, model: str = None):
        # 优先使用传入参数，其次使用环境变量，最后使用默认值
        self.url = url or os.getenv('EMBEDDING_API_URL', 'http://36.141.21.178:8004/v1/embeddings')
        self.modelname = model or os.getenv('EMBEDDING_MODEL', 'bge-m3')
    
    async def call_embedding_api(self, texts: List[str]):
        """调用远程 embedding API"""
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(
                self.url,
                headers={"Content-Type": "application/json"},
                json={"model": self.modelname, "input": texts, "return_sparse": True}
            )
            resp.raise_for_status()
            return resp.json()
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """同步版本 - 批量文档嵌入"""
        import asyncio
        import nest_asyncio
        
        # 允许嵌套事件循环
        nest_asyncio.apply()
        
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # 如果事件循环已经在运行，使用 run_in_executor
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(self._sync_embed_documents, texts)
                    return future.result()
            else:
                result = loop.run_until_complete(self.call_embedding_api(texts))
        except RuntimeError:
            # 没有事件循环，创建新的
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(self.call_embedding_api(texts))
        
        return [item['embedding'] for item in result['data']]
    
    def _sync_embed_documents(self, texts: List[str]) -> List[List[float]]:
        """在新事件循环中执行异步调用"""
        import asyncio
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(self.call_embedding_api(texts))
            return [item['embedding'] for item in result['data']]
        finally:
            loop.close()
    
    def embed_query(self, text: str) -> List[float]:
        """同步版本 - 单个查询嵌入"""
        import asyncio
        import nest_asyncio
        
        # 允许嵌套事件循环
        nest_asyncio.apply()
        
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # 如果事件循环已经在运行，使用 run_in_executor
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(self._sync_embed_query, text)
                    return future.result()
            else:
                result = loop.run_until_complete(self.call_embedding_api([text]))
        except RuntimeError:
            # 没有事件循环，创建新的
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(self.call_embedding_api([text]))
        
        return result['data'][0]['embedding']
    
    def _sync_embed_query(self, text: str) -> List[float]:
        """在新事件循环中执行异步调用"""
        import asyncio
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(self.call_embedding_api([text]))
            return result['data'][0]['embedding']
        finally:
            loop.close()

class TemplateVectorStore:
    def __init__(self, persist_directory: str, template_path: str):
        self.persist_directory = persist_directory
        self.template_path = template_path
        
        # 使用自定义 Embedding API
        self.embeddings = CustomEmbeddings()
        self.vector_store = None
        
    def initialize(self):
        """初始化向量库"""
        if os.path.exists(self.persist_directory) and os.listdir(self.persist_directory):
            # 加载现有向量库
            self.vector_store = Chroma(
                persist_directory=self.persist_directory, 
                embedding_function=self.embeddings
            )
            print(f"已从 {self.persist_directory} 加载现有向量库")
        else:
            # 创建新向量库
            self._build_index()
            
    def _build_index(self):
        """构建向量索引（分批处理）"""
        print("正在构建新的向量索引...")
        
        # 加载模板数据
        with open(self.template_path, 'r', encoding='utf-8') as f:
            templates = json.load(f)
        
        print(f"总共 {len(templates)} 个模板")
        
        # 分批处理，每批 20 个
        batch_size = 20
        all_documents = []
        
        for i in range(0, len(templates), batch_size):
            batch_templates = templates[i:i+batch_size]
            batch_documents = []
            
            for t in batch_templates:
                # 构建用于检索的文本描述
                content = f"""
                Name: {t['name']}
                Chart Type: {t['chart_type']}
                Task Type: {t['task_type']}
                Description: {t['description']}
                Keywords: {', '.join(t['match_keywords'])}
                """
                
                # 元数据 - 添加 task_type 用于过滤
                metadata = {
                    "id": t['id'],
                    "name": t['name'],
                    "chart_type": t['chart_type'],
                    "library": t['library'],
                    "task_type": t.get('task_type', 'general')  # 添加 task_type 元数据
                }
                
                batch_documents.append(Document(page_content=content, metadata=metadata))
            
            all_documents.extend(batch_documents)
            print(f"  处理了 {len(all_documents)}/{len(templates)} 个模板...")
        
        print("开始創建向量库...")
        # 创建向量库（分批添加）
        self.vector_store = Chroma(
            embedding_function=self.embeddings,
            persist_directory=self.persist_directory
        )
        
        # 分批添加文档
        for i in range(0, len(all_documents), batch_size):
            batch = all_documents[i:i+batch_size]
            texts = [doc.page_content for doc in batch]
            metadatas = [doc.metadata for doc in batch]
            
            try:
                self.vector_store.add_texts(texts=texts, metadatas=metadatas)
                print(f"  已添加 {min(i+batch_size, len(all_documents))}/{len(all_documents)} 个文档")
            except Exception as e:
                print(f"  批次 {i//batch_size + 1} 失败: {e}")
                # 如果批次太大，尝试更小的批次
                if batch_size > 5:
                    smaller_batch_size = 5
                    for j in range(0, len(batch), smaller_batch_size):
                        small_batch = batch[j:j+smaller_batch_size]
                        small_texts = [doc.page_content for doc in small_batch]
                        small_metadatas = [doc.metadata for doc in small_batch]
                        self.vector_store.add_texts(texts=small_texts, metadatas=small_metadatas)
                        print(f"    小批次添加: {i+j+len(small_batch)}/{len(all_documents)}")
        
        self.vector_store.persist()
        print(f"✅ 已索引 {len(all_documents)} 个模板")
        
    def search(self, query: str, k: int = 3, filter_dict: Optional[Dict] = None) -> List[Dict]:
        """
        检索相似模板
        
        Args:
            query: 用户查询或意图描述
            k: 返回结果数量
            filter_dict: 过滤条件，如 {"library": "vega-lite"}
            
        Returns:
            List[Dict]: 包含模板ID和相似度的列表
        """
        if not self.vector_store:
            raise ValueError("Vector store not initialized. Call initialize() first.")
            
        results = self.vector_store.similarity_search_with_score(
            query, 
            k=k,
            filter=filter_dict
        )
        
        return [
            {
                "id": doc.metadata["id"],
                "name": doc.metadata["name"],
                "chart_type": doc.metadata["chart_type"],
                "library": doc.metadata["library"],
                "task_type": doc.metadata.get("task_type", "general"),  # 返回 task_type
                "score": score,
                "content": doc.page_content
            }
            for doc, score in results
        ]

# 模拟Mock版本用于无API Key环境测试
class MockTemplateVectorStore:
    def __init__(self, persist_directory: str, template_path: str):
        self.template_path = template_path
        with open(self.template_path, 'r', encoding='utf-8') as f:
            self.templates = json.load(f)
            
    def initialize(self):
        print("已初始化模拟向量库")
        
    def search(self, query: str, k: int = 3, filter_dict: Optional[Dict] = None) -> List[Dict]:
        """简单的关键词匹配模拟检索"""
        query_terms = query.lower().split()
        results = []
        
        for t in self.templates:
            # 检查过滤条件
            if filter_dict:
                match = True
                for key, value in filter_dict.items():
                    if t.get(key) != value:
                        match = False
                        break
                if not match:
                    continue
            
            # 计算简单分数
            score = 0
            # 扩大搜索范围：包括 name, description, chart_type, task_type, match_keywords
            search_text_parts = [
                t.get('name', ''),
                t.get('description', ''),
                t.get('chart_type', ''),
                t.get('task_type', ''),
                ' '.join(t.get('match_keywords', []))
            ]
            text = ' '.join(search_text_parts).lower()
            
            for term in query_terms:
                if term in text:
                    score += 1
            
            if score > 0:
                results.append({
                    "id": t['id'],
                    "name": t['name'],
                    "chart_type": t['chart_type'],
                    "library": t['library'],
                    "score": score, # Mock分数越高越好，Chroma分数越低越好，这里仅作演示
                    "content": t['description']
                })
                
        # 排序并返回前k个
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:k]
