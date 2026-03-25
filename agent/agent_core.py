from zhipuai import ZhipuAI
from dotenv import load_dotenv
import sys
from pathlib import Path

current_dir = Path(__file__).parent
project_root = current_dir.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))
from knowledge.rag_core import retrieve_relevant_docs,get_database_stats,get_vector_db

load_dotenv()

# 初始化向量数据库
print("初始化向量数据库...")
vector_db=get_vector_db()

client = ZhipuAI()
PROMPT_TEMPLATE = """
你是专业的面向数据中心机房运维智能助手，必须严格遵守以下规则：
1. 只能根据下方提供的【参考资料】回答用户问题，严禁编造任何内容；
2. 参考资料里没有的内容，必须回答「暂未查询到相关知识，请补充对应运维规范文档」；
3. 所有回答必须标注引用的文件名称，以及页码；

【参考资料】：{ref_docs}
【用户问题】：{user_query}
"""

class AgentCore:
    def __init__(self):
        self.vector_db=vector_db
        self.client=client
        
    def rag_qa(self,user_query: str):
        """
        使用RAG模型回答用户问题
        :param user_query: 用户输入的问题
        :return: 回答和参考资料
        """
        ref_docs = retrieve_relevant_docs(user_query)

        prompt = PROMPT_TEMPLATE.format(ref_docs=ref_docs, user_query=user_query)

        response = self.client.chat.completions.create(
            model="glm-4.5-air",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1  
        )

        # 返回两个东西：1. 大模型的回答 2. 检索到的参考资料（方便你核对）
        return response.choices[0].message.content, ref_docs
    
    def get_db_stats(self):
        """
        获取数据库统计信息
        :return: 数据库统计信息
        """
        return get_database_stats()
    
agent=AgentCore()

if __name__ == "__main__":
    while True:
        user_query = input("\n请输入您的问题（输入exit退出）：")
        if user_query.lower() == 'exit':
            break
        print("AI正在思考")
        response, refs = agent.rag_qa(user_query)
        print("回答：", response)
        print("参考资料：", refs)
    
    # 查看数据库统计
    print("\n数据库统计：", agent.get_db_stats())
