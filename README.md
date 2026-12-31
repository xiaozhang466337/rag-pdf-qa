# RAG-PDF-QA

> 一个轻量化的 RAG（检索增强生成）文档问答服务。
> 手动实现 RAG 核心链路，不依赖 LangChain、Chroma、FAISS 等重型组件，规避 Windows 编译依赖问题，代码清晰易读，适合学习与二次开发。

## ✨ 功能特性

- 📄 支持读取本地 PDF / TXT / Markdown 三种格式的文档
- 🌐 基于 FastAPI 提供 REST API 服务（上传文档 + 提问）
- 💾 用 SQLite 持久化向量，避免每次重新计算
- ✂️ 文本分片 + 重叠窗口，防止上下文断裂
- 🔢 调用通义 DashScope Embedding 接口完成向量化
- 🧮 手写余弦相似度算法，召回相关性最高的文档片段
- 💬 基于文档内容回答问题，有效抑制大模型幻觉，并附带引用来源

## 🏗️ 架构

```mermaid
flowchart LR
    A[文档] --> B[文本分片]
    B --> C[Embedding 向量化]
    C --> D[(SQLite 向量库)]

    E[用户提问] --> F[Embedding 向量化]
    F --> G[余弦相似度检索]
    D --> G
    G --> H[Top-3 相关片段]
    H --> I[拼接 Prompt]
    I --> J[Qwen 大模型]
    J --> K[生成回答]
```

## 🚀 快速开始

### 1. 环境要求

- Python 3.9+
- 阿里云百炼 DashScope API Key（[免费申请](https://bailian.console.aliyun.com)）

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置密钥

Windows PowerShell：

```powershell
$env:DASHSCOPE_API_KEY = "你的密钥"
```

### 4. 启动 API 服务

```bash
uvicorn app.main:app --reload
```

启动后访问：
- 交互式 API 文档：<http://127.0.0.1:8000/docs>
- 健康检查：<http://127.0.0.1:8000/health>

## 📡 API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/documents` | 上传文档（multipart），返回 `document_id` |
| POST | `/ask` | 提问，返回回答与引用来源 |
| GET | `/health` | 健康检查 |

**上传文档示例**（curl）：

```bash
curl -X POST http://127.0.0.1:8000/documents \
  -F "file=@C:\docs\论文.pdf"
```

**提问示例**：

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "这篇论文的核心创新点是什么？", "document_id": "上一步返回的ID"}'
```

## 📖 命令行版本

项目同时保留了一个命令行版 `rag_app.py`（无需启动服务，直接交互问答）：

```bash
python rag_app.py
```

## 📁 项目结构

```
rag-project/
├── app/
│   ├── main.py          # FastAPI 入口与路由
│   ├── config.py        # 全局配置
│   ├── models.py        # Pydantic 数据模型
│   ├── loader.py        # 文档加载（PDF/TXT/MD）
│   ├── splitter.py      # 文本分片
│   ├── embedding.py     # 向量化
│   ├── retriever.py     # 余弦相似度检索
│   └── store.py         # SQLite 向量持久化
├── rag_app.py           # 命令行版（旧版保留）
├── requirements.txt     # 依赖清单
├── .env.example         # 密钥配置模板
├── .gitignore           # 忽略密钥与缓存文件
└── README.md
```

## 🧠 工作原理

本项目实现了一个最简化的 RAG 流程，共四步：

1. **分片（Chunking）** — 将长文档切成约 500 字符的小块，相邻块重叠 80 字符，避免语义被截断。
2. **向量化（Embedding）** — 使用 `text-embedding-v4` 模型把每个文本块转成高维向量。
3. **检索（Retrieval）** — 把用户问题同样向量化，用余弦相似度找出最相关的 3 个文本块。
4. **生成（Generation）** — 将检索到的上下文与问题拼成 Prompt，交给 `qwen-flash` 模型生成回答，抑制幻觉。

## 🛠️ 技术栈

| 组件 | 说明 |
|------|------|
| Python | 主开发语言 |
| FastAPI | Web 框架，提供 REST API |
| SQLite | 向量持久化存储 |
| DashScope | 通义千问 Embedding + Qwen 大模型 |
| pypdf | PDF 文本解析 |

## 📄 License

[MIT](LICENSE)
