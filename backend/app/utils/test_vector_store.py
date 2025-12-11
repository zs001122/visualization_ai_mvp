"""
测试向量检索模块
"""
import os
from vector_store import MockTemplateVectorStore

def test_mock_search():
    print("Testing Mock Vector Search...")
    
    store = MockTemplateVectorStore(
        persist_directory="./chroma_db",
        template_path="/data/wsx/251208/visualization_ai_mvp/backend/app/data/templates/unified_templates.json"
    )
    store.initialize()
    
    queries = [
        "Show me a bar chart of sales",
        "Trend over time",
        "Correlation between price and quantity",
        "Network relationship"
    ]
    
    for q in queries:
        print(f"\nQuery: {q}")
        results = store.search(q, k=2)
        for r in results:
            print(f"  - [{r['library']}] {r['name']} ({r['chart_type']})")

if __name__ == "__main__":
    test_mock_search()
