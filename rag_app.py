import os
import dashscope
from dashscope import TextEmbedding, Generation
from pypdf import PdfReader

# 读取环境变量里的密钥
api_key = os.getenv("DASHSCOPE_API_KEY")
if not api_key:
    print("请先在PowerShell设置DATE_API_KEY环境变量！")
    exit()
dashscope.api_key = api_key

# 文本切分函数
def split_text(text, chunk_size=500, overlap=80):
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
    return chunks

# 计算余弦相似度
def cos_sim(vec1, vec2):
    dot = sum(a*b for a,b in zip(vec1,vec2))
    norm1 = sum(a*a for a in vec1)**0.5
    norm2 = sum(a*a for a in vec2)**0.5
    return dot/(norm1*norm2)

# 向量化
def get_embedding(text):
    rsp = TextEmbedding.call(model=TextEmbedding.Models.text_embedding_v4, input=text)
    print("rsp 的返回值：", rsp)
    if rsp is None or rsp.output is None:
        print("❌ embedding 接口调用失败！")
        return None
    return rsp.output['embeddings'][0]['embedding']


# 加载文档（支持 PDF / TXT / MD）
doc_path = input("输入文档完整路径（支持 .pdf / .txt / .md）：")
ext = os.path.splitext(doc_path)[1].lower()  # 取出扩展名并转为小写
full_text = ""

if ext == ".pdf":
    # PDF：用 PdfReader 逐页提取文字
    reader = PdfReader(doc_path)
    for page in reader.pages:
        full_text += page.extract_text()
elif ext in (".txt", ".md"):
    # 纯文本 / Markdown：直接读整个文件
    # 先按 UTF-8 读，失败则退回 GBK（兼容 Windows 记事本的旧编码）
    try:
        with open(doc_path, "r", encoding="utf-8") as f:
            full_text = f.read()
    except UnicodeDecodeError:
        with open(doc_path, "r", encoding="gbk") as f:
            full_text = f.read()
else:
    print("❌ 暂不支持该格式，目前支持：.pdf / .txt / .md")
    exit()

chunks = split_text(full_text)
# 给所有块生成向量
chunk_embeds = []
for c in chunks:
    chunk_embeds.append( (c, get_embedding(c)) )

print("\n✅ 文档加载完成，可以提问，输入exit退出！")
while True:
    q = input("\n你的问题：")
    if q.strip().lower() == "exit":
        break
    q_emb = get_embedding(q)
    # 找最相似3块
    score_list = []
    for txt,emb in chunk_embeds:
        score_list.append( (cos_sim(q_emb, emb), txt) )
    score_list.sort(reverse=True)
    top3 = [x[1] for x in score_list[:3]]
    context = "\n".join(top3)

    prompt = f"""基于下面文档回答，不要编造内容，不存在的问题就说不知道：
# 【文档】
# {context}
# 【问题】
#  {q}
"""
    resp = Generation.call(
        model="qwen-flash",
        messages=[{"role": "user", "content": prompt}],
        result_format="message"
    )
    print("raw:", resp)
    if resp.status_code == 200 and resp.output:
        print("回答：", resp.output.choices[0].message.content)
    else:
        print("调用失败", resp.code, resp.message)
