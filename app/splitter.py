"""文本分片：把长文本切成带重叠的小块。"""


def split_text(text: str, chunk_size: int = 500, overlap: int = 80) -> list:
    """按固定长度切分文本，相邻块之间保留 overlap 字符的重叠。"""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
    return chunks
