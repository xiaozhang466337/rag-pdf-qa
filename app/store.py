"""向量持久化：用 SQLite 存储文档与向量，避免每次重新计算。"""
import json
import sqlite3
import uuid
from datetime import datetime

from . import config


def init_db() -> None:
    """初始化数据库，创建 documents 与 chunks 两张表。"""
    with sqlite3.connect(config.DB_PATH) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS documents ("
            "id TEXT PRIMARY KEY, filename TEXT, created_at TEXT)"
        )
        conn.execute(
            "CREATE TABLE IF NOT EXISTS chunks ("
            "id TEXT PRIMARY KEY, doc_id TEXT, chunk_index INTEGER, "
            "text TEXT, embedding TEXT)"
        )


def save_document(filename: str, chunks: list, embeddings: list) -> str:
    """保存一个文档及其所有片段的向量，返回文档 ID。"""
    doc_id = uuid.uuid4().hex
    with sqlite3.connect(config.DB_PATH) as conn:
        conn.execute(
            "INSERT INTO documents (id, filename, created_at) VALUES (?, ?, ?)",
            (doc_id, filename, datetime.now().isoformat()),
        )
        for i, (text, emb) in enumerate(zip(chunks, embeddings)):
            conn.execute(
                "INSERT INTO chunks (id, doc_id, chunk_index, text, embedding) "
                "VALUES (?, ?, ?, ?, ?)",
                (f"{doc_id}:{i}", doc_id, i, text, json.dumps(emb)),
            )
    return doc_id


def load_chunks(doc_id: str) -> list:
    """读取指定文档的所有片段，返回 [(text, embedding), ...]。"""
    with sqlite3.connect(config.DB_PATH) as conn:
        rows = conn.execute(
            "SELECT chunk_index, text, embedding FROM chunks "
            "WHERE doc_id = ? ORDER BY chunk_index",
            (doc_id,),
        ).fetchall()
    return [(text, json.loads(emb)) for _, text, emb in rows]
