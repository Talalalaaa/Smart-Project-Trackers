import json
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

FILE_NAME = "tasks.json"

# --- CORE LOGIC ---
def load_tasks():
    try:
        with open(FILE_NAME, "r") as file:
            return json.load(file)
    except:
        return []

def save_tasks(tasks):
    with open(FILE_NAME, "w") as file:
        json.dump(tasks, file, indent=4)

class StudyPlannerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Project Tracker v1.0")
        self.root.geometry("900x600")
        self.root.configure(bg="#f0f2f5") 
        
        self.apply_styles()
        self.create_widgets()
        self.refresh_task_list()

    def apply_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", 
                        background="white", 
                        foreground="#333", 
                        rowheight=30, 
                        fieldbackground="white",
                        font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#e1e4e8")
        style.map("Treeview", background=[('selected', '#0078d7')])

    def create_widgets(self):
        # SIDEBAR
        sidebar = tk.Frame(self.root, bg="#2c3e50", width=250)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="Add a Project !" , font=("Segoe UI", 14, "bold"), 
                 bg="#2c3e50", fg="white").pack(pady=20)

        fields = [("Subject:", "subject"), ("Task Title:", "title"), ("Deadline:", "deadline")]
        self.entries = {}
        for label_text, key in fields:
            tk.Label(sidebar, text=label_text, bg="#2c3e50", fg="#bdc3c7", font=("Segoe UI", 9)).pack(anchor="w", padx=20)
            entry = tk.Entry(sidebar, font=("Segoe UI", 10), bd=0, highlightthickness=1)
            entry.pack(fill=tk.X, padx=20, pady=(0, 15))
            self.entries[key] = entry

        tk.Label(sidebar, text="Difficulty:", bg="#2c3e50", fg="#bdc3c7", font=("Segoe UI", 9)).pack(anchor="w", padx=20)
        self.diff_var = tk.StringVar()
        self.diff_dropdown = ttk.Combobox(sidebar, textvariable=self.diff_var, state="readonly")
        self.diff_dropdown['values'] = ("1 - Easy", "2 - Medium", "3 - Hard")
        self.diff_dropdown.current(1)
        self.diff_dropdown.pack(fill=tk.X, padx=20, pady=(0, 20))

        add_btn = tk.Button(sidebar, text="Add Project", bg="#27ae60", fg="white", 
                            font=("Segoe UI", 10, "bold"), command=self.add_task, 
                            relief="flat", cursor="hand2")
        add_btn.pack(fill=tk.X, padx=20, pady=10)

        # MAIN VIEW
        main_view = tk.Frame(self.root, bg="#f0f2f5", padx=20, pady=20)
        main_view.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        tk.Label(main_view, text="Active Projects Dashboard", font=("Segoe UI", 18, "bold"), 
                 bg="#f0f2f5", fg="#050305").pack(anchor="w", pady=(0, 20))

        tree_frame = tk.Frame(main_view, bg="white")
        tree_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("Subject", "Title", "Deadline", "Difficulty")
        self.task_tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        
        for col in columns:
            self.task_tree.heading(col, text=col.upper())
            self.task_tree.column(col, width=100, anchor="center")
        
        self.task_tree.pack(fill=tk.BOTH, expand=True)

        footer = tk.Frame(main_view, bg="#f0f2f5")
        footer.pack(fill=tk.X, pady=15)
        
        delete_btn = tk.Button(footer, text="Delete Selected", bg="#e74c3c", fg="white", 
                               font=("Segoe UI", 9), command=self.delete_task, relief="flat")
        delete_btn.pack(side=tk.RIGHT)

    def add_task(self):
        subject = self.entries['subject'].get().strip()
        title = self.entries['title'].get().strip()
        deadline = self.entries['deadline'].get().strip()
        diff_str = self.diff_var.get()
        diff_level = int(diff_str.split(" - ")[0])

        if not all([subject, title, deadline]):
            messagebox.showwarning("Incomplete", "Please fill in all fields.")
            return

        # --- DUPLICATE CHECKER ---
        tasks = load_tasks()
        # Checks if title already exists (ignoring upper/lower case)
        if any(t['title'].lower() == title.lower() for t in tasks):
            messagebox.showwarning("Duplicate Title", f"A project named '{title}' is already in your list!")
            return
        # -------------------------

        task = {
            "subject": subject, "title": title, "deadline": deadline,
            "difficulty": diff_level, "difficulty_label": diff_str
        }
        
        tasks.append(task)
        save_tasks(tasks)
        
        for entry in self.entries.values(): entry.delete(0, tk.END)
        self.refresh_task_list()

    def refresh_task_list(self):
        for item in self.task_tree.get_children():
            self.task_tree.delete(item)
        
        tasks = load_tasks()
        tasks.sort(key=lambda x: x.get("difficulty", 0), reverse=True)
        
        for t in tasks:
            label = t.get("difficulty_label", "N/A")
            if "Hard" in label: label = "🔥 " + label
            
            self.task_tree.insert("", tk.END, values=(t["subject"], t["title"], t["deadline"], label))

    def delete_task(self):
        selected = self.task_tree.selection()
        if not selected: return
        
        if messagebox.askyesno("Confirm", "Remove this project?"):
            item_values = self.task_tree.item(selected[0])['values']
            tasks = load_tasks()
            # Matching Title and Subject to ensure we delete the right one
            new_tasks = [t for t in tasks if not (t["subject"] == item_values[0] and t["title"] == item_values[1])]
            save_tasks(new_tasks)
            self.refresh_task_list()

if __name__ == "__main__":
    root = tk.Tk()
    app = StudyPlannerApp(root)
    root.mainloop()