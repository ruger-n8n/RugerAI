import chromadb
from langchain_community.vectorstores import Chroma
from langchain_ollama import OllamaEmbeddings

class RugerMemory:
    def __init__(self):
        # 1. تحديد مكان حفظ الذاكرة على القرص
        self.persist_directory = "./ruger_db"
        
        # 2. إعداد "المحرك" الذي يحول الكود إلى أرقام (Embeddings)
        # سنستخدم نموذج 'nomic-embed-text' لأنه خفيف وممتاز محلياً
        self.embeddings = OllamaEmbeddings(model="nomic-embed-text")
        
        # 3. إنشاء أو استدعاء قاعدة البيانات
        self.vectordb = Chroma(
            persist_directory=self.persist_directory,
            embedding_function=self.embeddings,
            collection_name="project_code"
        )

    def add_code_to_memory(self, code_text, metadata):
        """إضافة نص برمجي للذاكرة"""
        self.vectordb.add_texts(texts=[code_text], metadatas=[metadata])
        print("✅ تمت إضافة الكود إلى الذاكرة بنجاح!")

    def search_memory(self, query):
        """البحث عن كود مشابه لما يطلبه المستخدم"""
        results = self.vectordb.similarity_search(query, k=2)
        return results

# تجربة النواة
if __name__ == "__main__":
    memory = RugerMemory()
    print("🧠 ذاكرة Ruger AI جاهزة للعمل.")