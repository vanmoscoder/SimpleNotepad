import tkinter as tk
from tkinter import filedialog, messagebox, Menu, scrolledtext, simpledialog
import os

class Notepad:
    def __init__(self, root):
        self.root = root
        self.root.title("Simple Notepad - Untitled")
        self.root.geometry("800x600")
        
        # Initialize the text area
        self.textarea = scrolledtext.ScrolledText(
            self.root,
            wrap=tk.WORD,
            font=("Consolas", 12),
            undo=True,
            maxundo=20,
            autoseparators=True
        )
        self.textarea.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Initialize variables
        self.file_path = None
        self.setup_menu()
        
        # Bind closing event
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Bind keyboard shortcuts
        self.setup_shortcuts()
        
    def setup_menu(self):
        # Create menu bar
        menubar = Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New", command=self.new_file, accelerator="Ctrl+N")
        file_menu.add_command(label="Open", command=self.open_file, accelerator="Ctrl+O")
        file_menu.add_command(label="Save", command=self.save_file, accelerator="Ctrl+S")
        file_menu.add_command(label="Save As", command=self.save_as)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.on_closing)
        
        # Edit menu
        edit_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="Undo", command=self.textarea.edit_undo, accelerator="Ctrl+Z")
        edit_menu.add_command(label="Redo", command=self.textarea.edit_redo, accelerator="Ctrl+Y")
        edit_menu.add_separator()
        edit_menu.add_command(label="Cut", command=self.cut, accelerator="Ctrl+X")
        edit_menu.add_command(label="Copy", command=self.copy, accelerator="Ctrl+C")
        edit_menu.add_command(label="Paste", command=self.paste, accelerator="Ctrl+V")
        edit_menu.add_separator()
        edit_menu.add_command(label="Select All", command=self.select_all, accelerator="Ctrl+A")
        
        # Search menu
        search_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Search", menu=search_menu)
        search_menu.add_command(label="Find", command=self.find_text, accelerator="Ctrl+F")
        
        # Format menu
        format_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Format", menu=format_menu)
        format_menu.add_command(label="Change Font Size", command=self.change_font_size)
        
    def setup_shortcuts(self):
        # Bind keyboard shortcuts
        self.root.bind('<Control-n>', lambda event: self.new_file())
        self.root.bind('<Control-o>', lambda event: self.open_file())
        self.root.bind('<Control-s>', lambda event: self.save_file())
        self.root.bind('<Control-f>', lambda event: self.find_text())
        self.root.bind('<Control-a>', lambda event: self.select_all())
        self.root.bind('<Control-z>', lambda event: self.textarea.edit_undo())
        self.root.bind('<Control-y>', lambda event: self.textarea.edit_redo())
        
    def new_file(self, event=None):
        if self.maybe_save() == False:
            return
        self.textarea.delete(1.0, tk.END)
        self.file_path = None
        self.root.title("Simple Notepad - Untitled")
        
    def open_file(self, event=None):
        if self.maybe_save() == False:
            return
            
        file_path = filedialog.askopenfilename(
            defaultextension=".txt",
            filetypes=[
                ("Text Files", "*.txt"),
                ("Python Files", "*.py"),
                ("All Files", "*.*")
            ]
        )
        
        if file_path:
            self.file_path = file_path
            self.root.title(f"Simple Notepad - {os.path.basename(self.file_path)}")
            
            with open(file_path, "r") as file:
                content = file.read()
                self.textarea.delete(1.0, tk.END)
                self.textarea.insert(1.0, content)
                
    def save_file(self, event=None):
        if self.file_path:
            try:
                content = self.textarea.get(1.0, tk.END)
                with open(self.file_path, "w") as file:
                    file.write(content)
                self.root.title(f"Simple Notepad - {os.path.basename(self.file_path)}")
                return True
            except Exception as e:
                messagebox.showerror("Error", f"Could not save file: {str(e)}")
                return False
        else:
            return self.save_as()
    
    def save_as(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[
                ("Text Files", "*.txt"),
                ("Python Files", "*.py"),
                ("All Files", "*.*")
            ]
        )
        
        if file_path:
            try:
                content = self.textarea.get(1.0, tk.END)
                with open(file_path, "w") as file:
                    file.write(content)
                self.file_path = file_path
                self.root.title(f"Simple Notepad - {os.path.basename(self.file_path)}")
                return True
            except Exception as e:
                messagebox.showerror("Error", f"Could not save file: {str(e)}")
                return False
        return False
    
    def cut(self):
        self.textarea.event_generate("<<Cut>>")
        
    def copy(self):
        self.textarea.event_generate("<<Copy>>")
        
    def paste(self):
        self.textarea.event_generate("<<Paste>>")
        
    def select_all(self, event=None):
        self.textarea.tag_add(tk.SEL, "1.0", tk.END)
        self.textarea.mark_set(tk.INSERT, "1.0")
        self.textarea.see(tk.INSERT)
        return 'break'
        
    def find_text(self, event=None):
        search_term = simpledialog.askstring("Find", "Enter text to find:")
        if search_term:
            # Clear any previous highlights
            self.textarea.tag_remove("found", "1.0", tk.END)
            
            start_pos = "1.0"
            while True:
                pos = self.textarea.search(search_term, start_pos, tk.END)
                if not pos:
                    break
                end_pos = f"{pos}+{len(search_term)}c"
                self.textarea.tag_add("found", pos, end_pos)
                start_pos = end_pos
                
            # Configure the highlight color
            self.textarea.tag_config("found", background="yellow", foreground="black")
            
            if self.textarea.tag_ranges("found"):
                first_match = self.textarea.tag_ranges("found")[0]
                self.textarea.see(first_match)
                self.textarea.mark_set(tk.INSERT, first_match)
        
    def change_font_size(self):
        current_size = int(self.textarea.cget("font").split()[1])
        new_size = simpledialog.askinteger(
            "Font Size", 
            "Enter font size:", 
            initialvalue=current_size,
            minvalue=8,
            maxvalue=72
        )
        if new_size:
            font_family = self.textarea.cget("font").split()[0]
            self.textarea.config(font=(font_family, new_size))
    
    def maybe_save(self):
        """Ask user if they want to save before doing something destructive."""
        content = self.textarea.get(1.0, tk.END).strip()
        
        # If textarea is empty and no file path, no need to save
        if not content and not self.file_path:
            return True
            
        # Check if content has changed compared to file
        if self.file_path:
            try:
                with open(self.file_path, "r") as file:
                    original_content = file.read()
                if content == original_content:
                    return True
            except:
                # If can't read file, assume content changed
                pass
        
        result = messagebox.askyesnocancel(
            "Save Changes",
            "Do you want to save changes to your document?"
        )
        
        if result is True:  # Yes
            return self.save_file()
        elif result is False:  # No
            return True
        else:  # Cancel
            return False
    
    def on_closing(self):
        if self.maybe_save() != False:
            self.root.destroy()

def main():
    root = tk.Tk()
    app = Notepad(root)
    root.mainloop()

if __name__ == "__main__":
    main()