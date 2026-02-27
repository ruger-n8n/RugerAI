import ollama
import os
import shutil
import re
import traceback
import subprocess
from memory import RugerMemory

print("--- [Ruger AI] جاري تشغيل نسخة 'الاستقرار الكامل 2026' ---")

class FileTools:
    @staticmethod
    def run_file(file_path):
        """تشغيل الملف البرمجي مع فحص الحماية من المسارات الفارغة"""
        # الإصلاح الجذري: منع تشغيل مسارات فارغة أو تحتوي مسافات فقط
        if not file_path or not file_path.strip(): 
            return "⚠️ لم يتم العثور على اسم ملف صالح للتشغيل في رد الذكاء الاصطناعي."
        
        # التأكد من أن الملف هو سكريبت بايثون
        if not file_path.endswith('.py'): 
            return f"ℹ️ الملف {file_path} ليس ملف بايثون، تخطي عملية التشغيل."

        try:
            print(f"⚙️ جاري فحص وتشغيل {file_path}...")
            result = subprocess.run(
                ['python', file_path.strip()], 
                capture_output=True, 
                text=True, 
                timeout=15
            )
            
            if result.returncode == 0:
                return f"SUCCESS\n{result.stdout}"
            else:
                return f"ERROR\n{result.stderr}"
        except Exception as e:
            return f"ERROR\nحدث خطأ أثناء محاولة التشغيل: {str(e)}"

    @staticmethod
    def write_file(file_path, content):
        """تنظيف، نسخ احتياطي، وكتابة الملف على القرص"""
        try:
            # تنظيف مسار الملف من الرموز المرفوضة في ويندوز
            clean_path = re.sub(r'[:*?"<>|]', '', file_path).strip()
            
            # تنظيف المحتوى من علامات الماركدوان (Markdown Backticks)
            clean_content = re.sub(r'^```[a-zA-Z]*\n', '', content)
            clean_content = re.sub(r'\n```$', '', clean_content)
            clean_content = clean_content.strip()

            # إنشاء نسخة احتياطية (.bak) للأمان السيبراني
            if os.path.exists(clean_path):
                shutil.copy2(clean_path, f"{clean_path}.bak")
            
            with open(clean_path, "w", encoding="utf-8") as f:
                f.write(clean_content)
            
            # محاولة تشغيل الملف بعد حفظه مباشرة
            execution_result = FileTools.run_file(clean_path)
            return clean_path, execution_result
        except Exception as e:
            return None, f"❌ فشل في كتابة الملف: {str(e)}"

class RugerAgent:
    def __init__(self, prompt_file):
        print("1. جاري تحميل قاعدة بيانات ruger_db...")
        self.memory = RugerMemory()
        self.model_name = "deepseek-coder-v2:16b"
        
        if not os.path.exists(prompt_file):
            raise FileNotFoundError(f"⚠️ ملف التعليمات {prompt_file} مفقود!")
            
        with open(prompt_file, "r", encoding="utf-8") as f:
            self.system_prompt = f.read()

    def ask(self, user_query, is_retry=False):
        # استدعاء السياق من الذاكرة
        related_docs = self.memory.search_memory(user_query)
        context = "\n\n".join([doc.page_content for doc in related_docs])
        
        # توجيهات صارمة للنموذج لضمان التنسيق الصحيح
        instruction = "\n\nALWAYS use this format to save code:\n```python:filename.py\n[CODE]\n```"
        if is_retry:
            instruction = "\n\n⚠️ URGENT: The previous code failed. Analyze the error and provide ONLY the fixed code."

        messages = [
            {"role": "system", "content": self.system_prompt + instruction},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion/Error: {user_query}"}
        ]
        
        print("🤔 Ruger AI يحلل السياق..." if not is_retry else "🛠️ جاري البدء في دورة الإصلاح الذاتي...")
        response = ollama.chat(model=self.model_name, messages=messages)
        answer = response['message']['content']
        
        # البحث عن الكود باستخدام Regex المتطور
        cursor_match = re.search(r'```(?:python:)?([\w\-\.]+)\n(.*?)\n```', answer, re.DOTALL)
        
        if cursor_match:
            f_path, f_res = FileTools.write_file(cursor_match.group(1), cursor_match.group(2))
            
            # تفعيل ميزة الإصلاح الذاتي إذا وجد خطأ برمجي
            if "ERROR" in f_res:
                print(f"⚠️ اكتشاف خلل برمي في {f_path}. جاري إرساله للتحليل وإعادة الإصلاح...")
                error_msg = f"The file {f_path} failed with this error:\n{f_res}\nPlease fix the syntax or logic."
                return self.ask(error_msg, is_retry=True)
            else:
                success_msg = f"✅ تم التشغيل بنجاح:\n{f_res.replace('SUCCESS', '')}"
                print(success_msg)
        
        return answer

if __name__ == "__main__":
    try:
        agent = RugerAgent("cursor_prompt.txt")
        print(f"🚀 Ruger AI (Final Stable 2026) جاهز للعمل يا RUGERIQ!")
        while True:
            q = input("You (RUGERIQ): ")
            if not q.strip(): continue
            if q.lower() in ['exit', 'quit']: break
            agent.ask(q)
    except Exception as e:
        print(f"❌ خطأ فادح في النظام: {e}")
        traceback.print_exc()
        input("اضغط Enter للخروج...")