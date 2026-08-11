import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
 
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "students_data.json")
 
 
# ==========================================================
# 1. BASE CLASS (for INHERITANCE demonstration)
# ==========================================================
class Person:
    """Base class holding common attributes for any person (Encapsulation)."""
 
    def __init__(self, person_id, name):
        # Double underscore -> "private" attribute (name mangling) = Encapsulation
        self.__id = person_id
        self.__name = name
 
    # ---------- Getters ----------
    def get_id(self):
        return self.__id
 
    def get_name(self):
        return self.__name
 
    # ---------- Setters (with validation) ----------
    def set_id(self, value):
        if not str(value).strip():
            raise ValueError("ID cannot be empty.")
        self.__id = value
 
    def set_name(self, value):
        if not str(value).strip():
            raise ValueError("Name cannot be empty.")
        self.__name = value
 
    def display_info(self):
        """Base method - will be OVERRIDDEN in Student (Polymorphism)."""
        return f"ID: {self.__id} | Name: {self.__name}"
 
 
# ==========================================================
# 2. STUDENT CLASS (Inherits from Person)
# ==========================================================
class Student(Person):
    """Represents a single student and their academic record."""
 
    # Class-level variable shared by all objects (Subject list)
    SUBJECTS = ["English", "Mathematics", "Computer Science", "Physics", "Chemistry"]
    MAX_MARK_PER_SUBJECT = 100
 
    # ---- Pass/Fail thresholds ----
    MIN_PASS_MARK = 40        # a subject is FAILED if marks < this value
    MIN_PASS_PERCENTAGE = 50  # overall percentage required to PASS (in addition to passing every subject)
 
    def __init__(self, student_id, name, class_section, roll_number, marks=None):
        super().__init__(student_id, name)          # Constructor chaining (Inheritance)
        self.__class_section = class_section         # Encapsulated (private) fields
        self.__roll_number = roll_number
        self.__marks = marks if marks else {subject: 0 for subject in Student.SUBJECTS}
 
    # ---------------- Getters / Setters (Encapsulation) ----------------
    def get_class_section(self):
        return self.__class_section
 
    def set_class_section(self, value):
        if not str(value).strip():
            raise ValueError("Class/Section cannot be empty.")
        self.__class_section = value
 
    def get_roll_number(self):
        return self.__roll_number
 
    def set_roll_number(self, value):
        if not str(value).strip():
            raise ValueError("Roll number cannot be empty.")
        self.__roll_number = value
 
    def get_marks(self):
        return dict(self.__marks)  # return a copy to protect internal state
 
    def set_mark(self, subject, value):
        if subject not in Student.SUBJECTS:
            raise ValueError(f"Unknown subject: {subject}")
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise ValueError(f"Marks for {subject} must be a number.")
        if not (0 <= value <= Student.MAX_MARK_PER_SUBJECT):
            raise ValueError(f"Marks for {subject} must be between 0 and 100.")
        self.__marks[subject] = value
 
    # ---------------- Result Calculation (Functions) ----------------
    def calculate_total_marks(self):
        return len(Student.SUBJECTS) * Student.MAX_MARK_PER_SUBJECT
 
    def calculate_obtained_marks(self):
        return sum(self.__marks.values())
 
    def calculate_percentage(self):
        total = self.calculate_total_marks()
        obtained = self.calculate_obtained_marks()
        return round((obtained / total) * 100, 2) if total else 0.0
 
    def calculate_grade(self):
        percentage = self.calculate_percentage()
        # Conditional statements (if-elif-else)
        if percentage >= 90:
            return "A+"
        elif percentage >= 80:
            return "A"
        elif percentage >= 70:
            return "B"
        elif percentage >= 60:
            return "C"
        elif percentage >= 50:
            return "D"
        else:
            return "Fail"
 
    # ---------------- PER-SUBJECT PASS/FAIL ----------------
    def get_subject_status(self, subject):
        """Returns 'PASS' or 'FAIL' for a single subject based on MIN_PASS_MARK."""
        mark = self.__marks.get(subject, 0)
        return "PASS" if mark >= Student.MIN_PASS_MARK else "FAIL"
 
    def get_all_subject_statuses(self):
        """Returns {subject: 'PASS'/'FAIL'} for every subject."""
        return {subject: self.get_subject_status(subject) for subject in Student.SUBJECTS}
 
    def failed_subjects(self):
        """List of subjects the student failed (marks below MIN_PASS_MARK)."""
        return [s for s in Student.SUBJECTS if self.get_subject_status(s) == "FAIL"]
 
    def calculate_status(self):
        """
        Overall result. A student PASSES only if:
          1) They pass every individual subject (no subject below MIN_PASS_MARK), AND
          2) Their overall percentage meets MIN_PASS_PERCENTAGE.
        Failing any single subject fails the student overall, even if the
        overall percentage looks fine - this matches real result-card logic.
        """
        if self.failed_subjects():
            return "FAIL"
        if self.calculate_percentage() < Student.MIN_PASS_PERCENTAGE:
            return "FAIL"
        return "PASS"
 
    # ---------------- POLYMORPHISM ----------------
    # Overrides Person.display_info() -> same method name, different behaviour
    def display_info(self):
        lines = []
        lines.append("-" * 40)
        lines.append("     Student Result Card")
        lines.append("-" * 40)
        lines.append(f"Student ID   : {self.get_id()}")
        lines.append(f"Roll No      : {self.get_roll_number()}")
        lines.append(f"Name         : {self.get_name()}")
        lines.append(f"Class        : {self.get_class_section()}")
        lines.append("-" * 40)
        for subject in Student.SUBJECTS:            # Loop over subjects
            mark_val = self.get_marks()[subject]
            mark_display = int(mark_val) if float(mark_val).is_integer() else mark_val
            status = self.get_subject_status(subject)
            lines.append(f"{subject:<18}: {mark_display:>5}   [{status}]")
        lines.append("-" * 40)
        obtained = self.calculate_obtained_marks()
        obtained_display = int(obtained) if float(obtained).is_integer() else obtained
        lines.append(f"Total Marks      : {self.calculate_total_marks()}")
        lines.append(f"Obtained Marks   : {obtained_display}")
        lines.append(f"Percentage       : {self.calculate_percentage()}%")
        lines.append(f"Grade            : {self.calculate_grade()}")
        lines.append(f"Overall Status   : {self.calculate_status()}")
        if self.failed_subjects():
            lines.append(f"Failed Subject(s): {', '.join(self.failed_subjects())}")
        lines.append("-" * 40)
        return "\n".join(lines)
 
    # ---------------- Persistence helpers ----------------
    def to_dict(self):
        return {
            "student_id": self.get_id(),
            "name": self.get_name(),
            "class_section": self.get_class_section(),
            "roll_number": self.get_roll_number(),
            "marks": self.get_marks(),
        }
 
    @staticmethod
    def from_dict(data):
        return Student(
            data["student_id"],
            data["name"],
            data["class_section"],
            data["roll_number"],
            data.get("marks"),
        )
 
 
