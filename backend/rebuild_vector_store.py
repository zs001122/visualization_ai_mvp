"""
重建向量存储脚本
使用自定义 Embedding API 重新构建 ChromaDB 向量库
"""
import os
import shutil
from app.utils.vector_store import TemplateVectorStore
import json

def main():
    # 配置
    chroma_db_path = './chroma_db'
    template_path = 'app/data/templates/unified_templates.json'
    
    print("=" * 70)
    print("重建向量存储")
    print("=" * 70)
    
    # 1. 检查模板文件
    print(f"\n📂 检查模板文件: {template_path}")
    if not os.path.exists(template_path):
        print(f"❌ 模板文件不存在: {template_path}")
        return
    
    with open(template_path, 'r', encoding='utf-8') as f:
        templates = json.load(f)
    print(f"✅ 找到 {len(templates)} 个模板")
    
    # 2. 删除旧的向量库
    if os.path.exists(chroma_db_path):
        print(f"\n🗑️  删除旧的向量库: {chroma_db_path}")
        shutil.rmtree(chroma_db_path)
        print("✅ 已删除")
    
    # 3. 构建新的向量库
    print(f"\n🔨 开始构建向量库...")
    print("   这可能需要几分钟时间，请耐心等待...")
    
    try:
        store = TemplateVectorStore(chroma_db_path, template_path)
        store.initialize()
        print("✅ 向量库构建成功！")
    except Exception as e:
        print(f"❌ 构建失败: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # 4. 验证向量库
    print("\n🧪 验证向量库...")
    
    # 检查文档数量
    if hasattr(store.vector_store, '_collection'):
        count = store.vector_store._collection.count()
        print(f"   文档总数: {count}")
        
        if count == 0:
            print("❌ 向量库为空！")
            return
    
    # 5. 测试检索
    print("\n🔍 测试向量检索...")
    test_queries = [
        "trend over time",
        "比较不同类别",
        "显示分布",
    ]
    
    for query in test_queries:
        results = store.search(query, k=3)
        print(f"\n   查询: \"{query}\"")
        print(f"   结果数量: {len(results)}")
        for i, r in enumerate(results[:3], 1):
            print(f"      {i}. {r['name']} ({r['chart_type']}) - 分数: {r['score']:.4f}")
    
    print("\n" + "=" * 70)
    print("🎉 向量存储重建完成！")
    print("=" * 70)

if __name__ == "__main__":
    main()
