class RugerMemory:
       def __init__(self):
           self.vectordb = None  # Assume vectordb is initialized elsewhere in a real application

       def search_memory(self, query):
           """البحث عن كود مشابه لما يطلعه المستخدم"""
           results = self.vectordb.similarity_search(query, k=2)
           return results

   # تجربة النواة
   if __name__ == "__main__":
       memory = RugerMemory()
       print("🧠 ذاكرة Ruger AI جاهزة للعمل.")
   ```

2. **Run the Script**: Open a terminal in your project directory (where you saved `run_memory_search.py`) and run the script using Python:
   ```bash
   python3 run_memory_search.py
   ```

If you are using Windows, you can open Command Prompt or PowerShell and navigate to the directory containing your script, then execute it by typing `python run_memory_search.py` (assuming Python is installed and added to PATH).

This command will execute the script, and if everything is set up correctly, you should see output similar to: