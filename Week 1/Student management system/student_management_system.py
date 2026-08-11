import json
import os
import re
from abc import ABC, abstractmethod
from datetime import datetime

import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False


# ------------------------------------------------------------------
# MODULE-LEVEL CONSTANTS  (variables & modules concept)
# ------------------------------------------------------------------
DATA_FILE = "students_data.json"
PASS_MARK = 40          # per-subject pass threshold (same as Result System)
FULL_MARKS = 100
MAX_SUBJECTS = 15

BLOOD_GROUPS = ["Unknown", "A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]
ENROLLMENT_STATUSES = ["Active", "Inactive", "Graduated", "Suspended"]

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


# ------------------------------------------------------------------
# CUSTOM EXCEPTION  (basic error handling)
# ------------------------------------------------------------------
class InvalidDataError(Exception):
    """Raised when student data fails validation."""
    pass


# ==================================================================
# ABSTRACTION
# Person is an abstract base class. It can never be instantiated
# directly - it only exists to be inherited from.
# ==================================================================
class Person(ABC):
    def __init__(self, name, age, gender, contact):
        # ---------- ENCAPSULATION ----------
        # attributes are stored as "private" (double underscore)
        # and only ever touched through validated properties below
        self.__name = None
        self.__age = None
        self.__gender = None
        self.__contact = None

        self.name = name
        self.age = age
        self.gender = gender
        self.contact = contact

    # ---- name property ----
    @property
    def name(self):
        return self.__name

    @name.setter
    def name(self, value):
        if not value or not str(value).strip():
            raise InvalidDataError("Name cannot be empty.")
        self.__name = str(value).strip().title()

    # ---- age property ----
    @property
    def age(self):
        return self.__age

    @age.setter
    def age(self, value):
        try:
            value = int(value)
        except (ValueError, TypeError):
            raise InvalidDataError("Age must be a whole number.")
        if not (3 <= value <= 100):
            raise InvalidDataError("Age must be between 3 and 100.")
        self.__age = value

    # ---- gender property ----
    @property
    def gender(self):
        return self.__gender

    @gender.setter
    def gender(self, value):
        if value not in ("Male", "Female", "Other"):
            raise InvalidDataError("Gender must be Male, Female or Other.")
        self.__gender = value

    # ---- contact property ----
    @property
    def contact(self):
        return self.__contact

    @contact.setter
    def contact(self, value):
        value = str(value).strip()
        if not re.fullmatch(r"[0-9+\-\s]{7,15}", value):
            raise InvalidDataError("Enter a valid phone number.")
        self.__contact = value

    # ---------- ABSTRACT METHOD ----------
    # every subclass MUST implement this differently -> polymorphism
    @abstractmethod
    def get_details(self):
        pass

    def __str__(self):
        return f"{self.name} ({self.age}, {self.gender})"


# ==================================================================
# INHERITANCE (Level 1): Student extends Person
# ==================================================================
class Student(Person):
    """A regular fee-paying student."""

    _id_counter = 1  # class variable shared by every Student

    def __init__(self, name, age, gender, contact, course,
                 email="", address="", admission_date=None,
                 attendance_percent=100, subjects=None,
                 student_id=None, base_fee=50000,
                 father_name="", roll_number="", section="",
                 blood_group="Unknown", date_of_birth="",
                 enrollment_status="Active", fee_paid=0, remarks=""):
        # CONSTRUCTOR chaining -> reuse Person's validation
        super().__init__(name, age, gender, contact)

        self.student_id = student_id or self._generate_id()
        self.course = course
        self.email = email
        self.address = address
        self.admission_date = admission_date or datetime.now().strftime("%Y-%m-%d")
        self.attendance_percent = float(attendance_percent)
        self.subjects = subjects or {}     # {"Math": 78, "Physics": 55, ...}
        self.base_fee = float(base_fee)

        # ---- professional record-keeping fields ----
        self.father_name = str(father_name).strip().title() if father_name else ""
        self.roll_number = str(roll_number).strip()
        self.section = str(section).strip().upper()
        self.date_of_birth = str(date_of_birth).strip()
        self.remarks = str(remarks).strip()

        if blood_group not in BLOOD_GROUPS:
            raise InvalidDataError(f"Blood group must be one of: {', '.join(BLOOD_GROUPS)}")
        self.blood_group = blood_group

        if enrollment_status not in ENROLLMENT_STATUSES:
            raise InvalidDataError(f"Status must be one of: {', '.join(ENROLLMENT_STATUSES)}")
        self.enrollment_status = enrollment_status

        try:
            fee_paid = float(fee_paid)
        except (ValueError, TypeError):
            raise InvalidDataError("Fee paid must be a number.")
        if fee_paid < 0:
            raise InvalidDataError("Fee paid cannot be negative.")
        self.fee_paid = fee_paid

    @classmethod
    def _generate_id(cls):
        new_id = f"STU{cls._id_counter:04d}"
        cls._id_counter += 1
        return new_id

    # ---------------- functions / loops on subject marks ----------------
    def calculate_percentage(self):
        if not self.subjects:
            return 0.0
        total = sum(self.subjects.values())
        return round(total / (len(self.subjects) * FULL_MARKS) * 100, 2)

    def calculate_grade(self):
        pct = self.calculate_percentage()
        if pct >= 90:
            return "A+"
        elif pct >= 80:
            return "A"
        elif pct >= 70:
            return "B"
        elif pct >= 60:
            return "C"
        elif pct >= 50:
            return "D"
        else:
            return "F"

    def get_pass_fail_status(self):
        """Same rule as the Result System: EVERY subject must clear
        the pass mark, otherwise the student fails overall."""
        if not self.subjects:
            return "N/A"
        for marks in self.subjects.values():
            if marks < PASS_MARK:
                return "Fail"
        return "Pass"

    # ---------------- POLYMORPHISM ----------------
    # calculate_fees() will be OVERRIDDEN by ScholarshipStudent
    def calculate_fees(self):
        return self.base_fee

    def calculate_fee_due(self):
        return max(round(self.calculate_fees() - self.fee_paid, 2), 0)

    def get_fee_status(self):
        due = self.calculate_fee_due()
        if due <= 0:
            return "Paid"
        elif self.fee_paid > 0:
            return "Partial"
        else:
            return "Unpaid"

    # get_details() is OVERRIDDEN too -> different output per subclass
    def get_details(self):
        roll = f"Roll {self.roll_number}" if self.roll_number else self.student_id
        section = f" - Sec {self.section}" if self.section else ""
        return (
            f"[{self.student_id}] {roll}{section} | {self.name} | {self.course} | "
            f"Age {self.age} | Attendance {self.attendance_percent}% | "
            f"Grade {self.calculate_grade()} ({self.get_pass_fail_status()}) | "
            f"Fee Due: Rs.{self.calculate_fee_due():,.0f} ({self.get_fee_status()})"
        )

    # ---------------- serialization for JSON storage ----------------
    def to_dict(self):
        return {
            "type": "Student",
            "student_id": self.student_id,
            "name": self.name,
            "age": self.age,
            "gender": self.gender,
            "contact": self.contact,
            "course": self.course,
            "email": self.email,
            "address": self.address,
            "admission_date": self.admission_date,
            "attendance_percent": self.attendance_percent,
            "subjects": self.subjects,
            "base_fee": self.base_fee,
            "father_name": self.father_name,
            "roll_number": self.roll_number,
            "section": self.section,
            "blood_group": self.blood_group,
            "date_of_birth": self.date_of_birth,
            "enrollment_status": self.enrollment_status,
            "fee_paid": self.fee_paid,
            "remarks": self.remarks,
        }

    @staticmethod
    def from_dict(d):
        common = dict(
            name=d["name"], age=d["age"], gender=d["gender"],
            contact=d["contact"], course=d["course"], email=d.get("email", ""),
            address=d.get("address", ""), admission_date=d.get("admission_date"),
            attendance_percent=d.get("attendance_percent", 100),
            subjects=d.get("subjects", {}), student_id=d["student_id"],
            base_fee=d.get("base_fee", 50000),
            father_name=d.get("father_name", ""),
            roll_number=d.get("roll_number", ""),
            section=d.get("section", ""),
            blood_group=d.get("blood_group", "Unknown"),
            date_of_birth=d.get("date_of_birth", ""),
            enrollment_status=d.get("enrollment_status", "Active"),
            fee_paid=d.get("fee_paid", 0),
            remarks=d.get("remarks", ""),
        )
        if d.get("type") == "ScholarshipStudent":
            obj = ScholarshipStudent(scholarship_percent=d.get("scholarship_percent", 0), **common)
        else:
            obj = Student(**common)

        # keep the id counter ahead of whatever was loaded from disk
        try:
            num = int(d["student_id"].replace("STU", ""))
            Student._id_counter = max(Student._id_counter, num + 1)
        except (ValueError, KeyError):
            pass
        return obj


# ==================================================================
# INHERITANCE (Level 2 / multi-level): ScholarshipStudent extends Student
# ==================================================================
class ScholarshipStudent(Student):
    """A student who receives a fee discount."""

    def __init__(self, *args, scholarship_percent=0, **kwargs):
        super().__init__(*args, **kwargs)
        if not (0 <= scholarship_percent <= 100):
            raise InvalidDataError("Scholarship percent must be 0-100.")
        self.scholarship_percent = float(scholarship_percent)

    # ---- POLYMORPHISM: overrides Student.calculate_fees() ----
    def calculate_fees(self):
        discount = self.base_fee * (self.scholarship_percent / 100)
        return self.base_fee - discount

    # ---- POLYMORPHISM: overrides Student.get_details() ----
    def get_details(self):
        base = super().get_details()
        return base + f" | Scholarship: {self.scholarship_percent:.0f}%"

    def to_dict(self):
        d = super().to_dict()
        d["type"] = "ScholarshipStudent"
        d["scholarship_percent"] = self.scholarship_percent
        return d


# ==================================================================
# StudentManager - handles the collection + persistence (CRUD)
# ==================================================================
class StudentManager:
    def __init__(self, filepath=DATA_FILE):
        self.filepath = filepath
        self.students = []  # list of Student / ScholarshipStudent objects
        self.load()

    # ---------------- CRUD ----------------
    def add_student(self, student):
        self.students.append(student)
        self.save()

    def delete_student(self, student_id):
        student = self.find_by_id(student_id)
        if student:
            self.students.remove(student)
            self.save()
            return True
        return False

    def find_by_id(self, student_id):
        for s in self.students:
            if s.student_id == student_id:
                return s
        return None

    def search(self, keyword):
        keyword = keyword.lower().strip()
        results = []
        for s in self.students:
            haystack = " ".join([
                s.student_id, s.name, s.course, s.roll_number,
                s.section, s.father_name
            ]).lower()
            if keyword in haystack:
                results.append(s)
        return results

    # ---------------- stats (loops + conditionals) ----------------
    def get_statistics(self):
        total = len(self.students)
        if total == 0:
            return {"total": 0, "avg_percentage": 0, "pass_count": 0,
                     "fail_count": 0, "scholarship_count": 0, "courses": {},
                     "active_count": 0, "fees_collected": 0, "fees_due": 0}

        avg_pct = round(sum(s.calculate_percentage() for s in self.students) / total, 2)
        pass_count = sum(1 for s in self.students if s.get_pass_fail_status() == "Pass")
        fail_count = sum(1 for s in self.students if s.get_pass_fail_status() == "Fail")
        scholarship_count = sum(1 for s in self.students if isinstance(s, ScholarshipStudent))
        active_count = sum(1 for s in self.students if s.enrollment_status == "Active")
        fees_collected = sum(s.fee_paid for s in self.students)
        fees_due = sum(s.calculate_fee_due() for s in self.students)

        courses = {}
        for s in self.students:
            courses[s.course] = courses.get(s.course, 0) + 1

        return {
            "total": total, "avg_percentage": avg_pct, "pass_count": pass_count,
            "fail_count": fail_count, "scholarship_count": scholarship_count,
            "courses": courses, "active_count": active_count,
            "fees_collected": fees_collected, "fees_due": fees_due,
        }

    # ---------------- persistence ----------------
    def save(self):
        data = [s.to_dict() for s in self.students]
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def load(self):
        if not os.path.exists(self.filepath):
            self.students = []
            return
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.students = [Student.from_dict(d) for d in data]
        except (json.JSONDecodeError, KeyError):
            self.students = []

    # ---------------- Excel export (like the attendance dashboard) ----------------
    def export_to_excel(self, filepath="students_report.xlsx"):
        if not OPENPYXL_AVAILABLE:
            raise RuntimeError("openpyxl is not installed.")

        wb = Workbook()
        ws = wb.active
        ws.title = "Students"

        headers = ["ID", "Roll No", "Name", "Father/Guardian", "Section", "Course",
                   "Age", "Gender", "Contact", "Blood Group", "Attendance %",
                   "Percentage", "Grade", "Result", "Fee Total (Rs.)",
                   "Fee Paid (Rs.)", "Fee Due (Rs.)", "Fee Status",
                   "Enrollment Status", "Scholarship", "Remarks"]
        ws.append(headers)

        header_fill = PatternFill(start_color="FF6B00", end_color="FF6B00", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True)
        for col in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=col)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center")

        pass_fill = PatternFill(start_color="D7F4DC", end_color="D7F4DC", fill_type="solid")
        fail_fill = PatternFill(start_color="FBD5D5", end_color="FBD5D5", fill_type="solid")

        for row_i, s in enumerate(self.students, start=2):
            status = s.get_pass_fail_status()
            scholarship = f"{s.scholarship_percent:.0f}%" if isinstance(s, ScholarshipStudent) else "-"
            row_values = [
                s.student_id, s.roll_number, s.name, s.father_name, s.section, s.course,
                s.age, s.gender, s.contact, s.blood_group, s.attendance_percent,
                s.calculate_percentage(), s.calculate_grade(), status,
                round(s.calculate_fees(), 0), round(s.fee_paid, 0), round(s.calculate_fee_due(), 0),
                s.get_fee_status(), s.enrollment_status, scholarship, s.remarks,
            ]
            ws.append(row_values)
            fill = pass_fill if status == "Pass" else (fail_fill if status == "Fail" else None)
            if fill:
                for col in range(1, len(headers) + 1):
                    ws.cell(row=row_i, column=col).fill = fill

        thin = Side(style="thin", color="CCCCCC")
        border = Border(left=thin, right=thin, top=thin, bottom=thin)
        for row in ws.iter_rows(min_row=1, max_row=ws.max_row, max_col=len(headers)):
            for cell in row:
                cell.border = border

        widths = [10, 9, 18, 18, 8, 14, 6, 8, 14, 11, 12, 11, 8, 8, 13, 13, 12, 11, 15, 11, 20]
        for i, w in enumerate(widths, start=1):
            col_letter = ws.cell(row=1, column=i).column_letter
            ws.column_dimensions[col_letter].width = w

        ws.freeze_panes = "A2"
        wb.save(filepath)
        return filepath


