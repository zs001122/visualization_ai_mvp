import os
import json
import pandas as pd
import sqlite3
from typing import Dict, Any, Optional
from openai import OpenAI
from app.models.agent_models import DataProcessOutput
from app.agents.prompts.data_query_prompt import data_query_prompt
from app.utils.data_loader import DataLoader

class SQLExecutor:
    """SQL 查询执行器（基于 SQLite 内存数据库）"""
    
    def __init__(self):
        pass
    
    def execute(self, sql: str, df: pd.DataFrame) -> Dict[str, Any]:
        """
        执行 SQL 查询
        
        Args:
            sql: SQL 查询语句
            df: 输入数据框
            
        Returns:
            包含执行结果或错误信息的字典
        """
        try:
            # 创建内存数据库
            conn = sqlite3.connect(':memory:')
            
            # 预处理 DataFrame，处理不兼容的数据类型
            df_clean = df.copy()
            for col in df_clean.columns:
                # 检查列的数据类型
                if df_clean[col].dtype == 'object':
                    # 将对象类型转换为字符串（处理列表、字典等复杂类型）
                    df_clean[col] = df_clean[col].apply(
                        lambda x: str(x) if not isinstance(x, (str, type(None))) else x
                    )
            
            # 加载数据到 SQLite
            df_clean.to_sql('data_table', conn, index=False, if_exists='replace')
            
            # 处理 SQL 中的保留关键字（如 references）
            # 如果 SQL 包含 SELECT *，需要用反引号包裹列名
            if 'SELECT *' in sql or 'select *' in sql:
                # 获取所有列名并用双引号包裹（SQLite 标准）
                cols = ', '.join([f'"{col}"' for col in df_clean.columns])
                sql = sql.replace('*', cols)
            
            # 执行 SQL 查询
            result = pd.read_sql_query(sql, conn)
            conn.close()
            
            # 验证结果
            if result.empty and len(result.columns) == 0:
                return {
                    'status': 'failed',
                    'error': 'SQL 查询未返回任何结果或列'
                }
            
            # 转换为 JSON 可序列化格式
            result_json = result.to_dict(orient='records')
            
            return {
                'status': 'success',
                'data': result_json,
                'shape': result.shape,
                'columns': result.columns.tolist()
            }
            
        except Exception as e:
            return {
                'status': 'failed',
                'error': str(e)
            }

