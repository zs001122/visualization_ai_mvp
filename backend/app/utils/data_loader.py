"""
数据加载与Schema提取工具
负责加载CSV/JSON数据，并提取供LLM理解的元数据
"""

import pandas as pd
import json
from pathlib import Path
from typing import Dict, Any, Union, List

class DataLoader:
    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir)
        
    def load_data(self, filename: str) -> pd.DataFrame:
        """加载数据文件"""
        file_path = self.data_dir / filename
        if not file_path.exists():
            raise FileNotFoundError(f"Data file not found: {filename}")
            
        suffix = file_path.suffix.lower()
        
        if suffix == '.csv':
            # 尝试不同的编码和分隔符
            encodings = ['utf-8', 'utf-16', 'gbk', 'utf-16le']
            separators = [',', '\t']
            
            for encoding in encodings:
                for sep in separators:
                    try:
                        return pd.read_csv(file_path, encoding=encoding, sep=sep)
                    except:
                        continue
            raise ValueError(f"Could not read CSV file {filename} with any supported encoding")
            
        elif suffix == '.json':
            try:
                # 尝试直接读取
                return pd.read_json(file_path)
            except ValueError:
                # 如果直接读取失败（例如嵌套结构），尝试加载为Python对象再规范化
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                # 如果是列表，直接转换
                if isinstance(data, list):
                    return pd.json_normalize(data)
                # 如果是字典，可能数据在某个key下
                elif isinstance(data, dict):
                    # 简单的启发式：找最长的列表作为数据
                    max_len = 0
                    target_key = None
                    for k, v in data.items():
                        if isinstance(v, list) and len(v) > max_len:
                            max_len = len(v)
                            target_key = k
                    if target_key:
                        return pd.json_normalize(data[target_key])
                    else:
                        return pd.json_normalize([data])
                else:
                    raise ValueError("Unsupported JSON structure")
        else:
            raise ValueError(f"Unsupported file format: {suffix}")

    def get_schema(self, df: pd.DataFrame, max_samples: int = 3) -> Dict[str, Any]:
        """提取数据Schema供LLM使用"""
        schema = {
            "columns": [],
            "row_count": len(df)
        }
        
        for col in df.columns:
            # 获取列的数据类型
            dtype = str(df[col].dtype)
            
            # 获取非空样本值
            samples = df[col].dropna().head(max_samples).tolist()
            
            # 统计空值比例
            null_ratio = df[col].isnull().mean()
            
            col_info = {
                "name": col,
                "type": dtype,
                "samples": samples,
                "null_ratio": round(null_ratio, 2)
            }
            
            # 如果是数值类型，添加统计信息
            if pd.api.types.is_numeric_dtype(df[col]):
                col_info["min"] = float(df[col].min()) if not df[col].empty else None
                col_info["max"] = float(df[col].max()) if not df[col].empty else None
                
            # 如果是分类类型（唯一值较少），列出所有唯一值
            try:
                if df[col].nunique() < 10:
                    col_info["unique_values"] = df[col].unique().tolist()
            except TypeError:
                # 处理不可哈希类型（如列表）
                pass
                
            schema["columns"].append(col_info)
            
        return schema

    def get_schema_string(self, filename: str) -> str:
        """获取格式化的Schema字符串，直接用于Prompt"""
        df = self.load_data(filename)
        schema = self.get_schema(df)
        return json.dumps(schema, indent=2, ensure_ascii=False)

if __name__ == "__main__":
    # 测试代码
    loader = DataLoader("/data/wsx/251208/visualization_ai_mvp/backend/app/data/datasets")
    
    print("--- Literature Data Schema ---")
    try:
        print(loader.get_schema_string("literature.json"))
    except Exception as e:
        print(f"Error loading literature.json: {e}")
        
    print("\n--- Sentiment Data Schema ---")
    try:
        print(loader.get_schema_string("sentiment.csv"))
    except Exception as e:
        print(f"Error loading sentiment.csv: {e}")
