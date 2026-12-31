"""Pydantic 数据模型：定义 API 的请求与响应结构。"""
from typing import List

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    """提问接口的请求体。"""
    question: str = Field(..., description="用户的问题")
    document_id: str = Field(..., description="文档 ID（由上传接口返回）")


class Source(BaseModel):
    """回答所引用的文档片段。"""
    ref_id:int=Field(...,description="引用编号，对应回答中的[n]")
    chunk_index: int = Field(..., description="片段序号")
    text: str = Field(..., description="片段内容（截断展示）")
    score: float = Field(..., description="与问题的余弦相似度")


class AskResponse(BaseModel):
    """提问接口的响应体。"""
    answer: str = Field(..., description="大模型生成的回答")
    sources: List[Source] = Field(default_factory=list, description="引用的文档片段")


class DocumentResponse(BaseModel):
    """上传接口的响应体。"""
    document_id: str = Field(..., description="文档 ID")
    filename: str = Field(..., description="原始文件名")
    chunk_count: int = Field(..., description="切分后的片段数量")
