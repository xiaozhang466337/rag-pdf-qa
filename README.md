# RAG-PDF-QA

> 一个轻量化的 RAG（检索增强生成）文档问答工具。
> 手动实现 RAG 核心链路，不依赖 LangChain、Chroma、FAISS 等重型组件，规避 Windows 编译依赖问题，代码清晰易读，适合学习与二次开发。

## ✨ 功能特性

- 📄 支持读取本地 PDF / TXT / Markdown 三种格式的文档
- ✂️ 文本分片 + 重叠窗口，防止上下文断裂
- 🔢 调用通义 DashScope Embedding 接口完成向量化
- 🧮 手写余弦相似度算法，召回相关性最高的文档片段
- 💬 基于文档内容回答问题，有效抑制大模型幻觉
- 🔧 轻量依赖，仅需 `dashscope` + `pypdf`，Windows 下开箱即用

## 🏗️ 架构

```mermaid
flowchart LR
    A[PDF 文档] --> B[文本分片]
    B --> C[Embedding 向量化]
    C --> D[(向量知识库)]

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

**方式一：环境变量（推荐）**

Windows PowerShell：

```powershell
$env:DASHSCOPE_API_KEY = "你的密钥"
python rag_app.py
```

**方式二：IDE 运行配置**

在 IntelliJ IDEA / PyCharm 的 Run Configuration 中添加环境变量 `DASHSCOPE_API_KEY`。

### 4. 运行

```bash
python rag_app.py
```

按提示输入 PDF 完整路径，加载完成后即可开始提问，输入 `exit` 退出。

## 📖 使用示例

```
输入文档完整路径：C:\docs\论文.pdf
✅ PDF加载完成，可以提问，输入exit退出！

你的问题：这篇论文的核心创新点是什么？
回答：本文的核心创新点在于……
```

## 📁 项目结构

```
rag-project/
├── rag_app.py          # 主程序（分片、向量化、检索、问答）
├── requirements.txt    # 依赖清单
├── .env.example        # 密钥配置模板
├── .gitignore          # 忽略密钥与缓存文件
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
| DashScope | 通义千问 Embedding + Qwen 大模型 |
| pypdf | PDF 文本解析 |

## 📄 License

[MIT](LICENSE)