# ==================================================================
# GUI
# ==================================================================
class StudentManagementApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Student Management System - Citi Foods Internship Project")
        self.geometry("1200x700")
        self.minsize(1050, 640)

        self.manager = StudentManager()
        self.selected_id = None  # currently selected student for edit/delete

        self._build_layout()
        self._show_dashboard()

    # ---------------------------------------------------------- layout
    def _build_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # ---- sidebar ----
        sidebar = ctk.CTkFrame(self, width=210, corner_radius=0, fg_color="#1f2937")
        sidebar.grid(row=0, column=0, sticky="nswe")
        sidebar.grid_propagate(False)

        ctk.CTkLabel(sidebar, text="\U0001F393 SMS", font=("Georgia", 22, "bold"),
                     text_color="white").pack(pady=(30, 10))
        ctk.CTkLabel(sidebar, text="Student Management\nSystem", font=("Arial", 12),
                     text_color="#9ca3af", justify="center").pack(pady=(0, 30))

        nav_items = [
            ("Dashboard", self._show_dashboard),
            ("Add Student", self._show_add_form),
            ("Manage Students", self._show_manage),
            ("Search", self._show_search),
            ("Export Report", self._export_report),
        ]
        for label, cmd in nav_items:
            ctk.CTkButton(sidebar, text=label, command=cmd, anchor="w",
                          fg_color="transparent", hover_color="#374151",
                          font=("Arial", 14), height=42).pack(fill="x", padx=15, pady=4)

        ctk.CTkLabel(sidebar, text="Online Citi Foods (Pvt) Ltd\nAI & CS Internship Program",
                     font=("Arial", 10), text_color="#6b7280", justify="center").pack(
            side="bottom", pady=15)

        # ---- main content area ----
        self.content = ctk.CTkFrame(self, fg_color="#f3f4f6", corner_radius=0)
        self.content.grid(row=0, column=1, sticky="nswe")

    def _clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    # ---------------------------------------------------------- DASHBOARD
    def _show_dashboard(self):
        self._clear_content()
        stats = self.manager.get_statistics()

        ctk.CTkLabel(self.content, text="Dashboard", font=("Georgia", 26, "bold"),
                     text_color="#1f2937").pack(anchor="w", padx=30, pady=(25, 15))

        cards_frame = ctk.CTkFrame(self.content, fg_color="transparent")
        cards_frame.pack(fill="x", padx=30)
        for i in range(5):
            cards_frame.grid_columnconfigure(i, weight=1)

        cards_row1 = [
            ("Total Students", stats["total"], "#3b82f6"),
            ("Active", stats["active_count"], "#06b6d4"),
            ("Passing", stats["pass_count"], "#22c55e"),
            ("Failing", stats["fail_count"], "#ef4444"),
            ("Scholarships", stats["scholarship_count"], "#f59e0b"),
        ]
        for i, (label, value, color) in enumerate(cards_row1):
            self._make_card(cards_frame, i, label, value, color)

        cards_frame2 = ctk.CTkFrame(self.content, fg_color="transparent")
        cards_frame2.pack(fill="x", padx=30, pady=(10, 0))
        for i in range(5):
            cards_frame2.grid_columnconfigure(i, weight=1)

        cards_row2 = [
            ("Average Score", f'{stats["avg_percentage"]}%', "#8b5cf6"),
            ("Fees Collected", f'Rs.{stats["fees_collected"]:,.0f}', "#16a34a"),
            ("Fees Due", f'Rs.{stats["fees_due"]:,.0f}', "#dc2626"),
        ]
        for i, (label, value, color) in enumerate(cards_row2):
            self._make_card(cards_frame2, i, label, value, color)

        if stats["total"] == 0:
            ctk.CTkLabel(self.content, text="No students yet. Click 'Add Student' to get started.",
                         font=("Arial", 14), text_color="#9ca3af").pack(pady=40)
            return

        # course breakdown
        ctk.CTkLabel(self.content, text="Students per Course", font=("Arial", 16, "bold"),
                     text_color="#1f2937").pack(anchor="w", padx=30, pady=(25, 5))
        course_frame = ctk.CTkFrame(self.content, fg_color="white", corner_radius=10)
        course_frame.pack(fill="x", padx=30, pady=5)
        for course, count in stats["courses"].items():
            row = ctk.CTkFrame(course_frame, fg_color="transparent")
            row.pack(fill="x", padx=15, pady=6)
            ctk.CTkLabel(row, text=course, font=("Arial", 13)).pack(side="left")
            ctk.CTkLabel(row, text=str(count), font=("Arial", 13, "bold"),
                         text_color="#3b82f6").pack(side="right")

    def _make_card(self, parent, col, label, value, color):
        card = ctk.CTkFrame(parent, fg_color="white", corner_radius=12, height=100)
        card.grid(row=0, column=col, padx=6, pady=5, sticky="nswe")
        card.grid_propagate(False)
        ctk.CTkLabel(card, text=str(value), font=("Arial", 22, "bold"),
                     text_color=color).pack(pady=(16, 0))
        ctk.CTkLabel(card, text=label, font=("Arial", 12),
                     text_color="#6b7280").pack()

    # ---------------------------------------------------------- ADD / EDIT FORM
    def _show_add_form(self, edit_student=None):
        self._clear_content()
        e = edit_student
        title = f"Edit Student - {e.name}" if e else "Add New Student"
        ctk.CTkLabel(self.content, text=title, font=("Georgia", 24, "bold"),
                     text_color="#1f2937").pack(anchor="w", padx=30, pady=(20, 10))

        scroll = ctk.CTkScrollableFrame(self.content, fg_color="#f3f4f6")
        scroll.pack(fill="both", expand=True, padx=30, pady=10)

        fields = {}

        def section(title_text):
            box = ctk.CTkFrame(scroll, fg_color="white", corner_radius=12)
            box.pack(fill="x", pady=(0, 14))
            ctk.CTkLabel(box, text=title_text, font=("Arial", 15, "bold"),
                         text_color="#f97316").pack(anchor="w", padx=18, pady=(14, 4))
            grid = ctk.CTkFrame(box, fg_color="transparent")
            grid.pack(fill="x", padx=18, pady=(0, 16))
            grid.grid_columnconfigure((0, 1), weight=1)
            return grid

        def labeled_entry(parent, row, col, label, default=""):
            ctk.CTkLabel(parent, text=label, font=("Arial", 12, "bold"),
                         text_color="#374151").grid(row=row * 2, column=col, sticky="w", padx=10, pady=(8, 0))
            entry = ctk.CTkEntry(parent, width=270, height=34)
            entry.insert(0, "" if default is None else str(default))
            entry.grid(row=row * 2 + 1, column=col, sticky="w", padx=10, pady=(0, 4))
            return entry

        def labeled_dropdown(parent, row, col, label, values, default):
            ctk.CTkLabel(parent, text=label, font=("Arial", 12, "bold"),
                         text_color="#374151").grid(row=row * 2, column=col, sticky="w", padx=10, pady=(8, 0))
            var = ctk.StringVar(value=default)
            ctk.CTkOptionMenu(parent, values=values, variable=var, width=270).grid(
                row=row * 2 + 1, column=col, sticky="w", padx=10, pady=(0, 4))
            return var

        # ---------------- Personal Information ----------------
        p1 = section("Personal Information")
        fields["name"] = labeled_entry(p1, 0, 0, "Full Name*", e.name if e else "")
        fields["age"] = labeled_entry(p1, 0, 1, "Age*", e.age if e else "")
        fields["dob"] = labeled_entry(p1, 1, 0, "Date of Birth (YYYY-MM-DD)", e.date_of_birth if e else "")
        gender_var = labeled_dropdown(p1, 1, 1, "Gender*", ["Male", "Female", "Other"], e.gender if e else "Male")
        fields["father_name"] = labeled_entry(p1, 2, 0, "Father / Guardian Name", e.father_name if e else "")
        blood_var = labeled_dropdown(p1, 2, 1, "Blood Group", BLOOD_GROUPS, e.blood_group if e else "Unknown")
        fields["contact"] = labeled_entry(p1, 3, 0, "Contact Number*", e.contact if e else "")
        fields["email"] = labeled_entry(p1, 3, 1, "Email", e.email if e else "")
        fields["address"] = labeled_entry(p1, 4, 0, "Address", e.address if e else "")
        status_var = labeled_dropdown(p1, 4, 1, "Enrollment Status", ENROLLMENT_STATUSES,
                                       e.enrollment_status if e else "Active")

        # ---------------- Academic Information ----------------
        p2 = section("Academic Information")
        fields["course"] = labeled_entry(p2, 0, 0, "Course / Class*", e.course if e else "")
        fields["roll_number"] = labeled_entry(p2, 0, 1, "Roll Number", e.roll_number if e else "")
        fields["section"] = labeled_entry(p2, 1, 0, "Section", e.section if e else "")
        fields["attendance"] = labeled_entry(p2, 1, 1, "Attendance %", e.attendance_percent if e else "100")

        # ---------------- Fee Information ----------------
        p3 = section("Fee Information")
        fields["base_fee"] = labeled_entry(p3, 0, 0, "Base Fee (Rs.)", e.base_fee if e else "50000")
        fields["fee_paid"] = labeled_entry(p3, 0, 1, "Fee Paid (Rs.)", e.fee_paid if e else "0")
        scholarship_var = ctk.BooleanVar(value=isinstance(e, ScholarshipStudent) if e else False)
        ctk.CTkCheckBox(p3, text="Scholarship Student", variable=scholarship_var,
                        font=("Arial", 12)).grid(row=2, column=0, sticky="w", padx=10, pady=(8, 0))
        fields["scholarship_pct"] = labeled_entry(
            p3, 1, 1, "Scholarship % (if any)",
            e.scholarship_percent if isinstance(e, ScholarshipStudent) else "0")

        # ---------------- Subjects & Marks (DYNAMIC) ----------------
        subj_box = ctk.CTkFrame(scroll, fg_color="white", corner_radius=12)
        subj_box.pack(fill="x", pady=(0, 14))
        header_row = ctk.CTkFrame(subj_box, fg_color="transparent")
        header_row.pack(fill="x", padx=18, pady=(14, 4))
        ctk.CTkLabel(header_row, text="Subjects & Marks (out of 100)", font=("Arial", 15, "bold"),
                     text_color="#f97316").pack(side="left")
        ctk.CTkLabel(subj_box, text="Add as many subjects as needed - there is no fixed limit.",
                     font=("Arial", 11), text_color="#9ca3af").pack(anchor="w", padx=18)

        subjects_list_frame = ctk.CTkFrame(subj_box, fg_color="transparent")
        subjects_list_frame.pack(fill="x", padx=18, pady=(6, 6))

        existing_subjects = list(e.subjects.items()) if (e and e.subjects) else [("", "")]
        subject_data = [[str(n), str(m)] for n, m in existing_subjects]
        subject_entries = []

        def sync_subject_data():
            for i, (ne, me) in enumerate(subject_entries):
                subject_data[i] = [ne.get(), me.get()]

        def rebuild_subjects():
            for w in subjects_list_frame.winfo_children():
                w.destroy()
            subject_entries.clear()
            for idx, (sname, smark) in enumerate(subject_data):
                row = ctk.CTkFrame(subjects_list_frame, fg_color="transparent")
                row.pack(fill="x", pady=3)
                ctk.CTkLabel(row, text=f"{idx + 1}.", width=20,
                             font=("Arial", 12)).pack(side="left")
                ne = ctk.CTkEntry(row, width=220, placeholder_text="Subject name")
                ne.insert(0, sname)
                ne.pack(side="left", padx=(4, 8))
                me = ctk.CTkEntry(row, width=90, placeholder_text="Marks /100")
                me.insert(0, smark)
                me.pack(side="left", padx=(0, 8))
                ctk.CTkButton(row, text="\u2715", width=32, fg_color="#ef4444",
                              hover_color="#dc2626",
                              command=lambda i=idx: remove_subject(i)).pack(side="left")
                subject_entries.append((ne, me))

        def add_subject():
            sync_subject_data()
            if len(subject_data) >= MAX_SUBJECTS:
                messagebox.showwarning("Limit reached", f"Maximum {MAX_SUBJECTS} subjects allowed.")
                return
            subject_data.append(["", ""])
            rebuild_subjects()

        def remove_subject(i):
            sync_subject_data()
            if len(subject_data) <= 1:
                subject_data[0] = ["", ""]
            else:
                subject_data.pop(i)
            rebuild_subjects()

        rebuild_subjects()

        add_subj_btn_row = ctk.CTkFrame(subj_box, fg_color="transparent")
        add_subj_btn_row.pack(fill="x", padx=18, pady=(0, 16))
        ctk.CTkButton(add_subj_btn_row, text="+ Add Subject", command=add_subject,
                     width=150, fg_color="#22c55e", hover_color="#16a34a").pack(side="left")

        # ---------------- Additional Notes ----------------
        p4 = section("Additional Notes")
        ctk.CTkLabel(p4, text="Remarks", font=("Arial", 12, "bold"),
                     text_color="#374151").grid(row=0, column=0, sticky="w", padx=10, pady=(8, 0))
        remarks_box = ctk.CTkTextbox(p4, width=560, height=70)
        remarks_box.grid(row=1, column=0, columnspan=2, sticky="w", padx=10, pady=(0, 8))
        if e and e.remarks:
            remarks_box.insert("1.0", e.remarks)

        # ---------------- submit ----------------
        def submit():
            try:
                sync_subject_data()
                subjects = {}
                for sname, smark in subject_data:
                    sname, smark = sname.strip(), smark.strip()
                    if sname and smark:
                        mark_val = int(smark)
                        if not (0 <= mark_val <= FULL_MARKS):
                            raise InvalidDataError(f"Marks for {sname} must be 0-100.")
                        subjects[sname] = mark_val

                common_kwargs = dict(
                    name=fields["name"].get(),
                    age=fields["age"].get(),
                    gender=gender_var.get(),
                    contact=fields["contact"].get(),
                    course=fields["course"].get(),
                    email=fields["email"].get(),
                    address=fields["address"].get(),
                    attendance_percent=fields["attendance"].get() or 0,
                    subjects=subjects,
                    base_fee=fields["base_fee"].get() or 0,
                    father_name=fields["father_name"].get(),
                    roll_number=fields["roll_number"].get(),
                    section=fields["section"].get(),
                    blood_group=blood_var.get(),
                    date_of_birth=fields["dob"].get(),
                    enrollment_status=status_var.get(),
                    fee_paid=fields["fee_paid"].get() or 0,
                    remarks=remarks_box.get("1.0", "end").strip(),
                )

                if e:  # editing existing student -> replace in place
                    self.manager.delete_student(e.student_id)
                    common_kwargs["student_id"] = e.student_id
                    common_kwargs["admission_date"] = e.admission_date

                if scholarship_var.get():
                    pct = float(fields["scholarship_pct"].get() or 0)
                    new_student = ScholarshipStudent(scholarship_percent=pct, **common_kwargs)
                else:
                    new_student = Student(**common_kwargs)

                self.manager.add_student(new_student)
                messagebox.showinfo("Success", f"{'Updated' if e else 'Added'} {new_student.name} successfully!")
                self._show_manage()

            except InvalidDataError as err:
                messagebox.showerror("Invalid Data", str(err))
            except ValueError:
                messagebox.showerror("Invalid Data", "Please check numeric fields (age, marks, attendance, fee).")

        btn_frame = ctk.CTkFrame(self.content, fg_color="transparent")
        btn_frame.pack(pady=15)
        ctk.CTkButton(btn_frame, text="Save Student", command=submit, width=180,
                     height=40, fg_color="#f97316", hover_color="#ea580c",
                     font=("Arial", 14, "bold")).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Cancel", command=self._show_manage, width=120,
                     height=40, fg_color="#9ca3af", hover_color="#6b7280").pack(side="left", padx=10)

    # ---------------------------------------------------------- MANAGE (table view)
    def _show_manage(self):
        self._clear_content()
        ctk.CTkLabel(self.content, text="Manage Students", font=("Georgia", 24, "bold"),
                     text_color="#1f2937").pack(anchor="w", padx=30, pady=(20, 10))
        self._build_table(self.content, self.manager.students, show_actions=True)

    # ---------------------------------------------------------- shared table builder
    COLUMNS = [
        ("id", "ID", 90),
        ("roll", "Roll No", 80),
        ("name", "Name", 150),
        ("father", "Father/Guardian", 150),
        ("section", "Section", 70),
        ("course", "Course", 110),
        ("age", "Age", 50),
        ("gender", "Gender", 70),
        ("contact", "Contact", 120),
        ("blood", "Blood Grp", 80),
        ("attendance", "Attend %", 80),
        ("percentage", "Score %", 80),
        ("grade", "Grade", 60),
        ("result", "Result", 70),
        ("fee_total", "Fee Total", 90),
        ("fee_paid", "Fee Paid", 90),
        ("fee_due", "Fee Due", 90),
        ("fee_status", "Fee Status", 90),
        ("enroll", "Enrollment", 90),
    ]

    def _build_table(self, parent, student_list, show_actions=False):
        table_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        table_frame.pack(fill="both", expand=True, padx=30, pady=10)
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", rowheight=30, font=("Arial", 11))
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"),
                        background="#f97316", foreground="white")

        col_ids = [c[0] for c in self.COLUMNS]
        tree = ttk.Treeview(table_frame, columns=col_ids, show="headings", height=15)

        for cid, head, width in self.COLUMNS:
            tree.heading(cid, text=head, command=lambda c=cid: self._sort_tree(tree, c, False))
            anchor = "w" if cid in ("name", "father") else "center"
            tree.column(cid, width=width, anchor=anchor, stretch=False)

        tree.tag_configure("pass", background="#e8f9ee")
        tree.tag_configure("fail", background="#fde8e8")

        for s in student_list:
            status = s.get_pass_fail_status()
            tag = "pass" if status == "Pass" else ("fail" if status == "Fail" else "")
            scholarship_mark = " (Sch)" if isinstance(s, ScholarshipStudent) else ""
            tree.insert("", "end", values=(
                s.student_id, s.roll_number or "-", s.name + scholarship_mark,
                s.father_name or "-", s.section or "-", s.course, s.age, s.gender,
                s.contact, s.blood_group, f"{s.attendance_percent}%",
                f"{s.calculate_percentage()}%", s.calculate_grade(), status,
                f"{s.calculate_fees():,.0f}", f"{s.fee_paid:,.0f}",
                f"{s.calculate_fee_due():,.0f}", s.get_fee_status(), s.enrollment_status,
            ), tags=(tag,))

        # ---- scrollbars: vertical AND horizontal ----
        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        tree.grid(row=0, column=0, sticky="nsew", padx=(10, 0), pady=(10, 0))
        vsb.grid(row=0, column=1, sticky="ns", pady=(10, 0))
        hsb.grid(row=1, column=0, sticky="ew", padx=(10, 0))

        def on_select(event=None):
            sel = tree.selection()
            if sel:
                self.selected_id = tree.item(sel[0])["values"][0]

        tree.bind("<<TreeviewSelect>>", on_select)

        if show_actions:
            btn_frame = ctk.CTkFrame(parent, fg_color="transparent")
            btn_frame.pack(pady=(0, 15))
            ctk.CTkButton(btn_frame, text="Edit Selected", command=self._edit_selected,
                         width=150, fg_color="#3b82f6", hover_color="#2563eb").pack(side="left", padx=8)
            ctk.CTkButton(btn_frame, text="Delete Selected", command=self._delete_selected,
                         width=150, fg_color="#ef4444", hover_color="#dc2626").pack(side="left", padx=8)
            ctk.CTkButton(btn_frame, text="Add New", command=self._show_add_form,
                         width=150, fg_color="#22c55e", hover_color="#16a34a").pack(side="left", padx=8)

        return tree

    def _sort_tree(self, tree, col, reverse):
        data = [(tree.set(k, col), k) for k in tree.get_children("")]

        def sort_key(item):
            val = item[0].replace("%", "").replace(",", "").replace("Rs.", "").strip()
            try:
                return (0, float(val))
            except ValueError:
                return (1, val.lower())

        data.sort(key=sort_key, reverse=reverse)
        for index, (_, k) in enumerate(data):
            tree.move(k, "", index)
        tree.heading(col, command=lambda: self._sort_tree(tree, col, not reverse))

    def _edit_selected(self):
        if not self.selected_id:
            messagebox.showwarning("No Selection", "Please select a student first.")
            return
        student = self.manager.find_by_id(str(self.selected_id))
        if student:
            self._show_add_form(edit_student=student)

    def _delete_selected(self):
        if not self.selected_id:
            messagebox.showwarning("No Selection", "Please select a student first.")
            return
        student = self.manager.find_by_id(str(self.selected_id))
        if student and messagebox.askyesno("Confirm Delete", f"Delete {student.name}? This cannot be undone."):
            self.manager.delete_student(student.student_id)
            self.selected_id = None
            self._show_manage()

    # ---------------------------------------------------------- SEARCH
    def _show_search(self):
        self._clear_content()
        ctk.CTkLabel(self.content, text="Search Students", font=("Georgia", 24, "bold"),
                     text_color="#1f2937").pack(anchor="w", padx=30, pady=(20, 10))

        search_frame = ctk.CTkFrame(self.content, fg_color="transparent")
        search_frame.pack(fill="x", padx=30, pady=5)

        entry = ctk.CTkEntry(search_frame, width=400, height=38,
                             placeholder_text="Search by ID, roll no, name, course, section, or guardian...")
        entry.pack(side="left", padx=(0, 10))

        results_holder = {"frame": None}

        def do_search():
            if results_holder["frame"]:
                results_holder["frame"].destroy()
            keyword = entry.get()
            results = self.manager.search(keyword) if keyword else self.manager.students
            results_holder["frame"] = ctk.CTkFrame(self.content, fg_color="transparent")
            results_holder["frame"].pack(fill="both", expand=True)
            if results:
                self._build_table(results_holder["frame"], results, show_actions=False)
            else:
                ctk.CTkLabel(results_holder["frame"], text="No matching students found.",
                             text_color="#9ca3af", font=("Arial", 13)).pack(pady=20)

        ctk.CTkButton(search_frame, text="Search", command=do_search, width=100,
                     fg_color="#f97316", hover_color="#ea580c").pack(side="left")
        entry.bind("<Return>", lambda ev: do_search())
        do_search()

    # ---------------------------------------------------------- EXPORT
    def _export_report(self):
        if not OPENPYXL_AVAILABLE:
            messagebox.showerror("Missing Dependency", "Please install openpyxl:\npip install openpyxl")
            return
        if not self.manager.students:
            messagebox.showwarning("No Data", "Add at least one student before exporting.")
            return
        try:
            path = self.manager.export_to_excel()
            messagebox.showinfo("Exported", f"Report saved as '{path}' in the current folder.")
        except Exception as err:
            messagebox.showerror("Export Failed", str(err))


# ==================================================================
# ENTRY POINT
# ==================================================================
if __name__ == "__main__":
    app = StudentManagementApp()
    app.mainloop()
