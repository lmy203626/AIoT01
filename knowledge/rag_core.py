from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from dotenv import load_dotenv
import os
from pathlib import Path

load_dotenv()

SCRIPT_DIR = Path(__file__).parent

# 初始化分块器
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=300,
    chunk_overlap=50,
    separators=["\n\n", "\n", "。", "！", "？", "；", " ", ""]
)

# 配置文件信息
docs_config=[
    {
        "path":str(SCRIPT_DIR/"docs/数据中心基础设施运行维护标准.pdf"),
        "start_page":5,
        "end_page":40,
        "source_type":"national_standard",
        "doc_name":"数据中心基础设施运行维护国标"
    },
    {
        "path":str(SCRIPT_DIR/"docs/数据中心常见故障及其处置办法.pdf"),
        "start_page":0,
        "end_page":11,
        "source_type":"hardware_manual",
        "doc_name":"数据中心常见故障及其处置办法"
    },
    {
        "path": str(SCRIPT_DIR/"docs/浪潮英信服务器 NF5466M6 用户手册 V1.8.pdf"),
        "start_page":75,
        "end_page": 93,
        "source_type": "hardware_manual",
        "doc_name": "服务器常见故障及环境要求"
    }
]

# 全局变量，用于缓存数据库实例
_vector_db=None

def initialize_knowledge_base(force_create:bool=False):
    """
    初始化知识库，若向量数据库不存在或force_create为True，则重新构建
    :param force_create: 是否强制重新创建向量数据库
    :return: 初始化后的向量数据库
    """
    global _vector_db
    
    # 检查数据库是否存在
    dp_path=str(SCRIPT_DIR/"chroma_db")
    db_exists=os.path.exists(dp_path) and os.path.exists(os.path.join(dp_path,"chroma.sqlite3"))
    if not force_create and db_exists:
        print("向量数据库已存在，跳过初始化")
        return get_vector_db()

    # 切分文件
    documents=[]
    for config in docs_config:
        print(f"正在加载：{config['doc_name']}")
        print(f"截取范围: PDF第 {config['start_page'] + 1} 页 至 第 {config['end_page'] + 1} 页")

        loader = PyPDFLoader(config["path"])
        all_pages=loader.load()

        selected_pages= all_pages[config["start_page"]: config["end_page"]+1]
        for page in selected_pages:
            page.metadata['source_type'] = config['source_type']
            page.metadata['doc_name'] = config['doc_name']

        splits = text_splitter.split_documents(selected_pages)
        documents.extend(splits)

    print(f"\n加载完成！总页数：{sum([config['end_page'] - config['start_page'] + 1 for config in docs_config])}")
    print(f"共生成 {len(documents)} 个文本块")

    # 将文本转化为向量，存入向量数据库
    embedding = HuggingFaceEmbeddings(model_name="BAAI/bge-small-zh-v1.5")
    _vector_db=Chroma.from_documents(
        documents=documents,
        embedding=embedding,
        persist_directory=str(SCRIPT_DIR/"chroma_db"),
        collection_name="dc_operation_knowledge_base",
    )
    print(f"向量数据库已成功保存至 {str(SCRIPT_DIR/"chroma_db")} 文件夹")
    return _vector_db

def get_vector_db():
    """
    获取已初始化的向量数据库实例,不存在则重新初始化
    :return: 向量数据库实例
    """
    global _vector_db
    if _vector_db is None:
        if os.path.exists(str(SCRIPT_DIR/"chroma_db")):
            print("向量数据库已存在，尝试加载")
            embedding = HuggingFaceEmbeddings(model_name="BAAI/bge-small-zh-v1.5")
            _vector_db=Chroma(
                persist_directory=str(SCRIPT_DIR/"chroma_db"),
                collection_name="dc_operation_knowledge_base",
                embedding_function=embedding,
            )
            print("向量数据库已成功加载")
        else:
            print("向量数据库不存在，开始初始化")
            initialize_knowledge_base()
    return _vector_db
        
def retrieve_relevant_docs(query:str,top_k:int=3,source_type:str=None):
    """
    检索相关文档片段
    :param query: 用户问题
    :param top_k: 返回最相关的片段数量
    :param source_type: 可选过滤，仅返回指定类型的文档（national_standard/hardware_manual）
    :return: 包含最相关文档片段的字符串
    """
    vector_db=get_vector_db()
    # 设置过滤条件
    search_kwargs={"k": top_k}
    if source_type:
        search_kwargs["filter"] = {"source_type": source_type}

    #相似度查询
    docs=vector_db.similarity_search(query=query,**search_kwargs)
    ref_docs=""
    for i, doc in enumerate(docs):
        ref_docs=(f"\n[片段 {i + 1}]"
                  f"来源：{doc.metadata['doc_name']} | 页码：{doc.metadata['page']+ 1}"
                  f"内容：{doc.page_content}"
                  )

    return ref_docs

def get_database_stats():
    """
    获取数据库统计信息
    :return: 数据库统计信息字典
    """
    try:
        vector_db = get_vector_db()
        # 获取集合信息
        collection = vector_db._collection
        stats = {
            "count": collection.count() if hasattr(collection, 'count') else 'Unknown',
            "name": collection.name if hasattr(collection, 'name') else 'Unknown'
        }
        return stats
    except Exception as e:
        return {"error": str(e)}
