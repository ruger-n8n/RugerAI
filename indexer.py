import os
from memory import RugerMemory
from langchain_text_splitters import RecursiveCharacterTextSplitter

def index_project(directory):
    memory = RugerMemory()
    
    # 1. إعداد "المُقطع" الذكي: يقسم الكود لقطع حجمها 1000 حرف مع تداخل بسيط
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000, 
        chunk_overlap=150
    )
    
    print(f"📁 بدء فهرسة المجلد: {directory}")

    # 2. المجلدات التي يجب تجاهلها تماماً (سرعة وأمان)
    ignored_dirs = ['venv', '.git', '__pycache__', 'ruger_db', 'venv_old']

    for root, dirs, files in os.walk(directory):
        # تعديل dirs "في مكانها" ليقوم os.walk بتجاهلها
        dirs[:] = [d for d in dirs if d not in ignored_dirs]
        
        for file in files:
            # سنقوم بفرسة ملفات البايثون والبرومبت أيضاً
            if file.endswith((".py", ".txt")):
                path = os.path.join(root, file)
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        content = f.read()
                        
                        # تقسيم الملف لقطع صغيرة
                        chunks = text_splitter.split_text(content)
                        
                        for i, chunk in enumerate(chunks):
                            # إضافة كل قطعة مع رقمها لسهولة البحث
                            memory.add_code_to_memory(chunk, {"source": path, "chunk": i})
                        
                        print(f"✅ تمت فهرسة: {file} ({len(chunks)} قطع)")
                except Exception as e:
                    print(f"❌ فشل في قراءة {file}: {e}")

if __name__ == "__main__":
    index_project(".")