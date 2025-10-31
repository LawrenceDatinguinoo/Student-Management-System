import tkinter as tk
from tkinter import ttk, messagebox
import database
import sys

class Login(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Login - Student Management System")
        self.geometry("400x280")
        self.configure(bg="#34495E")
        self.resizable(False, False)
        
        # Center window on screen
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (400 // 2)
        y = (self.winfo_screenheight() // 2) - (280 // 2)
        self.geometry(f'400x280+{x}+{y}')
        
        self.create_widgets()

    def create_widgets(self):
        # Title
        tk.Label(
            self, 
            text="Student Management System", 
            bg="#34495E", 
            fg="white", 
            font=("Arial", 16, "bold")
        ).pack(pady=20)

        # Username
        ttk.Label(self, text="Username", background="#34495E", foreground="white").pack(pady=5)
        self.username_entry = ttk.Entry(self, width=30, font=("Arial", 10))
        self.username_entry.pack(pady=5)
        # Bind Enter key to username field
        self.username_entry.bind('<Return>', lambda e: self.password_entry.focus())

        # Password Frame (to hold entry and button)
        ttk.Label(self, text="Password", background="#34495E", foreground="white").pack(pady=5)
        
        password_frame = tk.Frame(self, bg="#34495E")
        password_frame.pack(pady=5)
        
        self.password_entry = ttk.Entry(password_frame, show="*", width=23, font=("Arial", 10))
        self.password_entry.pack(side="left", padx=(0, 5))
        # Bind Enter key to password field
        self.password_entry.bind('<Return>', lambda e: self.login())
        
        # Show/Hide Password Button
        self.show_password_btn = tk.Button(
            password_frame,
            text="👁",
            command=self.toggle_password,
            bg="#2C3E50",
            fg="white",
            font=("Arial", 10),
            width=3,
            cursor="hand2",
            relief="flat"
        )
        self.show_password_btn.pack(side="left")
        
        self.password_visible = False

        # Login Button
        login_btn = tk.Button(
            self, 
            text="Login", 
            command=self.login,
            bg="#1ABC9C",
            fg="white",
            font=("Arial", 12, "bold"),
            width=20,
            cursor="hand2",
            relief="flat"
        )
        login_btn.pack(pady=20)
        
        # Set focus to username field on startup
        self.username_entry.focus()

    def toggle_password(self):
        """Toggle password visibility"""
        if self.password_visible:
            self.password_entry.config(show="*")
            self.show_password_btn.config(text="👁")
            self.password_visible = False
        else:
            self.password_entry.config(show="")
            self.show_password_btn.config(text="🔒")
            self.password_visible = True

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not username or not password:
            messagebox.showwarning("Validation", "Please enter both username and password.")
            return
            
        try:
            if database.authenticate(username, password):
                self.withdraw()  # Hide login window
                self.show_loading()
            else:
                messagebox.showerror("Login Failed", "Invalid username or password.")
                self.password_entry.delete(0, 'end')
                self.password_entry.focus()
        except Exception as e:
            messagebox.showerror("Error", f"Authentication error: {str(e)}")
            print(f"Login error: {e}")

    def show_loading(self):
        # Create loading window as Toplevel
        splash = tk.Toplevel(self)
        splash.title("Loading...")
        splash.geometry("400x200")
        splash.configure(bg="#34495E")
        splash.resizable(False, False)
        
        # Center the window
        splash.update_idletasks()
        x = (splash.winfo_screenwidth() // 2) - (400 // 2)
        y = (splash.winfo_screenheight() // 2) - (200 // 2)
        splash.geometry(f'400x200+{x}+{y}')

        tk.Label(
            splash,
            text="Loading Student Management System...",
            bg="#34495E",
            fg="white",
            font=("Arial", 12)
        ).pack(pady=40)

        progress = tk.Canvas(splash, width=300, height=20, bg="white")
        progress.pack(pady=20)

        bar = progress.create_rectangle(0, 0, 0, 20, fill="#1ABC9C")

        # Progress animation
        self.progress_value = 0
        
        def update_progress():
            self.progress_value += 10
            progress.coords(bar, 0, 0, self.progress_value, 20)
            splash.update()
            
            if self.progress_value < 300:
                splash.after(30, update_progress)  # Continue animation
            else:
                # Loading complete
                splash.destroy()
                self.destroy()  # Now destroy login window
                self.open_main_app()
        
        # Start the progress animation
        update_progress()

    def open_main_app(self):
        try:
            # Mark that we're calling from login
            sys._called_from_login = True
            
            from main import App
            app = App()
            app.mainloop()
        except Exception as e:
            print(f"Error opening main app: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    try:
        database.init_db()
        print("✅ Database initialized successfully")
    except Exception as e:
        print("⚠️ Warning: could not initialize DB automatically.")
        print(e)
    
    login_app = Login()
    login_app.mainloop()