"""全局配置：模型名称、RAG 参数、数据库路径等。"""
import os

import dashscope

# 模型配置
EMBEDDING_MODEL = "text-embedding-v4"
LLM_MODEL = "qwen-flash"

# RAG 参数
CHUNK_SIZE = 500       # 文本分片大小（字符数）
OVERLAP = 80           # 相邻分片重叠字符数
TOP_K = 3              # 检索返回的片段数量

# 向量持久化数据库文件
DB_PATH = "rag_store.db"
# 服务自身的访问密钥（注意：和 DASHSCOPE_API_KEY 是两回事）
API_KEY = os.getenv("DASHSCOPE_API_KEY","dev-secret-key")


def init() -> None:
    """初始化 DashScope 客户端，从环境变量读取 API Key。"""
    api_key = os.getenv("DASHSCOPE_API_KEY")
    if not api_key:
        raise RuntimeError(
            "未设置 DASHSCOPE_API_KEY 环境变量。请先设置：\n"
            '  PowerShell: $env:DASHSCOPE_API_KEY = "你的密钥"'
        )
    dashscope.api_key = api_key
