class RugerMemory:
    def __init__(self):
        self.vectordb = None  # 假设这是一个数据库连接或其他对象

    def search_memory(self, query):
        """البحث عن كود مشابه لما يطلبه المستخدم"""
        results = self.vectordb.similarity_search(query, k=2)
        return results

# تجربة النواة
if __name__ == "__main__":
    memory = RugerMemory()
    print("🧠 ذاكرة Ruger AI جاهزة للعمل.")

def main():
    query = "需要搜索的查询"
    results = memory.search_memory(query)
    for result in results:
        print(result)

if __name__ == "__main__":
    main()