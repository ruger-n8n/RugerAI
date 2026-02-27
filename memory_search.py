class RugerMemory:
    def __init__(self):
        self.vectordb = None  # افتراضيًا, يجب تعريف هذا بشكل صحيح في الوقت الفعلي

    def search_memory(self, query):
        """البحث عن كود مشابه لما يطلبه المستخدم"""
        results = self.vectordb.similarity_search(query, k=2)
        return results

# تجربة النواة
if __name__ == "__main__":
    memory = RugerMemory()
    print("🧠 ذاكرة Ruger AI جاهزة للعمل.")