class DataProcessingAgent:
    def __init__(self, 
                 data_dir: str = "app/data/datasets",
                 model_name: str = "deepseek-ai/DeepSeek-V3"):
        """
        数据处理 Agent（基于 Text2SQL）
        
        Args:
            data_dir: 数据目录路径
            model_name: LLM 模型名称
        """
        self.data_loader = DataLoader(data_dir)
        self.executor = SQLExecutor()
        self.model_name = model_name
        
        # 从环境变量获取 SiliconFlow API 配置
        self.api_key = os.getenv("SILICONFLOW_API_KEY")
        self.api_base = os.getenv("SILICONFLOW_API_BASE", "https://api.siliconflow.cn/v1")
        
        # 初始化 LLM 客户端
        if self.api_key:
            self.client = OpenAI(api_key=self.api_key, base_url=self.api_base)
        else:
            print("警告: SILICONFLOW_API_KEY 未找到。将使用基础规则生成 SQL。")
            self.client = None
    
    async def run(self, 
                  user_query: str,
                  data_filename: str,
                  chart_requirements: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        执行数据处理
        
        Args:
            user_query: 用户查询
            data_filename: 数据文件名
            chart_requirements: 图表需求 (如 {"chart_type": "line", "required_fields": ["year", "count"]})
            
        Returns:
            数据处理结果
        """
        try:
            # Step 1: 加载数据
            df = self.data_loader.load_data(data_filename)
            print(f"✅ 数据加载成功：{len(df)} 行，{len(df.columns)} 列")
            
            # Step 2: 获取数据 Schema
            schema = self.data_loader.get_schema(df)
            
            # Step 3: 生成 SQL 查询
            if self.client:
                sql_info = await self._llm_generate_sql(user_query, schema, chart_requirements)
            else:
                sql_info = self._rule_based_sql(user_query, schema, chart_requirements)
            
            print(f"✅ 生成 SQL：\n{sql_info['sql']}")
            print(f"说明：{sql_info['data_summary']}")
            
            # Step 4: 执行 SQL
            exec_result = self.executor.execute(sql_info['sql'], df)
            
            if exec_result['status'] == 'success':
                print(f"✅ SQL 执行成功：输出 {exec_result['shape'][0]} 行数据")
                return DataProcessOutput(
                    code=sql_info['sql'],
                    processed_data={'records': exec_result['data']},
                    data_summary=sql_info['data_summary'],
                    execution_status='success'
                ).dict()
            else:
                print(f"❌ SQL 执行失败：{exec_result['error']}")
                return DataProcessOutput(
                    code=sql_info['sql'],
                    processed_data=None,
                    data_summary=sql_info['data_summary'],
                    execution_status='failed',
                    error_message=exec_result['error']
                ).dict()
        
        except Exception as e:
            print(f"❌ 数据处理 Agent 执行错误: {e}")
            return DataProcessOutput(
                code="",
                processed_data=None,
                data_summary="",
                execution_status='failed',
                error_message=str(e)
            ).dict()
    
    async def _llm_generate_sql(self, 
                                 user_query: str, 
                                 schema: Dict, 
                                 chart_requirements: Optional[Dict]) -> Dict[str, Any]:
        """使用 LLM 生成 SQL"""
        try:
            # 构建 Prompt - 直接从 prompt 模块中获取
            from app.agents.prompts.data_query_prompt import TEXT2SQL_SYSTEM_PROMPT
            
            system_content = TEXT2SQL_SYSTEM_PROMPT.format(
                data_schema=json.dumps(schema, ensure_ascii=False, indent=2),
                user_query=user_query,
                chart_requirements=json.dumps(chart_requirements or {}, ensure_ascii=False, indent=2)
            )
            
            # 调用 LLM
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_content},
                    {"role": "user", "content": "请生成 SQL 查询语句。"}
                ],
                temperature=0,
                response_format={"type": "json_object"}
            )
            
            # 解析响应
            content = response.choices[0].message.content.strip()
            if content.startswith("```json"):
                content = content[7:-3]
            elif content.startswith("```"):
                content = content[3:-3]
            
            result = json.loads(content)
            
            return {
                'sql': result.get('sql', ''),
                'data_summary': result.get('data_summary', 'LLM 生成的 SQL 查询'),
                'expected_columns': result.get('expected_columns', [])
            }
            
        except Exception as e:
            print(f"LLM SQL 生成失败: {e}，降级到规则模式")
            return self._rule_based_sql(user_query, schema, chart_requirements)
    
    def _rule_based_sql(self, 
                        user_query: str, 
                        schema: Dict, 
                        chart_requirements: Optional[Dict]) -> Dict[str, Any]:
        """基于规则生成 SQL（降级方案）"""
        query_lower = user_query.lower()
        columns = [col['name'] for col in schema['columns']]
        
        # 检查图表类型
        chart_type = chart_requirements.get('chart_type', '') if chart_requirements else ''
        required_fields = chart_requirements.get('required_fields', []) if chart_requirements else []
        
        # 特殊处理：箱线图需要原始数据
        if chart_type == 'boxplot' or any(kw in query_lower for kw in ['箱线图', 'boxplot', '分布']):
            if 'year' in columns and 'cited' in columns:
                return {
                    'sql': "SELECT year, cited FROM data_table WHERE year >= 2000 ORDER BY year",
                    'data_summary': '提取年份和引用数用于箱线图',
                    'expected_columns': ['year', 'cited']
                }
        
        # 常规处理
        if 'year' in columns:
            # 按年份相关的查询
            if any(keyword in query_lower for keyword in ['trend', '趋势', 'over time', '每年', '统计']):
                return {
                    'sql': "SELECT year, COUNT(*) as count FROM data_table GROUP BY year ORDER BY year",
                    'data_summary': '按年份分组统计数量',
                    'expected_columns': ['year', 'count']
                }
            elif any(keyword in query_lower for keyword in ['前', 'top', '最多', '最高']):
                # 统计后排序取前 N
                return {
                    'sql': "SELECT year, COUNT(*) as count FROM data_table GROUP BY year ORDER BY count DESC LIMIT 10",
                    'data_summary': '统计每年文献数并取前 10',
                    'expected_columns': ['year', 'count']
                }
        
        if any(keyword in query_lower for keyword in ['category', 'compare', '对比', '比较']):
            # 按类别统计
            category_col = next((col for col in columns if 'category' in col.lower()), columns[0])
            return {
                'sql': f"SELECT {category_col}, COUNT(*) as count FROM data_table GROUP BY {category_col}",
                'data_summary': f'按 {category_col} 分组统计数量',
                'expected_columns': [category_col, 'count']
            }
        
        # 默认：返回前 20 行
        return {
            'sql': f"SELECT * FROM data_table LIMIT 20",
            'data_summary': '返回前 20 行数据',
            'expected_columns': columns
        }