# ==========================================================
# 3. RESULT SYSTEM CLASS (manages all students - "Manager" class)
# ==========================================================
class ResultSystem:
    """Handles storage, retrieval, validation, and persistence of Student objects."""
 
    def __init__(self, filepath=DATA_FILE):
        self.__students = []          # Encapsulated list of Student objects
        self.__filepath = filepath
        self.load_data()
 
    # ---------------- CRUD Operations ----------------
    def add_student(self, student: Student):
        if self.find_by_id(student.get_id()) is not None:
            raise ValueError(f"Student ID '{student.get_id()}' already exists.")
        if self.find_by_roll(student.get_roll_number()) is not None:
            raise ValueError(f"Roll number '{student.get_roll_number()}' already exists.")
        self.__students.append(student)
        self.save_data()
 
    def get_all_students(self):
        return list(self.__students)   # return copy to protect internal list
 
    def find_by_roll(self, roll_number):
        for s in self.__students:                 # Loop (for)
            if str(s.get_roll_number()) == str(roll_number):
                return s
        return None
 
    def find_by_id(self, student_id):
        for s in self.__students:
            if str(s.get_id()) == str(student_id):
                return s
        return None
 
    def update_marks(self, roll_number, new_marks: dict):
        student = self.find_by_roll(roll_number)
        if student is None:
            raise ValueError("Student not found.")
        for subject, value in new_marks.items():
            student.set_mark(subject, value)       # validation happens inside setter
        self.save_data()
 
    def delete_student(self, roll_number):
        student = self.find_by_roll(roll_number)
        if student is None:
            raise ValueError("Student not found.")
        self.__students.remove(student)
        self.save_data()
 
    # ---------------- Persistence (JSON file) ----------------
    def save_data(self):
        with open(self.__filepath, "w") as f:
            json.dump([s.to_dict() for s in self.__students], f, indent=2)
 
    def load_data(self):
        if os.path.exists(self.__filepath):
            try:
                with open(self.__filepath, "r") as f:
                    raw = json.load(f)
                self.__students = [Student.from_dict(d) for d in raw]
            except (json.JSONDecodeError, KeyError):
                self.__students = []
        else:
            self.__students = []
 
 
