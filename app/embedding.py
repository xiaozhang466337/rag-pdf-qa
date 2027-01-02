"""向量化：调用 DashScope Embedding 接口把文本转成向量。"""
from dashscope import TextEmbedding

from . import config
from .exceptions import EmbeddingError


def get_embedding(text: str) -> list:
    """调用 text-embedding-v4 模型，返回文本的向量表示。"""
    rsp = TextEmbedding.call(
        model=config.EMBEDDING_MODEL,
        input=text,
    )
    if rsp is None or rsp.output is None:
        raise EmbeddingError("Embedding 接口调用失败，请检查网络与 API Key")
    return rsp.output["embeddings"][0]["embedding"]
