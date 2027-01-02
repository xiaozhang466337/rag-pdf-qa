"""FastAPI 入口：RAG 文档问答服务。"""
import os
import tempfile
from contextlib import asynccontextmanager

from fastapi.responses import JSONResponse
from . import auth,config,embedding,loader,models,retriever,splitter,store
from . import exceptions

from dashscope import Generation
from fastapi import FastAPI,File,HTTPException,UploadFile,Depends,Request


@asynccontextmanager
async def lifespan(app: FastAPI):
    """服务启动时初始化 DashScope 与数据库。"""
    config.init()
    store.init_db()
    yield


app = FastAPI(
    title="RAG-PDF-QA API",
    description="轻量 RAG 文档问答服务，支持 PDF / TXT / Markdown",
    version="1.0.0",
    lifespan=lifespan,
)
@app.exception_handler(exceptions.AppError)
async def app_error(Request, exc: exceptions.AppError):
    """把所有业务异常统一转成规范的 JSON 响应。"""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message},
    )

@app.get("/health")
def health():
    """健康检查。"""
    return {"status": "ok"}


@app.post("/documents", response_model=models.DocumentResponse)
async def upload_document(file:UploadFile=File(...),_:None=Depends(auth.verify_api_key),):
    """上传文档：切分 → 向量化 → 持久化，返回文档 ID。"""
    suffix = os.path.splitext(file.filename or "")[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    try:
        text = loader.load_document(tmp_path)
    finally:
        os.unlink(tmp_path)  # 处理完立即删除临时文件

    chunks = splitter.split_text(text, config.CHUNK_SIZE, config.OVERLAP)
    embeddings = [embedding.get_embedding(c) for c in chunks]
    doc_id = store.save_document(file.filename or "unknown", chunks, embeddings)

    return models.DocumentResponse(
        document_id=doc_id,
        filename=file.filename or "unknown",
        chunk_count=len(chunks),
    )


@app.post("/ask", response_model=models.AskResponse)
def ask(req:models.AskRequest,_:None=Depends(auth.verify_api_key)):
    """提问：检索最相关片段 → 交给大模型生成回答。"""
    chunks = store.load_chunks(req.document_id)
    if not chunks:
        raise exceptions.DocumentNotFoundError("文档不存在或已被删除")

    q_emb = embedding.get_embedding(req.question)
    top = retriever.retrieve(q_emb, chunks, top_k=config.TOP_K)
    context = "\n\n".join(
        f"[{rank}] {chunks[i][0]}" for rank, (_, i) in enumerate(top, start=1)
    )


    prompt = (
        "基于下面文档内容回答问题，不要编造，如果文档中没有答案就明确说不知道。\n"
        "回答时，请在用到文档内容的句子后面用 [编号] 标注引用来源，例如：……。[1]\n"
        f"【文档】\n{context}\n【问题】\n{req.question}"
    )

    resp = Generation.call(
        model=config.LLM_MODEL,
        messages=[{"role": "user", "content": prompt}],
        result_format="message",
    )
    if resp.status_code != 200 or not resp.output:
        raise exceptions.LLMError(f"模型调用失败：{resp.code} {resp.message}"
        )

    answer = resp.output.choices[0].message.content
    sources = [
        models.Source(
            ref_id=rank,
            chunk_index=i,
            text=chunks[i][0][:200],
            score=round(score, 4),)
        for rank,(score,i) in enumerate(top, start=1)
    ]
    return models.AskResponse(answer=answer, sources=sources)
