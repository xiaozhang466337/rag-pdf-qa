"""文档加载：支持 PDF / TXT / Markdown 三种格式。"""
import os


from pypdf import PdfReader
from .exceptions import UnsupportedFormatError


def load_document(path: str) -> str:
    """根据文件扩展名读取文档全文，返回纯文本。"""
    ext = os.path.splitext(path)[1].lower()

    if ext == ".pdf":
        reader = PdfReader(path)
        return "".join(page.extract_text() or "" for page in reader.pages)

    if ext in (".txt", ".md"):
        # 先按 UTF-8 读取，失败则退回 GBK（兼容 Windows 记事本旧编码）
        try:
            with open(path, "r", encoding="utf-8") as f:
                return f.read()
        except UnicodeDecodeError:
            with open(path, "r", encoding="gbk") as f:
                return f.read()

    raise UnsupportedFormatError(f"不支持的文档格式：{ext}，仅支持 .pdf / .txt / .md")