# ==========================================================
# 4. GUI APPLICATION (Tkinter)
# ==========================================================
class StudentResultApp(tk.Tk):
 
    PASS_COLOR = "#059669"   # green
    FAIL_COLOR = "#dc2626"   # red
 
    def __init__(self):
        super().__init__()
        self.title("Student Result Management System")
        self.geometry("980x600")
        self.minsize(900, 560)
        self.configure(bg="#f0f2f5")
 
        self.system = ResultSystem()
 
        self._build_layout()
        self.show_home()
 
    # ---------------- Layout ----------------
    def _build_layout(self):
        # Sidebar (menu)
        sidebar = tk.Frame(self, bg="#1f2937", width=220)
        sidebar.pack(side="left", fill="y")
 
        title = tk.Label(sidebar, text="📋 Menu", bg="#1f2937", fg="white",
                          font=("Segoe UI", 16, "bold"), pady=20)
        title.pack(fill="x")
 
        menu_items = [
            ("1. Add Student", self.show_add_student),
            ("2. View Student Result", self.show_view_result),
            ("3. Update Student Marks", self.show_update_marks),
            ("4. Delete Student Record", self.show_delete_student),
            ("5. Search by Roll Number", self.show_search_student),
            ("6. Display All Students", self.show_display_all),
            ("7. Exit", self.quit_app),
        ]
        for text, command in menu_items:
            btn = tk.Button(sidebar, text=text, command=command, anchor="w",
                             bg="#1f2937", fg="white", activebackground="#374151",
                             activeforeground="white", bd=0, font=("Segoe UI", 11),
                             padx=20, pady=12, cursor="hand2")
            btn.pack(fill="x")
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#374151"))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg="#1f2937"))
 
        # Main content area
        self.content = tk.Frame(self, bg="#f0f2f5")
        self.content.pack(side="right", fill="both", expand=True)
 
    def _clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()
 
    def _page_title(self, text):
        lbl = tk.Label(self.content, text=text, bg="#f0f2f5", fg="#111827",
                        font=("Segoe UI", 18, "bold"))
        lbl.pack(anchor="w", padx=30, pady=(25, 15))
 
    # ---------------- Page 0: Home ----------------
    def show_home(self):
        self._clear_content()
        self._page_title("Welcome")
        tk.Label(self.content, text="Use the menu on the left to manage student results.",
                 bg="#f0f2f5", font=("Segoe UI", 12)).pack(anchor="w", padx=30)
        tk.Label(self.content, text=f"Total students in system: {len(self.system.get_all_students())}",
                 bg="#f0f2f5", font=("Segoe UI", 12, "italic"), fg="#4b5563").pack(anchor="w", padx=30, pady=10)
        tk.Label(self.content,
                 text=f"Pass rule: each subject needs \u2265 {Student.MIN_PASS_MARK} marks, "
                      f"and overall percentage must be \u2265 {Student.MIN_PASS_PERCENTAGE}%.",
                 bg="#f0f2f5", font=("Segoe UI", 10), fg="#6b7280").pack(anchor="w", padx=30)
 
    # ---------------- Page 1: Add Student ----------------
    def show_add_student(self):
        self._clear_content()
        self._page_title("➕ Add Student")
 
        form = tk.Frame(self.content, bg="#f0f2f5")
        form.pack(padx=30, anchor="w")
 
        entries = {}
        fields = ["Student ID", "Student Name", "Class/Section", "Roll Number"]
        for i, field in enumerate(fields):
            tk.Label(form, text=field + ":", bg="#f0f2f5", font=("Segoe UI", 11),
                     width=16, anchor="w").grid(row=i, column=0, sticky="w", pady=6)
            ent = tk.Entry(form, font=("Segoe UI", 11), width=30)
            ent.grid(row=i, column=1, pady=6, padx=10)
            entries[field] = ent
 
        tk.Label(form, text=f"Subject Marks (0-100, pass mark = {Student.MIN_PASS_MARK})",
                 bg="#f0f2f5", font=("Segoe UI", 12, "bold")).grid(
            row=len(fields), column=0, columnspan=2, sticky="w", pady=(20, 8))
 
        mark_entries = {}
        start_row = len(fields) + 1
        for i, subject in enumerate(Student.SUBJECTS):
            tk.Label(form, text=subject + ":", bg="#f0f2f5", font=("Segoe UI", 11),
                     width=16, anchor="w").grid(row=start_row + i, column=0, sticky="w", pady=6)
            ent = tk.Entry(form, font=("Segoe UI", 11), width=30)
            ent.grid(row=start_row + i, column=1, pady=6, padx=10)
            mark_entries[subject] = ent
 
        def submit():
            try:
                sid = entries["Student ID"].get().strip()
                name = entries["Student Name"].get().strip()
                cls = entries["Class/Section"].get().strip()
                roll = entries["Roll Number"].get().strip()
 
                if not (sid and name and cls and roll):
                    raise ValueError("All fields (ID, Name, Class, Roll) are required.")
 
                student = Student(sid, name, cls, roll)
                for subject, ent in mark_entries.items():
                    val = ent.get().strip()
                    if val == "":
                        raise ValueError(f"Marks for {subject} cannot be empty.")
                    student.set_mark(subject, val)
 
                self.system.add_student(student)
                messagebox.showinfo(
                    "Success",
                    f"Student '{name}' added successfully!\nOverall Result: {student.calculate_status()}"
                )
                self.show_add_student()  # refresh (clear) form
            except ValueError as e:
                messagebox.showerror("Input Error", str(e))
 
        tk.Button(form, text="Add Student", command=submit, bg="#2563eb", fg="white",
                  font=("Segoe UI", 11, "bold"), padx=20, pady=8, cursor="hand2",
                  bd=0).grid(row=start_row + len(Student.SUBJECTS), column=0, columnspan=2, pady=20)
 
    # ---------------- Page 2: View Student Result ----------------
    def show_view_result(self):
        self._clear_content()
        self._page_title("🔍 View Student Result")
        self._search_and_display(action_label="View Result")
 
    # ---------------- Page 5: Search Student ----------------
    def show_search_student(self):
        self._clear_content()
        self._page_title("🔎 Search Student by Roll Number")
        self._search_and_display(action_label="Search")
 
    def _search_and_display(self, action_label):
        bar = tk.Frame(self.content, bg="#f0f2f5")
        bar.pack(padx=30, anchor="w", pady=5)
 
        tk.Label(bar, text="Roll Number:", bg="#f0f2f5", font=("Segoe UI", 11)).pack(side="left")
        roll_entry = tk.Entry(bar, font=("Segoe UI", 11), width=20)
        roll_entry.pack(side="left", padx=10)
 
        result_box = tk.Text(self.content, font=("Consolas", 11), width=55, height=20,
                              bg="white", relief="solid", bd=1)
        result_box.pack(padx=30, pady=15, anchor="w")
 
        # Color tags for PASS / FAIL text
        result_box.tag_configure("pass", foreground=self.PASS_COLOR, font=("Consolas", 11, "bold"))
        result_box.tag_configure("fail", foreground=self.FAIL_COLOR, font=("Consolas", 11, "bold"))
        result_box.tag_configure("normal", foreground="#111827")
        result_box.tag_configure("header", font=("Consolas", 11, "bold"))
 
        def do_search():
            roll = roll_entry.get().strip()
            student = self.system.find_by_roll(roll)
            result_box.delete("1.0", tk.END)
            if student is None:
                messagebox.showwarning("Not Found", f"No student found with roll number '{roll}'.")
                return
            self._render_result_card(result_box, student)
 
        tk.Button(bar, text=action_label, command=do_search, bg="#2563eb", fg="white",
                  font=("Segoe UI", 10, "bold"), padx=15, pady=5, bd=0,
                  cursor="hand2").pack(side="left")
 
    def _render_result_card(self, text_widget, student: Student):
        """Writes a colour-coded result card (PASS in green, FAIL in red) into a Text widget."""
        sep = "-" * 40
        text_widget.insert(tk.END, sep + "\n", "normal")
        text_widget.insert(tk.END, "     Student Result Card\n", "header")
        text_widget.insert(tk.END, sep + "\n", "normal")
        text_widget.insert(tk.END, f"Student ID   : {student.get_id()}\n", "normal")
        text_widget.insert(tk.END, f"Roll No      : {student.get_roll_number()}\n", "normal")
        text_widget.insert(tk.END, f"Name         : {student.get_name()}\n", "normal")
        text_widget.insert(tk.END, f"Class        : {student.get_class_section()}\n", "normal")
        text_widget.insert(tk.END, sep + "\n", "normal")
 
        marks = student.get_marks()
        for subject in Student.SUBJECTS:
            mark_val = marks[subject]
            mark_display = int(mark_val) if float(mark_val).is_integer() else mark_val
            status = student.get_subject_status(subject)
            tag = "pass" if status == "PASS" else "fail"
            text_widget.insert(tk.END, f"{subject:<18}: {mark_display:>5}   [", "normal")
            text_widget.insert(tk.END, status, tag)
            text_widget.insert(tk.END, "]\n", "normal")
 
        text_widget.insert(tk.END, sep + "\n", "normal")
        obtained = student.calculate_obtained_marks()
        obtained_display = int(obtained) if float(obtained).is_integer() else obtained
        text_widget.insert(tk.END, f"Total Marks      : {student.calculate_total_marks()}\n", "normal")
        text_widget.insert(tk.END, f"Obtained Marks   : {obtained_display}\n", "normal")
        text_widget.insert(tk.END, f"Percentage       : {student.calculate_percentage()}%\n", "normal")
        text_widget.insert(tk.END, f"Grade            : {student.calculate_grade()}\n", "normal")
 
        overall = student.calculate_status()
        overall_tag = "pass" if overall == "PASS" else "fail"
        text_widget.insert(tk.END, "Overall Status   : ", "normal")
        text_widget.insert(tk.END, overall + "\n", overall_tag)
 
        failed = student.failed_subjects()
        if failed:
            text_widget.insert(tk.END, f"Failed Subject(s): {', '.join(failed)}\n", "fail")
        text_widget.insert(tk.END, sep + "\n", "normal")
 
    # ---------------- Page 3: Update Marks ----------------
    def show_update_marks(self):
        self._clear_content()
        self._page_title("✏️ Update Student Marks")
 
        bar = tk.Frame(self.content, bg="#f0f2f5")
        bar.pack(padx=30, anchor="w")
        tk.Label(bar, text="Roll Number:", bg="#f0f2f5", font=("Segoe UI", 11)).pack(side="left")
        roll_entry = tk.Entry(bar, font=("Segoe UI", 11), width=20)
        roll_entry.pack(side="left", padx=10)
 
        form_frame = tk.Frame(self.content, bg="#f0f2f5")
        form_frame.pack(padx=30, pady=15, anchor="w")
 
        mark_entries = {}
        status_labels = {}
        overall_label = {"widget": None}
 
        def refresh_status_labels(*_):
            """Live-updates each subject's PASS/FAIL badge as marks are edited."""
            for subject, ent in mark_entries.items():
                val = ent.get().strip()
                lbl = status_labels[subject]
                try:
                    mark = float(val)
                    status = "PASS" if mark >= Student.MIN_PASS_MARK else "FAIL"
                    color = self.PASS_COLOR if status == "PASS" else self.FAIL_COLOR
                    lbl.config(text=status, fg=color)
                except ValueError:
                    lbl.config(text="?", fg="#9ca3af")
 
        def load_student():
            for w in form_frame.winfo_children():
                w.destroy()
            mark_entries.clear()
            status_labels.clear()
 
            roll = roll_entry.get().strip()
            student = self.system.find_by_roll(roll)
            if student is None:
                messagebox.showwarning("Not Found", f"No student found with roll number '{roll}'.")
                return
 
            tk.Label(form_frame, text=f"Editing marks for: {student.get_name()}",
                     bg="#f0f2f5", font=("Segoe UI", 12, "bold")).grid(
                row=0, column=0, columnspan=3, sticky="w", pady=(0, 10))
 
            current_marks = student.get_marks()
            for i, subject in enumerate(Student.SUBJECTS):
                tk.Label(form_frame, text=subject + ":", bg="#f0f2f5", font=("Segoe UI", 11),
                         width=16, anchor="w").grid(row=i + 1, column=0, sticky="w", pady=6)
                ent = tk.Entry(form_frame, font=("Segoe UI", 11), width=20)
                ent.insert(0, str(current_marks[subject]))
                ent.grid(row=i + 1, column=1, pady=6, padx=10)
                ent.bind("<KeyRelease>", refresh_status_labels)
                mark_entries[subject] = ent
 
                status = student.get_subject_status(subject)
                color = self.PASS_COLOR if status == "PASS" else self.FAIL_COLOR
                status_lbl = tk.Label(form_frame, text=status, bg="#f0f2f5",
                                       font=("Segoe UI", 10, "bold"), fg=color, width=6)
                status_lbl.grid(row=i + 1, column=2, sticky="w")
                status_labels[subject] = status_lbl
 
            overall_row = len(Student.SUBJECTS) + 1
            ov_status = student.calculate_status()
            ov_color = self.PASS_COLOR if ov_status == "PASS" else self.FAIL_COLOR
            overall_label["widget"] = tk.Label(
                form_frame, text=f"Overall Result: {ov_status}", bg="#f0f2f5",
                font=("Segoe UI", 12, "bold"), fg=ov_color)
            overall_label["widget"].grid(row=overall_row, column=0, columnspan=3, sticky="w", pady=(10, 0))
 
            def save_changes():
                try:
                    new_marks = {}
                    for subject, ent in mark_entries.items():
                        new_marks[subject] = ent.get().strip()
                    self.system.update_marks(roll, new_marks)
                    refreshed = self.system.find_by_roll(roll)
                    new_status = refreshed.calculate_status()
                    color = self.PASS_COLOR if new_status == "PASS" else self.FAIL_COLOR
                    if overall_label["widget"]:
                        overall_label["widget"].config(text=f"Overall Result: {new_status}", fg=color)
                    messagebox.showinfo("Success", f"Marks updated successfully!\nOverall Result: {new_status}")
                except ValueError as e:
                    messagebox.showerror("Input Error", str(e))
 
            tk.Button(form_frame, text="Save Changes", command=save_changes, bg="#059669",
                      fg="white", font=("Segoe UI", 11, "bold"), padx=20, pady=8, bd=0,
                      cursor="hand2").grid(row=overall_row + 1, column=0,
                                            columnspan=3, pady=15, sticky="w")
 
        tk.Button(bar, text="Load", command=load_student, bg="#2563eb", fg="white",
                  font=("Segoe UI", 10, "bold"), padx=15, pady=5, bd=0,
                  cursor="hand2").pack(side="left")
 
    # ---------------- Page 4: Delete Student ----------------
    def show_delete_student(self):
        self._clear_content()
        self._page_title("🗑️ Delete Student Record")
 
        bar = tk.Frame(self.content, bg="#f0f2f5")
        bar.pack(padx=30, anchor="w")
        tk.Label(bar, text="Roll Number:", bg="#f0f2f5", font=("Segoe UI", 11)).pack(side="left")
        roll_entry = tk.Entry(bar, font=("Segoe UI", 11), width=20)
        roll_entry.pack(side="left", padx=10)
 
        def do_delete():
            roll = roll_entry.get().strip()
            student = self.system.find_by_roll(roll)
            if student is None:
                messagebox.showwarning("Not Found", f"No student found with roll number '{roll}'.")
                return
            confirm = messagebox.askyesno("Confirm Delete",
                                           f"Delete record for '{student.get_name()}' (Roll {roll})?")
            if confirm:
                self.system.delete_student(roll)
                messagebox.showinfo("Deleted", "Student record deleted successfully.")
                roll_entry.delete(0, tk.END)
 
        tk.Button(bar, text="Delete", command=do_delete, bg="#dc2626", fg="white",
                  font=("Segoe UI", 10, "bold"), padx=15, pady=5, bd=0,
                  cursor="hand2").pack(side="left")
 
    # ---------------- Page 6: Display All ----------------
    def show_display_all(self):
        self._clear_content()
        self._page_title("📚 All Students")
 
        legend = tk.Frame(self.content, bg="#f0f2f5")
        legend.pack(padx=30, anchor="w", pady=(0, 8))
        tk.Label(legend, text="●", fg=self.PASS_COLOR, bg="#f0f2f5",
                 font=("Segoe UI", 12, "bold")).pack(side="left")
        tk.Label(legend, text="Pass", bg="#f0f2f5", font=("Segoe UI", 10)).pack(side="left", padx=(2, 15))
        tk.Label(legend, text="●", fg=self.FAIL_COLOR, bg="#f0f2f5",
                 font=("Segoe UI", 12, "bold")).pack(side="left")
        tk.Label(legend, text="Fail", bg="#f0f2f5", font=("Segoe UI", 10)).pack(side="left", padx=(2, 0))
 
        columns = ("roll", "id", "name", "class", "obtained", "total", "percentage", "grade", "status")
        tree = ttk.Treeview(self.content, columns=columns, show="headings", height=18)
        headings = ["Roll No", "Student ID", "Name", "Class", "Obtained", "Total",
                    "Percentage", "Grade", "Status"]
        widths = [70, 90, 150, 90, 80, 70, 90, 60, 80]
        for col, head, w in zip(columns, headings, widths):
            tree.heading(col, text=head)
            tree.column(col, width=w, anchor="center")
 
        # Row color tags for PASS / FAIL
        tree.tag_configure("pass_row", background="#dcfce7", foreground="#065f46")
        tree.tag_configure("fail_row", background="#fee2e2", foreground="#991b1b")
 
        for student in self.system.get_all_students():   # Loop through all students
            status = student.calculate_status()
            row_tag = "pass_row" if status == "PASS" else "fail_row"
            tree.insert("", tk.END, values=(
                student.get_roll_number(),
                student.get_id(),
                student.get_name(),
                student.get_class_section(),
                student.calculate_obtained_marks(),
                student.calculate_total_marks(),
                f"{student.calculate_percentage()}%",
                student.calculate_grade(),
                status,
            ), tags=(row_tag,))
 
        tree.pack(padx=30, pady=10, fill="both", expand=True)
 
    # ---------------- Exit ----------------
    def quit_app(self):
        if messagebox.askyesno("Exit", "Are you sure you want to exit?"):
            self.destroy()
 
 
# ==========================================================
# 5. PROGRAM ENTRY POINT
# ==========================================================
if __name__ == "__main__":
    app = StudentResultApp()
    app.mainloop()