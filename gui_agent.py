import customtkinter as ctk
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os, threading, pyperclip, subprocess, webbrowser, json, requests
from agent import RugerAgent

# ثيم ReviOS الاحترافي
ctk.set_appearance_mode("dark")
COLOR_BG = "#0b0b0d"
COLOR_NAV = "#16161a"
COLOR_ACCENT = "#007acc"

class RugerEliteIDE(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Ruger AI - Final Pro IDE 2026")
        self.geometry("1500x920")
        self.configure(fg_color=COLOR_BG)
        
        # إدارة الإعدادات
        self.config_file = "ide_settings.json"
        self.load_settings()
        self.agent = RugerAgent("cursor_prompt.txt")
        self.current_project = os.getcwd() 
        self.current_file = "" 
        self.active_mode = "Chat"

        # تنسيق القوائم الداكنة (Treeview)
        self.style = ttk.Style()
        self.style.theme_use("default")
        self.style.configure("Treeview", background="#1a1a1e", foreground="white", fieldbackground="#1a1a1e", borderwidth=0)
        self.style.map("Treeview", background=[('selected', COLOR_ACCENT)])

        self.setup_layout()
        
        # نظام الاختصارات العالمي (Ctrl+C / Ctrl+V)
        self.bind_all("<Control-v>", lambda e: self.global_paste())
        self.bind_all("<Control-c>", lambda e: self.global_copy())
        self.bind_all("<Control-a>", lambda e: self.global_select_all())

    def load_settings(self):
        if os.path.exists(self.config_file):
            with open(self.config_file, "r") as f: self.settings = json.load(f)
        else:
            self.settings = {"github_token": "", "models": {}}
            self.save_settings()

    def save_settings(self):
        with open(self.config_file, "w") as f: json.dump(self.settings, f, indent=4)

    def setup_layout(self):
        self.grid_columnconfigure(1, weight=1); self.grid_columnconfigure(2, weight=5)
        self.grid_columnconfigure(3, weight=3); self.grid_rowconfigure(0, weight=1)

        # Sidebar
        self.sidebar = ctk.CTkFrame(self, width=70, corner_radius=0, fg_color=COLOR_NAV)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        for icon, name in [("📁", "Explorer"), ("🐙", "GitHub"), ("⚙️", "Settings")]:
            ctk.CTkButton(self.sidebar, text=icon, width=50, height=50, fg_color="transparent", 
                               command=lambda n=name: self.switch_nav(n)).pack(pady=20)

        # Explorer Panel
        self.nav_panel = ctk.CTkFrame(self, width=280, corner_radius=0, fg_color="#121217")
        self.nav_panel.grid(row=0, column=1, sticky="nsew", padx=1)
        self.nav_title = ctk.CTkLabel(self.nav_panel, text="EXPLORER", font=("Orbitron", 12, "bold"), text_color="cyan")
        self.nav_title.pack(pady=15)
        self.nav_content = ctk.CTkFrame(self.nav_panel, fg_color="transparent")
        self.nav_content.pack(fill="both", expand=True)
        self.switch_nav("Explorer")

        # Editor & Terminal Area
        self.mid_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.mid_frame.grid(row=0, column=2, sticky="nsew", padx=10)
        self.toolbar = ctk.CTkFrame(self.mid_frame, height=45, fg_color="#1e1e1e")
        self.toolbar.pack(fill="x", pady=(15, 5))
        ctk.CTkButton(self.toolbar, text="+ New Project", fg_color="#28a745", command=self.create_new_project).pack(side="left", padx=10)
        ctk.CTkButton(self.toolbar, text="📂 Open Folder", fg_color="#007acc", command=self.open_project_folder).pack(side="left")
        ctk.CTkButton(self.toolbar, text="▶ RUN", fg_color="#d32f2f", command=self.manual_run).pack(side="right", padx=10)
        
        self.editor = ctk.CTkTextbox(self.mid_frame, fg_color="#08080a", font=("Consolas", 15), text_color="#abb2bf", border_width=1)
        self.editor.pack(fill="both", expand=True, pady=5)
        self.terminal = ctk.CTkTextbox(self.mid_frame, height=220, fg_color="black", text_color="#00ff41", font=("Consolas", 13))
        self.terminal.pack(fill="x", pady=(5, 15))

        # AI Intelligence Panel
        self.ai_panel = ctk.CTkFrame(self, width=420, corner_radius=0, fg_color=COLOR_NAV)
        self.ai_panel.grid(row=0, column=3, sticky="nsew")
        ctk.CTkLabel(self.ai_panel, text="RUGER AI INTELLIGENCE", text_color="cyan", font=("Orbitron", 13, "bold")).pack(pady=20)
        self.chat_view = ctk.CTkScrollableFrame(self.ai_panel, fg_color="#0a0a0c")
        self.chat_view.pack(fill="both", expand=True, padx=10, pady=5)
        self.input_area = ctk.CTkFrame(self.ai_panel, fg_color="transparent")
        self.input_area.pack(fill="x", padx=15, pady=20)
        self.user_entry = ctk.CTkEntry(self.input_area, placeholder_text="Ask Ruger AI...", height=50)
        self.user_entry.pack(fill="x", pady=(0, 10)); self.user_entry.bind("<Return>", lambda e: self.handle_input())
        btn_box = ctk.CTkFrame(self.input_area, fg_color="transparent"); btn_box.pack(fill="x")
        self.btn_chat = ctk.CTkButton(btn_box, text="CHAT", width=90, fg_color=COLOR_ACCENT, command=lambda: self.set_mode("Chat"))
        self.btn_chat.pack(side="left", padx=2)
        self.btn_agent = ctk.CTkButton(btn_box, text="AGENT", width=90, fg_color="#333", command=lambda: self.set_mode("Agent"))
        self.btn_agent.pack(side="left", padx=2)
        ctk.CTkButton(btn_box, text="➤", width=50, fg_color=COLOR_ACCENT, command=self.handle_input).pack(side="right")

    # --- إدارة الأقسام والوظائف ---
    def switch_nav(self, name):
        self.nav_title.configure(text=name.upper())
        for widget in self.nav_content.winfo_children(): widget.destroy()
        if name == "Explorer":
            self.tree = ttk.Treeview(self.nav_content, show="tree")
            self.tree.pack(fill="both", expand=True, padx=5); self.tree.bind("<<TreeviewSelect>>", self.open_file); self.refresh_files()
        elif name == "GitHub":
            token = self.settings.get("github_token")
            status = "Connected ✅" if token else "Not Linked ❌"
            ctk.CTkLabel(self.nav_content, text="GitHub Control Center", font=("", 14, "bold")).pack(pady=20)
            ctk.CTkLabel(self.nav_content, text=f"Auth Status: {status}").pack(pady=5)
            ctk.CTkButton(self.nav_content, text="🚀 Create & Upload Repo", fg_color="#28a745", command=self.create_github_repo).pack(pady=15, fill="x", padx=10)
            ctk.CTkButton(self.nav_content, text="🔄 Sync Changes", fg_color="#007acc", command=self.sync_github_changes).pack(pady=5, fill="x", padx=10)
            ctk.CTkButton(self.nav_content, text="Link Account", command=self.manual_token_entry).pack(pady=20)

    def manual_token_entry(self):
        clipboard = pyperclip.paste().strip()
        if clipboard.startswith(("ghp_", "github_pat_")):
            if messagebox.askyesno("Smart Paste", "Found token. Use it?"):
                self.save_manual_token(clipboard); return
        self.token_window = ctk.CTkToplevel(self); self.token_window.geometry("400x200"); self.token_window.attributes("-topmost", True)
        ctk.CTkLabel(self.token_window, text="Paste GitHub Token:").pack(pady=10)
        entry = ctk.CTkEntry(self.token_window, width=300); entry.pack(pady=10)
        ctk.CTkButton(self.token_window, text="Save", command=lambda: self.save_manual_token(entry.get())).pack(pady=10)

    def save_manual_token(self, token):
        token = token.strip()
        if token.startswith(("ghp_", "github_pat_")):
            self.settings["github_token"] = token; self.save_settings()
            if hasattr(self, 'token_window'): self.token_window.destroy()
            self.log("✅ GitHub Linked successfully."); self.switch_nav("GitHub")
        else: messagebox.showerror("Error", "Invalid Token format.")

    # --- Git Logic ---
    def create_github_repo(self):
        token = self.settings.get("github_token")
        if not token: return self.log("❌ Link GitHub first.")
        repo_name = os.path.basename(self.current_project); self.log(f"🚀 Creating Repo: {repo_name}...")
        headers = {"Authorization": f"token {token}", "Accept": "application/vnd.github.v3+json"}
        res = requests.post("https://api.github.com/user/repos", json={"name": repo_name, "private": True}, headers=headers)
        if res.status_code == 201:
            url = res.json().get("clone_url"); self.log(f"✅ Created: {url}")
            threading.Thread(target=self.initial_push, args=(url,), daemon=True).start()
        else: self.log(f"❌ API Error: {res.json().get('message')}")

    def initial_push(self, url):
        os.chdir(self.current_project)
        try:
            if not os.path.exists(".git"): subprocess.run(['git', 'init'], capture_output=True)
            subprocess.run(['git', 'add', '.'], capture_output=True)
            subprocess.run(['git', 'commit', '-m', 'Initial push'], capture_output=True)
            subprocess.run(['git', 'branch', '-M', 'main'], capture_output=True)
            subprocess.run(['git', 'remote', 'add', 'origin', url], capture_output=True)
            res = subprocess.run(['git', 'push', '-u', 'origin', 'main'], capture_output=True, text=True)
            if res.returncode == 0: self.after(0, lambda: self.log("🔥 All files uploaded successfully!"))
            else: self.after(0, lambda: self.log(f"❌ Git Error: {res.stderr}"))
        except: self.log("❌ Execution Failed.")

    def sync_github_changes(self):
        os.chdir(self.current_project); self.log("🔄 Syncing changes...")
        try:
            subprocess.run(['git', 'add', '.'], capture_output=True)
            subprocess.run(['git', 'commit', '-m', 'Update'], capture_output=True)
            res = subprocess.run(['git', 'push', 'origin', 'main'], capture_output=True, text=True)
            if res.returncode == 0: self.log("✅ Sync Complete.")
            else: self.log(f"❌ Sync Failed: {res.stderr}")
        except: self.log("❌ Sync execution failed.")

    # --- AI & Terminal ---
    def manual_run(self):
        if not self.current_file: return self.log("⚠️ Select a file first.")
        self.terminal.delete("1.0", tk.END); self.log(f"Running: {os.path.basename(self.current_file)}...")
        try:
            res = subprocess.run(['python', self.current_file], capture_output=True, text=True, timeout=10)
            if res.stdout: self.log(res.stdout)
            if res.stderr: self.log(f"ERROR: {res.stderr}")
        except: self.log("❌ Execution Failed.")

    def handle_input(self):
        q = self.user_entry.get(); self.add_bubble("You", q); self.user_entry.delete(0, tk.END)
        threading.Thread(target=self.run_logic, args=(q,), daemon=True).start()

    def run_logic(self, q):
        os.chdir(self.current_project)
        response = self.agent.ask(q if self.active_mode=="Agent" else f"Reply only as chat: {q}")
        self.after(0, lambda: self.add_bubble("Ruger AI", response))
        self.after(0, self.refresh_files)

    def log(self, t): self.terminal.insert("end", f"> {t}\n"); self.terminal.see("end")

    def add_bubble(self, role, msg):
        align, color = ("e", "#004a77") if role == "You" else ("w", "#1c1c21")
        f = ctk.CTkFrame(self.chat_view, fg_color=color, corner_radius=12); f.pack(pady=8, padx=12, anchor=align)
        ctk.CTkLabel(f, text=msg, wraplength=350, justify="left").pack(padx=12, pady=8)
        self.chat_view._parent_canvas.yview_moveto(1.0)

    def set_mode(self, m):
        self.active_mode = m
        self.btn_chat.configure(fg_color=COLOR_ACCENT if m=="Chat" else "#333")
        self.btn_agent.configure(fg_color="#d32f2f" if m=="Agent" else "#333")

    def refresh_files(self):
        self.tree.delete(*self.tree.get_children())
        if os.path.exists(self.current_project):
            for f in os.listdir(self.current_project):
                if not f.startswith('.'): self.tree.insert("", "end", text=f)

    def open_file(self, event):
        item = self.tree.selection()[0]; fname = self.tree.item(item, "text"); path = os.path.join(self.current_project, fname)
        if os.path.isfile(path):
            self.current_file = path
            with open(path, "r", encoding="utf-8") as f:
                self.editor.delete("1.0", tk.END); self.editor.insert("1.0", f.read())
            self.log(f"Editing: {fname}")

    def global_copy(self):
        try: pyperclip.copy(self.focus_get().get("sel.first", "sel.last"))
        except: pass

    def global_paste(self):
        try: self.focus_get().insert(tk.INSERT, pyperclip.paste())
        except: pass

    def global_select_all(self):
        try: self.focus_get().tag_add("sel", "1.0", "end")
        except: pass

    def open_project_folder(self):
        p = filedialog.askdirectory()
        if p: self.current_project = p; self.refresh_files(); self.log(f"Project: {p}")

    def create_new_project(self):
        p = filedialog.askdirectory()
        if p:
            f = os.path.join(p, "New_Project"); os.makedirs(f, exist_ok=True)
            self.current_project = f; self.refresh_files(); self.log(f"Created: {f}")

if __name__ == "__main__":
    app = RugerEliteIDE(); app.mainloop()