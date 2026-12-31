"""检索：用余弦相似度召回与问题最相关的文档片段。"""


def cos_sim(vec1: list, vec2: list) -> float:
    """计算两个向量的余弦相似度，结果越接近 1 表示越相似。"""
    dot = sum(a * b for a, b in zip(vec1, vec2))
    norm1 = sum(a * a for a in vec1) ** 0.5
    norm2 = sum(a * a for a in vec2) ** 0.5
    if norm1 == 0 or norm2 == 0:
        return 0.0
    return dot / (norm1 * norm2)


def retrieve(query_emb: list, chunks: list, top_k: int = 3) -> list:
    """在 chunks（[(text, embedding), ...]）中检索与 query_emb 最相似的 top_k 个。

    返回 [(score, index), ...]，按相似度从高到低排序。
    """
    scores = [(cos_sim(query_emb, emb), i) for i, (_, emb) in enumerate(chunks)]
    scores.sort(key=lambda x: x[0], reverse=True)
    return scores[:top_k]
