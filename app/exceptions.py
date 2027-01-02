"""业务异常定义：统一错误类型，配合全局异常处理器返回规范响应。"""
class AppError(Exception):
    """所有业务异常的基类。"""
    status_code=500

    def __init__(self,message:str):
        self.message=message
        super().__init__(message)


class UnsupportedFormatError(AppError):
    """不支持的文档格式。"""
    status_code=400


class EmptyDocumentError(AppError):
    """文档内容为空。"""
    status_code=400


class DocumentNotFoundError(AppError):
    """文档不存在。"""
    status_code = 404

class EmbeddingError(AppError):
    """向量化接口调用失败。"""
    status_code = 502

class LLMError(AppError):
    """大模型调用失败。"""
    status_code = 502





