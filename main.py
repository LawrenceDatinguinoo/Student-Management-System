import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkcalendar import DateEntry
import database
from datetime import date, datetime
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
import os

# Check if running from login - if not, redirect to login
if __name__ == "__main__":
    # Check if this was called from login.py
    if not hasattr(sys, '_called_from_login'):
        print("⚠️ Please run the application through login.py")
        print("Usage: python login.py")
        import login
        login_app = login.Login()
        login_app.mainloop()
        sys.exit()

try:
    database.init_db()
except Exception as e:
    print("Warning: could not initialize DB automatically. Make sure MySQL (XAMPP) is running and credentials in database.py are correct.")
    print(e)

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Student Management System")
        self.geometry("1200x700")
        
        # Dark mode state
        self.dark_mode = True  # Default is dark mode
        
        # Color schemes
        self.colors = {
            'dark': {
                'bg': '#2C3E50',
                'secondary_bg': '#34495E',
                'header_bg': '#1A252F',
                'fg': 'white',
                'button_add': '#27AE60',
                'button_update': '#3498DB',
                'button_delete': '#E74C3C',
                'button_clear': '#95A5A6',
                'button_search': '#1ABC9C',
                'button_refresh': '#34495E',
                'button_export': '#F39C12',
                'accent': '#1ABC9C',
                'tree_bg': '#34495E',
                'tree_fg': 'white',
                'tree_selected': '#3498DB'
            },
            'light': {
                'bg': '#ECF0F1',
                'secondary_bg': '#F8F9FA',
                'header_bg': '#BDC3C7',
                'fg': '#2C3E50',
                'button_add': '#27AE60',
                'button_update': '#3498DB',
                'button_delete': '#E74C3C',
                'button_clear': '#7F8C8D',
                'button_search': '#16A085',
                'button_refresh': '#7F8C8D',
                'button_export': '#E67E22',
                'accent': '#16A085',
                'tree_bg': 'white',
                'tree_fg': '#2C3E50',
                'tree_selected': '#3498DB'
            }
        }
        
        # Configure style
        self.style = ttk.Style(self)
        self.apply_theme()
        
        # Add menubar
        self.create_menubar()
        
        # Add header
        self.create_header()
        
        # Create main content
        self.create_widgets()
        
        # Center window on screen
        self.center_window()

    def apply_theme(self):
        """Apply the current theme colors"""
        theme = self.colors['dark'] if self.dark_mode else self.colors['light']
        
        self.style.theme_use("clam")
        
        # Configure notebook
        self.style.configure("TNotebook", background=theme['bg'], borderwidth=0)
        self.style.configure("TNotebook.Tab", padding=[20, 10], font=("Arial", 10, "bold"), background=theme['secondary_bg'])
        self.style.map("TNotebook.Tab", 
                      background=[("selected", theme['accent'])], 
                      foreground=[("selected", "white")])
        
        # Configure treeview
        self.style.configure("Treeview", 
                           background=theme['tree_bg'], 
                           foreground=theme['tree_fg'], 
                           rowheight=25, 
                           fieldbackground=theme['tree_bg'])
        self.style.configure("Treeview.Heading", 
                           font=("Arial", 10, "bold"), 
                           background=theme['header_bg'], 
                           foreground=theme['fg'])
        self.style.map("Treeview", background=[("selected", theme['tree_selected'])])
        
        # Configure frame
        self.style.configure("TFrame", background=theme['bg'])
        
        # Update main window background
        self.configure(bg=theme['bg'])

    def toggle_dark_mode(self):
        """Toggle between dark and light mode"""
        self.dark_mode = not self.dark_mode
        
        # Update theme button
        if self.dark_mode:
            self.mode_btn.config(text="☀️ Light", bg=self.colors['dark']['accent'])
        else:
            self.mode_btn.config(text="🌙 Dark", bg=self.colors['light']['accent'])
        
        # Apply new theme
        self.apply_theme()
        
        # Update header
        theme = self.colors['dark'] if self.dark_mode else self.colors['light']
        self.header.config(bg=theme['header_bg'])
        self.title_label.config(bg=theme['header_bg'], fg=theme['fg'])
        self.user_frame.config(bg=theme['header_bg'])
        self.user_label.config(bg=theme['header_bg'], fg=theme['fg'])
        self.logout_btn.config(bg=self.colors['dark']['button_delete'])
        
        # Refresh all tabs
        self.refresh_all_widgets()

    def refresh_all_widgets(self):
        """Refresh all widgets with new theme"""
        theme = self.colors['dark'] if self.dark_mode else self.colors['light']
        
        # Update students tab
        if hasattr(self, 'students_left_frame'):
            self.students_left_frame.config(bg=theme['bg'])
            self.students_right_frame.config(bg=theme['bg'])
            for child in self.students_left_frame.winfo_children():
                if isinstance(child, tk.Label):
                    child.config(bg=theme['bg'], fg=theme['fg'])
                elif isinstance(child, tk.Frame):
                    child.config(bg=theme['bg'])
                    for btn in child.winfo_children():
                        if isinstance(btn, tk.Button):
                            self.update_button_color(btn)
            
            # Update search frame in students tab
            if hasattr(self, 'students_search_frame'):
                self.students_search_frame.config(bg=theme['bg'])
                for child in self.students_search_frame.winfo_children():
                    if isinstance(child, tk.Label):
                        child.config(bg=theme['bg'], fg=theme['fg'])
                    elif isinstance(child, tk.Button):
                        self.update_button_color(child)
        
        # Update courses tab
        if hasattr(self, 'courses_left_frame'):
            self.courses_left_frame.config(bg=theme['bg'])
            self.courses_right_frame.config(bg=theme['bg'])
            for child in self.courses_left_frame.winfo_children():
                if isinstance(child, tk.Label):
                    child.config(bg=theme['bg'], fg=theme['fg'])
                elif isinstance(child, tk.Frame):
                    child.config(bg=theme['bg'])
                    for btn in child.winfo_children():
                        if isinstance(btn, tk.Button):
                            self.update_button_color(btn)
            
            # Update export button in courses tab
            if hasattr(self, 'courses_export_frame'):
                self.courses_export_frame.config(bg=theme['bg'])
                for child in self.courses_export_frame.winfo_children():
                    if isinstance(child, tk.Button):
                        self.update_button_color(child)
        
        # Update grades tab
        if hasattr(self, 'grades_top_frame'):
            self.grades_top_frame.config(bg=theme['bg'])
            self.grades_middle_frame.config(bg=theme['bg'])
            self.grades_bottom_frame.config(bg=theme['bg'])
            for frame in [self.grades_top_frame, self.grades_bottom_frame]:
                for child in frame.winfo_children():
                    if isinstance(child, tk.Label):
                        child.config(bg=theme['bg'], fg=theme['fg'])
                    elif isinstance(child, tk.Button):
                        self.update_button_color(child)

    def update_button_color(self, button):
        """Update button color based on its text"""
        theme = self.colors['dark'] if self.dark_mode else self.colors['light']
        text = button.cget('text')
        
        if 'Add' in text:
            button.config(bg=theme['button_add'])
        elif 'Update' in text:
            button.config(bg=theme['button_update'])
        elif 'Delete' in text:
            button.config(bg=theme['button_delete'])
        elif 'Clear' in text:
            button.config(bg=theme['button_clear'])
        elif 'Search' in text or 'Load' in text:
            button.config(bg=theme['button_search'])
        elif 'Refresh' in text:
            button.config(bg=theme['button_refresh'])
        elif 'Export' in text:
            button.config(bg=theme['button_export'])

    def export_to_excel(self, data, headers, filename_prefix):
        """Export data to Excel file"""
        try:
            # Ask user where to save
            default_filename = f"{filename_prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            filepath = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                initialfile=default_filename
            )
            
            if not filepath:
                return  # User cancelled
            
            # Create workbook
            wb = Workbook()
            ws = wb.active
            ws.title = filename_prefix
            
            # Define styles
            header_font = Font(name='Arial', size=12, bold=True, color='FFFFFF')
            header_fill = PatternFill(start_color='1ABC9C', end_color='1ABC9C', fill_type='solid')
            header_alignment = Alignment(horizontal='center', vertical='center')
            
            data_font = Font(name='Arial', size=10)
            data_alignment = Alignment(horizontal='left', vertical='center')
            
            border = Border(
                left=Side(style='thin', color='000000'),
                right=Side(style='thin', color='000000'),
                top=Side(style='thin', color='000000'),
                bottom=Side(style='thin', color='000000')
            )
            
            # Write headers
            for col_num, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col_num)
                cell.value = header
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = header_alignment
                cell.border = border
            
            # Write data
            for row_num, row_data in enumerate(data, 2):
                for col_num, value in enumerate(row_data, 1):
                    cell = ws.cell(row=row_num, column=col_num)
                    cell.value = value
                    cell.font = data_font
                    cell.alignment = data_alignment
                    cell.border = border
            
            # Auto-adjust column widths
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width
            
            # Save file
            wb.save(filepath)
            
            messagebox.showinfo(
                "Success", 
                f"Data exported successfully!\n\nFile saved to:\n{filepath}\n\nTotal records: {len(data)}"
            )
            
            # Ask if user wants to open the file
            if messagebox.askyesno("Open File", "Do you want to open the exported file?"):
                os.startfile(filepath)
                
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export data:\n{str(e)}")

    def export_students(self):
        """Export students data to Excel"""
        try:
            rows = database.get_students()
            if not rows:
                messagebox.showwarning("No Data", "No student data to export.")
                return
            
            headers = ["ID", "Student ID", "Name", "Email", "Phone", "Date of Birth", "Enrollment Date"]
            data = []
            
            for r in rows:
                data.append([
                    r["id"],
                    r["student_id"],
                    r["name"],
                    r.get("email", ""),
                    r.get("phone", ""),
                    str(r.get("dob", "")),
                    str(r.get("enrollment_date", ""))
                ])
            
            self.export_to_excel(data, headers, "Students")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export students:\n{str(e)}")

    def export_courses(self):
        """Export courses data to Excel"""
        try:
            rows = database.get_courses()
            if not rows:
                messagebox.showwarning("No Data", "No course data to export.")
                return
            
            headers = ["ID", "Course Code", "Course Name", "Instructor", "Credits", "Capacity"]
            data = []
            
            for r in rows:
                data.append([
                    r["id"],
                    r["course_code"],
                    r["name"],
                    r.get("instructor", ""),
                    r.get("credits", ""),
                    r.get("capacity", "")
                ])
            
            self.export_to_excel(data, headers, "Courses")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export courses:\n{str(e)}")

    def export_grades(self):
        """Export grades data to Excel"""
        try:
            sel = self.g_course_combo.get()
            if not sel:
                messagebox.showwarning("Select Course", "Please select a course first.")
                return
            
            course_id = int(sel.split(" - ")[0])
            rows = database.get_grades_for_course(course_id)
            
            if not rows:
                messagebox.showwarning("No Data", "No grade data to export for this course.")
                return
            
            # Get course name for filename
            course_name = sel.split(": ")[1] if ": " in sel else "Grades"
            course_code = sel.split(" - ")[1].split(":")[0] if " - " in sel else ""
            
            headers = ["Student ID", "Student Name", "Numeric Grade", "Letter Grade"]
            data = []
            
            for r in rows:
                data.append([
                    r["student_code"],
                    r["student_name"],
                    r.get("numeric_grade", ""),
                    r.get("letter_grade", "")
                ])
            
            filename = f"Grades_{course_code}_{course_name}".replace(" ", "_")
            self.export_to_excel(data, headers, filename)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export grades:\n{str(e)}")

    def center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')

    def create_menubar(self):
        menubar = tk.Menu(self)
        self.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Export Students to Excel", command=self.export_students)
        file_menu.add_command(label="Export Courses to Excel", command=self.export_courses)
        file_menu.add_separator()
        file_menu.add_command(label="Logout", command=self.logout)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.quit)
        
        # View menu
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_command(label="Toggle Dark Mode", command=self.toggle_dark_mode)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)

    def create_header(self):
        theme = self.colors['dark'] if self.dark_mode else self.colors['light']
        
        self.header = tk.Frame(self, bg=theme['header_bg'], height=60)
        self.header.pack(fill="x", side="top")
        self.header.pack_propagate(False)
        
        self.title_label = tk.Label(
            self.header,
            text="🎓 Student Management System",
            bg=theme['header_bg'],
            fg=theme['fg'],
            font=("Arial", 18, "bold")
        )
        self.title_label.pack(side="left", padx=20, pady=10)
        
        # User info and buttons on the right
        self.user_frame = tk.Frame(self.header, bg=theme['header_bg'])
        self.user_frame.pack(side="right", padx=20, pady=10)
        
        # User label
        self.user_label = tk.Label(
            self.user_frame,
            text="👤 Logged in as: Admin",
            bg=theme['header_bg'],
            fg=theme['fg'],
            font=("Arial", 10)
        )
        self.user_label.pack(side="top", anchor="e")
        
        # Button frame to align buttons horizontally
        button_frame = tk.Frame(self.user_frame, bg=theme['header_bg'])
        button_frame.pack(side="top", anchor="e", pady=(5, 0))
        
        # Dark mode toggle button
        self.mode_btn = tk.Button(
            button_frame,
            text="☀️ Light",
            command=self.toggle_dark_mode,
            bg=theme['accent'],
            fg="white",
            font=("Arial", 9, "bold"),
            cursor="hand2",
            relief="flat",
            width=10,
            pady=3
        )
        self.mode_btn.pack(side="left", padx=(0, 5))
        
        # Logout button
        self.logout_btn = tk.Button(
            button_frame,
            text="Logout",
            command=self.logout,
            bg="#E74C3C",
            fg="white",
            font=("Arial", 9, "bold"),
            cursor="hand2",
            relief="flat",
            width=10,
            pady=3
        )
        self.logout_btn.pack(side="left")

    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.destroy()
            import login
            login_app = login.Login()
            login_app.mainloop()

    def show_about(self):
        messagebox.showinfo(
            "About",
            "Student Management System v1.0\n\n"
            "Developed with Python & Tkinter\n"
            "Database: MySQL\n"
            "Export: Excel (XLSX)\n\n"
            "© 2025 All Rights Reserved"
        )

    def create_widgets(self):
        theme = self.colors['dark'] if self.dark_mode else self.colors['light']
        
        # Main container with padding
        main_container = tk.Frame(self, bg=theme['bg'])
        main_container.pack(fill="both", expand=True, padx=10, pady=10)
        
        notebook = ttk.Notebook(main_container)
        notebook.pack(fill="both", expand=True)

        self.students_frame = ttk.Frame(notebook)
        self.courses_frame = ttk.Frame(notebook)
        self.grades_frame = ttk.Frame(notebook)

        notebook.add(self.students_frame, text="📚 Students")
        notebook.add(self.courses_frame, text="📖 Courses")
        notebook.add(self.grades_frame, text="📊 Grades")

        self.build_students_tab()
        self.build_courses_tab()
        self.build_grades_tab()

    def build_students_tab(self):
        theme = self.colors['dark'] if self.dark_mode else self.colors['light']
        frm = self.students_frame
        
        # Left panel with form
        left = tk.Frame(frm, bg=theme['bg'], padx=15, pady=15)
        left.pack(side="left", fill="y")
        self.students_left_frame = left

        # Form title
        tk.Label(
            left,
            text="Student Information",
            font=("Arial", 12, "bold"),
            bg=theme['bg'],
            fg=theme['fg']
        ).pack(anchor="w", pady=(0, 10))

        # Student ID
        tk.Label(left, text="Student ID", bg=theme['bg'], fg=theme['fg'], font=("Arial", 9)).pack(anchor="w", pady=(5, 0))
        self.e_student_id = ttk.Entry(left, font=("Arial", 10))
        self.e_student_id.pack(fill="x", pady=(0, 5))
        
        # Name
        tk.Label(left, text="Name", bg=theme['bg'], fg=theme['fg'], font=("Arial", 9)).pack(anchor="w", pady=(5, 0))
        self.e_name = ttk.Entry(left, font=("Arial", 10))
        self.e_name.pack(fill="x", pady=(0, 5))
        
        # Email
        tk.Label(left, text="Email", bg=theme['bg'], fg=theme['fg'], font=("Arial", 9)).pack(anchor="w", pady=(5, 0))
        self.e_email = ttk.Entry(left, font=("Arial", 10))
        self.e_email.pack(fill="x", pady=(0, 5))
        
        # Phone
        tk.Label(left, text="Phone", bg=theme['bg'], fg=theme['fg'], font=("Arial", 9)).pack(anchor="w", pady=(5, 0))
        self.e_phone = ttk.Entry(left, font=("Arial", 10))
        self.e_phone.pack(fill="x", pady=(0, 5))
        
        # Date of Birth
        tk.Label(left, text="Date of Birth", bg=theme['bg'], fg=theme['fg'], font=("Arial", 9)).pack(anchor="w", pady=(5, 0))
        self.e_dob = DateEntry(left, year=2000, date_pattern="yyyy-mm-dd", font=("Arial", 10))
        self.e_dob.pack(fill="x", pady=(0, 5))
        
        # Enrollment Date
        tk.Label(left, text="Enrollment Date", bg=theme['bg'], fg=theme['fg'], font=("Arial", 9)).pack(anchor="w", pady=(5, 0))
        self.e_enroll = DateEntry(left, year=2023, date_pattern="yyyy-mm-dd", font=("Arial", 10))
        self.e_enroll.pack(fill="x", pady=(0, 10))

        # Buttons
        btn_frame = tk.Frame(left, bg=theme['bg'])
        btn_frame.pack(pady=15, fill="x")
        
        tk.Button(
            btn_frame, text="Add", command=self.add_student,
            bg=theme['button_add'], fg="white", font=("Arial", 9, "bold"),
            cursor="hand2", relief="flat", padx=10, pady=5
        ).pack(side="top", fill="x", pady=2)
        
        tk.Button(
            btn_frame, text="Update", command=self.update_student,
            bg=theme['button_update'], fg="white", font=("Arial", 9, "bold"),
            cursor="hand2", relief="flat", padx=10, pady=5
        ).pack(side="top", fill="x", pady=2)
        
        tk.Button(
            btn_frame, text="Delete", command=self.delete_student,
            bg=theme['button_delete'], fg="white", font=("Arial", 9, "bold"),
            cursor="hand2", relief="flat", padx=10, pady=5
        ).pack(side="top", fill="x", pady=2)
        
        tk.Button(
            btn_frame, text="Clear", command=self.clear_student_form,
            bg=theme['button_clear'], fg="white", font=("Arial", 9, "bold"),
            cursor="hand2", relief="flat", padx=10, pady=5
        ).pack(side="top", fill="x", pady=2)

        # Right panel with table
        right = tk.Frame(frm, bg=theme['bg'], padx=15, pady=15)
        right.pack(side="right", fill="both", expand=True)
        self.students_right_frame = right
        
        # Search frame
        search_frame = tk.Frame(right, bg=theme['bg'])
        search_frame.pack(fill="x", pady=(0, 10))
        self.students_search_frame = search_frame
        
        tk.Label(search_frame, text="Search:", bg=theme['bg'], fg=theme['fg'], font=("Arial", 10, "bold")).pack(side="left", padx=(0, 5))
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, font=("Arial", 10))
        search_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        tk.Button(
            search_frame, text="Search", command=self.load_students,
            bg=theme['button_search'], fg="white", font=("Arial", 9, "bold"),
            cursor="hand2", relief="flat", padx=15, pady=5
        ).pack(side="left", padx=2)
        
        tk.Button(
            search_frame, text="Refresh", command=self.load_students,
            bg=theme['button_refresh'], fg="white", font=("Arial", 9, "bold"),
            cursor="hand2", relief="flat", padx=15, pady=5
        ).pack(side="left", padx=2)
        
        tk.Button(
            search_frame, text="📊 Export", command=self.export_students,
            bg=theme['button_export'], fg="white", font=("Arial", 9, "bold"),
            cursor="hand2", relief="flat", padx=15, pady=5
        ).pack(side="left", padx=2)

        # Table frame with scrollbar
        table_frame = tk.Frame(right, bg=theme['tree_bg'], relief="solid", borderwidth=1)
        table_frame.pack(fill="both", expand=True)
        
        # Scrollbars
        vsb = ttk.Scrollbar(table_frame, orient="vertical")
        hsb = ttk.Scrollbar(table_frame, orient="horizontal")
        
        cols = ("db_id", "student_id", "name", "email", "phone", "dob", "enrollment_date")
        self.tree_students = ttk.Treeview(
            table_frame,
            columns=cols,
            show="headings",
            yscrollcommand=vsb.set,
            xscrollcommand=hsb.set
        )
        
        vsb.config(command=self.tree_students.yview)
        hsb.config(command=self.tree_students.xview)
        
        # Column headings
        headings = {
            "db_id": "ID",
            "student_id": "Student ID",
            "name": "Name",
            "email": "Email",
            "phone": "Phone",
            "dob": "Date of Birth",
            "enrollment_date": "Enrollment Date"
        }
        
        for c in cols:
            self.tree_students.heading(c, text=headings[c])
            self.tree_students.column(c, width=120 if c != "db_id" else 50)
        
        # Pack scrollbars and treeview
        vsb.pack(side="right", fill="y")
        hsb.pack(side="bottom", fill="x")
        self.tree_students.pack(fill="both", expand=True)
        
        self.tree_students.bind("<<TreeviewSelect>>", self.on_student_select)

        self.load_students()

    def add_student(self):
        sid = self.e_student_id.get().strip()
        name = self.e_name.get().strip()
        if not sid or not name:
            messagebox.showwarning("Validation", "Student ID and Name are required.")
            return
        try:
            database.add_student(sid, name, self.e_email.get().strip() or None, self.e_phone.get().strip() or None, self.e_dob.get_date().isoformat(), self.e_enroll.get_date().isoformat())
            messagebox.showinfo("Success", "Student added.")
            self.clear_student_form()
            self.load_students()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def load_students(self):
        for r in self.tree_students.get_children():
            self.tree_students.delete(r)
        term = self.search_var.get().strip()
        rows = database.get_students(term if term else None)
        for r in rows:
            self.tree_students.insert("", "end", values=(r["id"], r["student_id"], r["name"], r.get("email"), r.get("phone"), r.get("dob"), r.get("enrollment_date")))

    def on_student_select(self, event):
        sel = self.tree_students.selection()
        if not sel:
            return
        vals = self.tree_students.item(sel[0], "values")
        self.selected_student_db_id = vals[0]
        self.e_student_id.delete(0,"end"); self.e_student_id.insert(0, vals[1])
        self.e_name.delete(0,"end"); self.e_name.insert(0, vals[2])
        self.e_email.delete(0,"end"); self.e_email.insert(0, vals[3] or "")
        self.e_phone.delete(0,"end"); self.e_phone.insert(0, vals[4] or "")
        try:
            if vals[5]:
                self.e_dob.set_date(vals[5])
            if vals[6]:
                self.e_enroll.set_date(vals[6])
        except Exception:
            pass

    def update_student(self):
        try:
            dbid = getattr(self, "selected_student_db_id", None)
            if not dbid:
                messagebox.showwarning("Select", "Select a student to update.")
                return
            database.update_student(dbid, self.e_student_id.get().strip(), self.e_name.get().strip(), self.e_email.get().strip() or None, self.e_phone.get().strip() or None, self.e_dob.get_date().isoformat(), self.e_enroll.get_date().isoformat())
            messagebox.showinfo("Success", "Student updated.")
            self.load_students()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def delete_student(self):
        dbid = getattr(self, "selected_student_db_id", None)
        if not dbid:
            messagebox.showwarning("Select", "Select a student to delete.")
            return
        if not messagebox.askyesno("Delete", "Are you sure you want to delete this student?"):
            return
        try:
            database.delete_student(dbid)
            messagebox.showinfo("Deleted", "Student removed.")
            self.clear_student_form()
            self.load_students()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def clear_student_form(self):
        self.e_student_id.delete(0,"end")
        self.e_name.delete(0,"end")
        self.e_email.delete(0,"end")
        self.e_phone.delete(0,"end")
        self.selected_student_db_id = None

    def build_courses_tab(self):
        theme = self.colors['dark'] if self.dark_mode else self.colors['light']
        frm = self.courses_frame
        
        # Left panel
        left = tk.Frame(frm, bg=theme['bg'], padx=15, pady=15)
        left.pack(side="left", fill="y")
        self.courses_left_frame = left

        tk.Label(
            left,
            text="Course Information",
            font=("Arial", 12, "bold"),
            bg=theme['bg'],
            fg=theme['fg']
        ).pack(anchor="w", pady=(0, 10))

        tk.Label(left, text="Course Code", bg=theme['bg'], fg=theme['fg'], font=("Arial", 9)).pack(anchor="w", pady=(5, 0))
        self.c_course_code = ttk.Entry(left, font=("Arial", 10))
        self.c_course_code.pack(fill="x", pady=(0, 5))
        
        tk.Label(left, text="Name", bg=theme['bg'], fg=theme['fg'], font=("Arial", 9)).pack(anchor="w", pady=(5, 0))
        self.c_name = ttk.Entry(left, font=("Arial", 10))
        self.c_name.pack(fill="x", pady=(0, 5))
        
        tk.Label(left, text="Instructor", bg=theme['bg'], fg=theme['fg'], font=("Arial", 9)).pack(anchor="w", pady=(5, 0))
        self.c_instructor = ttk.Entry(left, font=("Arial", 10))
        self.c_instructor.pack(fill="x", pady=(0, 5))
        
        tk.Label(left, text="Credits", bg=theme['bg'], fg=theme['fg'], font=("Arial", 9)).pack(anchor="w", pady=(5, 0))
        self.c_credits = ttk.Entry(left, font=("Arial", 10))
        self.c_credits.pack(fill="x", pady=(0, 5))
        
        tk.Label(left, text="Capacity", bg=theme['bg'], fg=theme['fg'], font=("Arial", 9)).pack(anchor="w", pady=(5, 0))
        self.c_capacity = ttk.Entry(left, font=("Arial", 10))
        self.c_capacity.pack(fill="x", pady=(0, 10))

        btn_frame = tk.Frame(left, bg=theme['bg'])
        btn_frame.pack(pady=15, fill="x")
        
        tk.Button(
            btn_frame, text="Add Course", command=self.add_course,
            bg=theme['button_add'], fg="white", font=("Arial", 9, "bold"),
            cursor="hand2", relief="flat", padx=10, pady=5
        ).pack(side="top", fill="x", pady=2)
        
        tk.Button(
            btn_frame, text="Delete Course", command=self.delete_course,
            bg=theme['button_delete'], fg="white", font=("Arial", 9, "bold"),
            cursor="hand2", relief="flat", padx=10, pady=5
        ).pack(side="top", fill="x", pady=2)
        
        tk.Button(
            btn_frame, text="Clear", command=self.clear_course_form,
            bg=theme['button_clear'], fg="white", font=("Arial", 9, "bold"),
            cursor="hand2", relief="flat", padx=10, pady=5
        ).pack(side="top", fill="x", pady=2)

        # Right panel
        right = tk.Frame(frm, bg=theme['bg'], padx=15, pady=15)
        right.pack(side="right", fill="both", expand=True)
        self.courses_right_frame = right
        
        # Export button
        export_frame = tk.Frame(right, bg=theme['bg'])
        export_frame.pack(fill="x", pady=(0, 10))
        self.courses_export_frame = export_frame
        
        tk.Button(
            export_frame, text="📊 Export to Excel", command=self.export_courses,
            bg=theme['button_export'], fg="white", font=("Arial", 9, "bold"),
            cursor="hand2", relief="flat", padx=15, pady=5
        ).pack(side="right")
        
        # Table frame
        table_frame = tk.Frame(right, bg=theme['tree_bg'], relief="solid", borderwidth=1)
        table_frame.pack(fill="both", expand=True)
        
        # Scrollbars
        vsb = ttk.Scrollbar(table_frame, orient="vertical")
        
        cols = ("db_id", "course_code", "name", "instructor", "credits", "capacity")
        self.tree_courses = ttk.Treeview(
            table_frame,
            columns=cols,
            show="headings",
            yscrollcommand=vsb.set
        )
        
        vsb.config(command=self.tree_courses.yview)
        
        headings = {
            "db_id": "ID",
            "course_code": "Course Code",
            "name": "Course Name",
            "instructor": "Instructor",
            "credits": "Credits",
            "capacity": "Capacity"
        }
        
        for c in cols:
            self.tree_courses.heading(c, text=headings[c])
            self.tree_courses.column(c, width=140 if c != "db_id" else 50)
        
        vsb.pack(side="right", fill="y")
        self.tree_courses.pack(fill="both", expand=True)
        
        self.tree_courses.bind("<<TreeviewSelect>>", self.on_course_select)
        self.load_courses()

    def add_course(self):
        code = self.c_course_code.get().strip()
        name = self.c_name.get().strip()
        if not code or not name:
            messagebox.showwarning("Validation", "Course code and name required")
            return
        try:
            database.add_course(code, name, self.c_instructor.get().strip() or None, int(self.c_credits.get() or 3), int(self.c_capacity.get() or 0))
            messagebox.showinfo("Added", "Course added.")
            self.clear_course_form()
            self.load_courses()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def load_courses(self):
        for r in self.tree_courses.get_children():
            self.tree_courses.delete(r)
        rows = database.get_courses()
        for r in rows:
            self.tree_courses.insert("", "end", values=(r["id"], r["course_code"], r["name"], r.get("instructor"), r.get("credits"), r.get("capacity")))

    def on_course_select(self, event):
        sel = self.tree_courses.selection()
        if not sel:
            return
        vals = self.tree_courses.item(sel[0], "values")
        self.selected_course_db_id = vals[0]
        self.c_course_code.delete(0,'end'); self.c_course_code.insert(0, vals[1])
        self.c_name.delete(0,'end'); self.c_name.insert(0, vals[2])
        self.c_instructor.delete(0,'end'); self.c_instructor.insert(0, vals[3] or "")
        self.c_credits.delete(0,'end'); self.c_credits.insert(0, vals[4] or "")
        self.c_capacity.delete(0,'end'); self.c_capacity.insert(0, vals[5] or "")

    def delete_course(self):
        cid = getattr(self, "selected_course_db_id", None)
        if not cid:
            messagebox.showwarning("Select", "Select a course to delete.")
            return
        if not messagebox.askyesno("Delete", "Are you sure?"):
            return
        try:
            database.delete_course(cid)
            messagebox.showinfo("Deleted", "Course removed.")
            self.clear_course_form()
            self.load_courses()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def clear_course_form(self):
        self.c_course_code.delete(0,'end')
        self.c_name.delete(0,'end')
        self.c_instructor.delete(0,'end')
        self.c_credits.delete(0,'end')
        self.c_capacity.delete(0,'end')
        self.selected_course_db_id = None

    def build_grades_tab(self):
        theme = self.colors['dark'] if self.dark_mode else self.colors['light']
        frm = self.grades_frame
        
        # Top controls
        top = tk.Frame(frm, bg=theme['bg'], padx=15, pady=15)
        top.pack(fill="x")
        self.grades_top_frame = top
        
        tk.Label(top, text="Select Course:", bg=theme['bg'], fg=theme['fg'], font=("Arial", 10, "bold")).pack(side="left", padx=(0, 5))
        self.g_course_combo = ttk.Combobox(top, state="readonly", width=40, font=("Arial", 10))
        self.g_course_combo.pack(side="left", padx=5)
        
        tk.Button(
            top, text="Load Grades", command=self.load_grades,
            bg=theme['button_search'], fg="white", font=("Arial", 9, "bold"),
            cursor="hand2", relief="flat", padx=15, pady=5
        ).pack(side="left", padx=5)
        
        tk.Button(
            top, text="Refresh Courses", command=self.populate_courses_combo,
            bg=theme['button_refresh'], fg="white", font=("Arial", 9, "bold"),
            cursor="hand2", relief="flat", padx=15, pady=5
        ).pack(side="left", padx=5)
        
        tk.Button(
            top, text="📊 Export", command=self.export_grades,
            bg=theme['button_export'], fg="white", font=("Arial", 9, "bold"),
            cursor="hand2", relief="flat", padx=15, pady=5
        ).pack(side="left", padx=5)

        # Middle - table
        middle = tk.Frame(frm, bg=theme['bg'], padx=15, pady=10)
        middle.pack(fill="both", expand=True)
        self.grades_middle_frame = middle
        
        table_frame = tk.Frame(middle, bg=theme['tree_bg'], relief="solid", borderwidth=1)
        table_frame.pack(fill="both", expand=True)
        
        vsb = ttk.Scrollbar(table_frame, orient="vertical")
        
        cols = ("grade_id", "student_db_id", "student_code", "student_name", "numeric_grade", "letter_grade")
        self.tree_grades = ttk.Treeview(
            table_frame,
            columns=cols,
            show="headings",
            yscrollcommand=vsb.set
        )
        
        vsb.config(command=self.tree_grades.yview)
        
        headings = {
            "grade_id": "Grade ID",
            "student_db_id": "Student DB ID",
            "student_code": "Student ID",
            "student_name": "Student Name",
            "numeric_grade": "Numeric Grade",
            "letter_grade": "Letter Grade"
        }
        
        for c in cols:
            self.tree_grades.heading(c, text=headings[c])
            self.tree_grades.column(c, width=140)
        
        vsb.pack(side="right", fill="y")
        self.tree_grades.pack(fill="both", expand=True)
        
        self.tree_grades.bind("<<TreeviewSelect>>", self.on_grade_select)

        # Bottom - grade entry
        bottom = tk.Frame(frm, bg=theme['bg'], padx=15, pady=15)
        bottom.pack(fill="x")
        self.grades_bottom_frame = bottom
        
        tk.Label(bottom, text="Numeric Grade:", bg=theme['bg'], fg=theme['fg'], font=("Arial", 10, "bold")).pack(side="left", padx=(0, 5))
        self.g_numeric = ttk.Entry(bottom, width=15, font=("Arial", 10))
        self.g_numeric.pack(side="left", padx=5)
        
        tk.Label(bottom, text="Letter Grade:", bg=theme['bg'], fg=theme['fg'], font=("Arial", 10, "bold")).pack(side="left", padx=(10, 5))
        self.g_letter = ttk.Entry(bottom, width=10, font=("Arial", 10))
        self.g_letter.pack(side="left", padx=5)
        
        tk.Button(
            bottom, text="Add/Update Grade", command=self.add_update_grade,
            bg=theme['button_add'], fg="white", font=("Arial", 10, "bold"),
            cursor="hand2", relief="flat", padx=20, pady=5
        ).pack(side="left", padx=10)

        self.populate_courses_combo()

    def populate_courses_combo(self):
        courses = database.get_courses()
        self.courses_list = courses
        combo_vals = [f'{c["id"]} - {c["course_code"]}: {c["name"]}' for c in courses]
        self.g_course_combo['values'] = combo_vals

    def load_grades(self):
        sel = self.g_course_combo.get()
        if not sel:
            messagebox.showwarning("Select", "Choose a course first.")
            return
        course_id = int(sel.split(" - ")[0])
        for r in self.tree_grades.get_children():
            self.tree_grades.delete(r)
        rows = database.get_grades_for_course(course_id)
        for r in rows:
            self.tree_grades.insert("", "end", values=(r["id"], r["student_db_id"], r["student_code"], r["student_name"], r.get("numeric_grade"), r.get("letter_grade")))

    def on_grade_select(self, event):
        sel = self.tree_grades.selection()
        if not sel:
            return
        vals = self.tree_grades.item(sel[0], "values")
        self.selected_grade_db_id = vals[0]
        self.g_numeric.delete(0,'end'); self.g_numeric.insert(0, vals[4] or "")
        self.g_letter.delete(0,'end'); self.g_letter.insert(0, vals[5] or "")

    def add_update_grade(self):
        sel = self.g_course_combo.get()
        if not sel:
            messagebox.showwarning("Select", "Choose a course first.")
            return
        course_id = int(sel.split(" - ")[0])
        selrow = self.tree_grades.selection()
        if not selrow:
            messagebox.showwarning("Select", "Select a student grade row (or load grades then pick a student).")
            return
        vals = self.tree_grades.item(selrow[0], "values")
        student_db_id = vals[1]
        try:
            num = float(self.g_numeric.get()) if self.g_numeric.get().strip() else None
        except ValueError:
            messagebox.showwarning("Invalid", "Numeric grade must be a number.")
            return
        letter = self.g_letter.get().strip() or None
        database.add_or_update_grade(student_db_id, course_id, num, letter)
        messagebox.showinfo("Saved", "Grade saved.")
        self.load_grades()

if __name__ == "__main__":
    app = App()
    app.mainloop()