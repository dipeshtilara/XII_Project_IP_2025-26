import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
import csv

# ---------------------------- Data ----------------------------
QUESTIONS_10 = [
    "1. Which subject do you enjoy the most?📒",
    "2. Do you like solving numerical problems or memorizing concepts?📄",
    "3. Do you enjoy creative writing?📝",
    "4. Do you like logical puzzles?🤔",
    "5. Do you like working with living organisms or machines?🌻",
    "6. Do you enjoy data analysis or graphs?📊",
    "7. Which exam interests you the most?📃",
    "8. What motivates you the most?🤑",
    "9. Where would you like to work in future?",
    "10. What is your long-term dream?"
]

OPTIONS_10 = [
    [("Math", (2,1,0)), ("Science", (2,0,0)), ("Social Studies", (0,0,2)), ("Languages", (0,0,2))],
    [("Numerical Problems", (2,1,0)), ("Memorizing Concepts", (1,0,1))],
    [("Creative Writing", (0,0,2)), ("Sometimes", (0,0,1))],
    [("Logical Puzzles", (2,1,0)), ("Sometimes", (1,1,0))],
    [("Machines", (2,0,0)), ("Living Organisms", (2,0,0))],
    [("Data Analysis", (1,2,0)), ("Graphs", (1,1,0))],
    [("JEE", (2,0,0)), ("NEET", (2,0,0)), ("Other", (0,0,1))],
    [("Money", (0,2,0)), ("Creativity", (0,0,2))],
    [("Lab", (2,0,0)), ("Hospital", (2,0,0)), ("Corporate", (0,2,0))],
    [("Scientist", (2,0,0)), ("Doctor", (2,0,0)), ("Engineer", (2,0,0)), ("Teacher", (0,0,2))]
]

STREAMS = ["Science", "Commerce", "Arts"]

CAREER_QUESTIONS_12 = {
    "Science": [
        ("Which subject do you enjoy the most?", ["Physics", "Chemistry", "Biology", "Math"]),
        ("Do you prefer working with machines/technology or with living organisms?", ["Machines/Technology", "Living Organisms"]),
        ("Would you like to pursue research, engineering, or medicine?", ["Research", "Engineering", "Medicine"]),
        ("Do you enjoy solving numerical problems or memorizing concepts?", ["Numerical Problems", "Memorizing Concepts"]),
        ("Which exam are you preparing for?", ["JEE", "NEET", "Other"]),
        ("Where would you prefer to work in the future?", ["Lab", "Hospital", "Corporate", "Academics"]),
        ("What is your long-term dream?", ["Scientist👨‍🔬", "Doctor🩺", "Engineer👩‍🔬", "Professor👩‍🏫","Astronomer"])
    ],
    "Commerce": [
        ("Which subject do you like the most?", ["Accounts", "Economics", "Business Studies"]),
        ("Do you enjoy analyzing numbers or managing people?🔢", ["Analyzing Numbers", "Managing People"]),
        ("Would you like to work in corporate jobs or start your own business?📇", ["Corporate Jobs", "Own Business"]),
        ("Which exam are you preparing for?", ["CA", "CMA", "Other"]),
        ("What motivates you the most?🤑", ["Money", "Leadership", "Creativity"]),
        ("Do you enjoy leadership, finance, or entrepreneurship more?", ["Leadership", "Finance", "Entrepreneurship"]),
        ("What is your long-term dream?", ["Chartered Accountant", "Business Analyst", "Entrepreneur","Actuary"])
    ],
    "Arts": [
        ("Which subject do you like the most?📘", ["History", "Political Science", "Literature", "Psychology"]),
        ("Do you enjoy creative expression, critical thinking, or social service?📝", ["Creative Expression", "Critical Thinking", "Social Service"]),
        ("Which career attracts you more?", ["Civil Services", "Law", "Journalism", "Teaching"]),
        ("Do you prefer public speaking, writing, or research?🎙", ["Public Speaking", "Writing", "Research"]),
        ("What motivates you the most?", ["Helping Others", "Creativity", "Recognition"]),
        ("Which exam are you preparing for?", ["UPSC", "State Exams", "Other"]),
        ("What is your long-term dream?", ["Civil Servant", "Lawyer", "Journalist", "Teacher","Psychologist"])
    ]
}

CAREER_PATHS_12 = {
    "Science": ["Engineer", "Doctor", "Scientist", "Professor","Astronomer"],
    "Commerce": ["Chartered Accountant", "Business Analyst", "Entrepreneur", "Economist","Actuary"],
    "Arts": ["Civil Servant","Lawyer","Journalist","Teacher","Psychologist"]
}

# ---------------------------- Utilities ----------------------------
def save_to_csv(filename, headers, row):
    file_exists = False
    try:
        with open(filename, "r", encoding="utf-8", newline="") as f:
            file_exists = True
    except FileNotFoundError:
        file_exists = False
    with open(filename, "a", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(headers)
        writer.writerow(row)

# ---------------------------- App ----------------------------
class PathBuddyApp:
    def __init__(self, root):
        self.root = root
        root.title("🌟 Path Buddy – Career Navigator 🌟")
        root.geometry("920x640")
        root.configure(bg="#f0f8ff")

        # UI style
        self.FONT_TITLE = ("Segoe UI", 18, "bold")
        self.FONT_SUB = ("Segoe UI", 13)
        self.FONT_TEXT = ("Segoe UI", 11)
        self.COLOR_PRIMARY = "#4682B4"
        self.COLOR_ACCENT = "#4CAF50"
        self.COLOR_WARN = "#FF9800"

        # user info
        self.user_name = ""
        self.user_age = ""
        self.user_class = None

        # decision variables
        self.var_career = tk.StringVar(value="No")
        self.var_stream = tk.StringVar(value="No")

        # frames
        self.frames = {}
        for name in ("welcome","details","decision","quiz","summary","result"):
            f = tk.Frame(root, bg="#f0f8ff")
            self.frames[name] = f

        # stream quiz state
        self.stream_current_q = 0
        self.stream_answers = [None] * len(QUESTIONS_10)  # stores indices
        self.stream_selected = tk.IntVar(value=-1)

        # career quiz state
        self.career_stage = 0  # 0 = choose stream, 1..N = question index+1
        self.career_stream = None
        self.career_answers = []  # will be list of strings (None allowed)
        self.career_selected = tk.StringVar(value="")

        # build welcome
        self.build_welcome()

    # ---------- frame management ----------
    def show_frame(self, name):
        for f in self.frames.values():
            f.pack_forget()
        self.frames[name].pack(fill="both", expand=True)

    def clear_frame(self, name):
        f = self.frames[name]
        for w in f.winfo_children():
            w.destroy()

    # ---------- Welcome & Details ----------
    def build_welcome(self):
        self.clear_frame("welcome")
        f = self.frames["welcome"]
        tk.Label(f, text="🎉 Welcome to Path Buddy 🎉", font=self.FONT_TITLE, bg="#f0f8ff", fg=self.COLOR_PRIMARY).pack(pady=36)
        tk.Label(f, text="A friendly career & stream guidance tool", font=self.FONT_SUB, bg="#f0f8ff").pack()
        tk.Button(f, text="Get Started ➜", bg=self.COLOR_ACCENT, fg="white", font=self.FONT_SUB, width=18, command=self.show_details).pack(pady=36)
        self.show_frame("welcome")

    def show_details(self):
        self.clear_frame("details")
        f = self.frames["details"]
        tk.Label(f, text="📝 Enter Your Details", font=self.FONT_TITLE, bg="#f0f8ff").pack(pady=16)

        frm = tk.Frame(f, bg="#f0f8ff")
        frm.pack(pady=8)
        tk.Label(frm, text="Name:", font=self.FONT_TEXT, bg="#f0f8ff").grid(row=0, column=0, sticky="e", padx=8, pady=6)
        self.entry_name = tk.Entry(frm, width=36, font=self.FONT_TEXT)
        self.entry_name.grid(row=0, column=1, padx=8, pady=6)

        tk.Label(frm, text="Age:", font=self.FONT_TEXT, bg="#f0f8ff").grid(row=1, column=0, sticky="e", padx=8, pady=6)
        self.entry_age = tk.Entry(frm, width=20, font=self.FONT_TEXT)
        self.entry_age.grid(row=1, column=1, sticky="w", padx=8, pady=6)

        tk.Label(frm, text="Class (10 or 12):", font=self.FONT_TEXT, bg="#f0f8ff").grid(row=2, column=0, sticky="e", padx=8, pady=6)
        self.entry_class = ttk.Combobox(frm, values=["10", "12"], width=10, font=self.FONT_TEXT, state="readonly")
        self.entry_class.grid(row=2, column=1, sticky="w", padx=8, pady=6)

        btn_frame = tk.Frame(f, bg="#f0f8ff")
        btn_frame.pack(pady=18)
        tk.Button(btn_frame, text="Back ◀", command=self.build_welcome).grid(row=0, column=0, padx=8)
        tk.Button(btn_frame, text="Next ➜", bg=self.COLOR_PRIMARY, fg="white", command=self.save_user_details).grid(row=0, column=1, padx=8)
        self.show_frame("details")

    def save_user_details(self):
        name = self.entry_name.get().strip()
        age = self.entry_age.get().strip()
        cls = self.entry_class.get().strip()
        if not name or not age or not cls:
            messagebox.showwarning("Input Missing", "Please fill all fields! ❗")
            return
        try:
            cls_i = int(cls)
        except ValueError:
            messagebox.showerror("Invalid Class", "Class must be 10 or 12")
            return
        if cls_i not in (10,12):
            messagebox.showerror("Unsupported Class", "This app supports Class 10 and 12 only ❌")
            return
        self.user_name = name
        self.user_age = age
        self.user_class = cls_i
        self.show_decision_page()

    # ---------- Decision ----------
    def show_decision_page(self):
        self.clear_frame("decision")
        f = self.frames["decision"]
        tk.Label(f, text=f"Hello {self.user_name}! 👋\nWhere do you need help?", font=self.FONT_TITLE, bg="#f0f8ff").pack(pady=18)

        container = tk.Frame(f, bg="#f0f8ff")
        container.pack(pady=8)
        tk.Label(container, text="1️⃣ Do you have a problem choosing a career?", bg="#f0f8ff", font=self.FONT_TEXT).grid(row=0, column=0, sticky="w", padx=4)
        tk.Radiobutton(container, text="Yes", variable=self.var_career, value="Yes", bg="#f0f8ff").grid(row=0, column=1, padx=8)
        tk.Radiobutton(container, text="No", variable=self.var_career, value="No", bg="#f0f8ff").grid(row=0, column=2, padx=8)

        tk.Label(container, text="2️⃣ Do you have a problem in stream selection?", bg="#f0f8ff", font=self.FONT_TEXT).grid(row=1, column=0, sticky="w", pady=(12,0))
        tk.Radiobutton(container, text="Yes", variable=self.var_stream, value="Yes", bg="#f0f8ff").grid(row=1, column=1)
        tk.Radiobutton(container, text="No", variable=self.var_stream, value="No", bg="#f0f8ff").grid(row=1, column=2)

        btn_frame = tk.Frame(f, bg="#f0f8ff")
        btn_frame.pack(pady=20)
        tk.Button(btn_frame, text="Back ◀", command=self.show_details).grid(row=0, column=0, padx=8)
        tk.Button(btn_frame, text="Proceed ➜", bg=self.COLOR_ACCENT, fg="white", command=self.process_decision).grid(row=0, column=1, padx=8)
        self.show_frame("decision")

    def process_decision(self):
        career_ans = self.var_career.get()
        stream_ans = self.var_stream.get()
        if career_ans == "Yes" and stream_ans == "Yes":
            messagebox.showerror("Selection Error", "❌ Choose only one assistance at a time!")
            return
        if career_ans == "Yes":
            if self.user_class != 12:
                messagebox.showerror("Unsupported", "Career guidance flow is for Class 12 students.")
                return
            self.start_career_quiz()
        elif stream_ans == "Yes":
            if self.user_class != 10:
                messagebox.showerror("Unsupported", "Stream selection flow is for Class 10 students.")
                return
            self.start_stream_quiz()
        else:
            messagebox.showinfo("All Good", "You seem all set! ✅")

    # ---------- Stream quiz (Class 10) ----------
    def start_stream_quiz(self):
        self.stream_current_q = 0
        self.stream_answers = [None] * len(QUESTIONS_10)
        self.stream_selected.set(-1)
        self.build_stream_ui()

    def build_stream_ui(self):
        self.clear_frame("quiz")
        f = self.frames["quiz"]

        total = len(QUESTIONS_10)
        title = tk.Label(f, text=f"Stream Selection Quiz (Class 10)", font=self.FONT_TITLE, bg="#f0f8ff", fg=self.COLOR_PRIMARY)
        title.pack(pady=10)

        # Progress bar + counter
        lbl = tk.Label(f, text=f"Question {self.stream_current_q+1} of {total}", font=self.FONT_SUB, bg="#f0f8ff")
        lbl.pack()
        progress = ttk.Progressbar(f, length=520, mode='determinate', maximum=total)
        progress['value'] = self.stream_current_q + 1
        progress.pack(pady=(6,12))

        # Question
        tk.Label(f, text=QUESTIONS_10[self.stream_current_q], font=self.FONT_SUB, bg="#f0f8ff", wraplength=820, justify="left").pack(pady=6)
        # preselect if previously answered
        prev = self.stream_answers[self.stream_current_q]
        self.stream_selected.set(prev if (prev is not None) else -1)

        opts_frame = tk.Frame(f, bg="#f0f8ff")
        opts_frame.pack(pady=6)
        for i, (opt_text, _) in enumerate(OPTIONS_10[self.stream_current_q]):
            tk.Radiobutton(opts_frame, text=opt_text, variable=self.stream_selected, value=i, bg="#f0f8ff", font=self.FONT_TEXT).pack(anchor="w", padx=40, pady=2)

        nav = tk.Frame(f, bg="#f0f8ff")
        nav.pack(pady=12)
        if self.stream_current_q > 0:
            tk.Button(nav, text="◀ Previous", command=self.stream_prev).grid(row=0, column=0, padx=8)
        tk.Button(nav, text="Next ▶", bg=self.COLOR_ACCENT, fg="white", command=self.stream_next).grid(row=0, column=1, padx=8)
        tk.Button(nav, text="Summary 📋", bg=self.COLOR_PRIMARY, fg="white", command=lambda: self.build_summary(mode="stream")).grid(row=0, column=2, padx=8)

        self.show_frame("quiz")

    def stream_prev(self):
        sel = self.stream_selected.get()
        if sel != -1:
            self.stream_answers[self.stream_current_q] = sel
        if self.stream_current_q > 0:
            self.stream_current_q -= 1
        self.build_stream_ui()

    def stream_next(self):
        sel = self.stream_selected.get()
        if sel == -1:
            messagebox.showwarning("No Selection", "Please select an option!")
            return
        self.stream_answers[self.stream_current_q] = sel
        if self.stream_current_q < len(QUESTIONS_10) - 1:
            self.stream_current_q += 1
            self.build_stream_ui()
        else:
            self.build_summary(mode="stream")

    # ---------- Career quiz (Class 12) ----------
    def start_career_quiz(self):
        self.career_stage = 0
        self.career_stream = None
        self.career_answers = []
        self.career_selected.set("")
        self.build_career_ui()

    def build_career_ui(self):
        self.clear_frame("quiz")
        f = self.frames["quiz"]

        if self.career_stage == 0:
            tk.Label(f, text="Choose Your Stream for Career Guidance", font=self.FONT_TITLE, bg="#f0f8ff", fg=self.COLOR_PRIMARY).pack(pady=12)
            tk.Label(f, text="Select stream:", font=self.FONT_SUB, bg="#f0f8ff").pack(pady=6)
            self.career_stream_var = tk.StringVar(value="--unselected--")
            if self.career_stream:
                self.career_stream_var.set(self.career_stream)
            opts_frame = tk.Frame(f, bg="#f0f8ff")
            opts_frame.pack(pady=6)
            for s in STREAMS:
                tk.Radiobutton(opts_frame, text=s, variable=self.career_stream_var, value=s, bg="#f0f8ff", font=self.FONT_TEXT).pack(anchor="w", padx=40, pady=2)

            nav = tk.Frame(f, bg="#f0f8ff")
            nav.pack(pady=12)
            tk.Button(nav, text="Back ◀", command=lambda: self.show_frame("decision")).grid(row=0, column=0, padx=6)
            tk.Button(nav, text="Next ▶", bg=self.COLOR_ACCENT, fg="white", command=self.save_stream_choice).grid(row=0, column=1, padx=6)
        else:
            #  === CAREER QUIZ QUESTION STAGE (self.career_stage > 0) ===
            questions = CAREER_QUESTIONS_12[self.career_stream]
            total = len(questions)
            q_index = self.career_stage - 1

            tk.Label(f, text=f"{self.career_stream} — Career Quiz", font=self.FONT_TITLE, bg="#f0f8ff", fg=self.COLOR_PRIMARY).pack(pady=10)
            lbl = tk.Label(f, text=f"Question {self.career_stage} of {total}", font=self.FONT_SUB, bg="#f0f8ff")
            lbl.pack()
            progress = ttk.Progressbar(f, length=520, mode='determinate', maximum=total)
            progress['value'] = self.career_stage
            progress.pack(pady=(6,12))

            q, opts = questions[q_index]
            tk.Label(f, text=q, font=self.FONT_SUB, bg="#f0f8ff", wraplength=820, justify="left").pack(pady=6)

            # ensure career_answers initialized
            if len(self.career_answers) < total:
                self.career_answers = [None] * total

            # preselect if present
            prev = self.career_answers[q_index]
            placeholder = "--unanswered--"
            self.career_selected.set(prev if prev is not None else placeholder)
            #self.career_selected.set(prev if prev is not None else placeholder)

            opts_frame = tk.Frame(f, bg="#f0f8ff")
            opts_frame.pack(pady=6)
            for opt in opts:
                tk.Radiobutton(opts_frame, text=opt, variable=self.career_selected, value=opt, bg="#f0f8ff", font=self.FONT_TEXT).pack(anchor="w", padx=40, pady=2)

            nav = tk.Frame(f, bg="#f0f8ff")
            nav.pack(pady=12)
            tk.Button(nav, text="◀ Previous", command=self.career_prev).grid(row=0, column=0, padx=6)
            tk.Button(nav, text="Next ▶", bg=self.COLOR_ACCENT, fg="white", command=self.career_next).grid(row=0, column=1, padx=6)
            tk.Button(nav, text="Summary 📋", bg=self.COLOR_PRIMARY, fg="white", command=lambda: self.build_summary(mode="career")).grid(row=0, column=2, padx=6)

        self.show_frame("quiz")

    def save_stream_choice(self):
        choice = self.career_stream_var.get()
        if not choice:
            messagebox.showwarning("No Selection", "Select a stream!")
            return
        self.career_stream = choice
        total = len(CAREER_QUESTIONS_12[self.career_stream])
        self.career_answers = [None] * total
        self.career_stage = 1
        # ensure preselected later shows properly
        self.build_career_ui()

    def career_prev(self):
        # save current selection before moving back
        if self.career_stage > 0:
            idx = self.career_stage - 1
            sel = self.career_selected.get()
            if sel:
                self.career_answers[idx] = sel
        if self.career_stage == 1:
            # go back to stream selection
            self.career_stage = 0
        else:
            self.career_stage -= 1
        self.build_career_ui()

    def career_next(self):
        sel = self.career_selected.get()
        if sel == "--unanswered--":
             messagebox.showwarning("No Selection", "Select an option!")
             return
        
        idx = self.career_stage - 1
        self.career_answers[idx] = sel
        total = len(CAREER_QUESTIONS_12[self.career_stream])
        if self.career_stage < total:
            self.career_stage += 1
            self.build_career_ui()
        else:
            self.build_summary(mode="career")

    # ---------- Summary ----------
    def build_summary(self, mode="stream"):
        self.clear_frame("summary")
        f = self.frames["summary"]

        tk.Label(f, text=f"🌟 Summary — {self.user_name}", font=self.FONT_TITLE, bg="#f0f8ff", fg=self.COLOR_PRIMARY).pack(pady=12)

        # scrollable area
        canvas = tk.Canvas(f, bg="#f0f8ff", highlightthickness=0)
        scrollbar = ttk.Scrollbar(f, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg='#f0f8ff')
        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0,0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set, width=860, height=380)
        canvas.pack(side="left", fill="both", expand=True, pady=6)
        scrollbar.pack(side="right", fill="y")

        if mode == "stream":
            tk.Label(scroll_frame, text="📚 Stream Selection Quiz (Class 10)", font=self.FONT_SUB, bg="#f0f8ff").pack(anchor="w", padx=12, pady=6)
            for i, q in enumerate(QUESTIONS_10):
                ans_idx = self.stream_answers[i]
                ans_text = OPTIONS_10[i][ans_idx][0] if ans_idx is not None else "(No answer)"
                row = tk.Frame(scroll_frame, bg="#f0f8ff")
                row.pack(fill="x", padx=10, pady=6)
                tk.Label(row, text=f"{i+1}. {q}", bg="#f0f8ff", wraplength=760, justify="left").pack(anchor="w")
                bottom = tk.Frame(row, bg="#f0f8ff")
                bottom.pack(fill="x")
                tk.Label(bottom, text=f"Answer: {ans_text}", bg="#f0f8ff", fg="green").pack(side="left", padx=(8,0))
                tk.Button(bottom, text="Edit", command=lambda idx=i: self.edit_stream_answer(idx)).pack(side="right", padx=6)
        else:
            tk.Label(scroll_frame, text=f"🎓 Career Quiz — {self.career_stream}", font=self.FONT_SUB, bg="#f0f8ff").pack(anchor="w", padx=12, pady=6)
            questions = CAREER_QUESTIONS_12[self.career_stream]
            for i, (q, opts) in enumerate(questions):
                ans_text = self.career_answers[i] if i < len(self.career_answers) and self.career_answers[i] is not None else "(No answer)"
                row = tk.Frame(scroll_frame, bg="#f0f8ff")
                row.pack(fill="x", padx=10, pady=6)
                tk.Label(row, text=f"{i+1}. {q}", bg="#f0f8ff", wraplength=760, justify="left").pack(anchor="w")
                bottom = tk.Frame(row, bg="#f0f8ff")
                bottom.pack(fill="x")
                tk.Label(bottom, text=f"Answer: {ans_text}", bg="#f0f8ff", fg="green").pack(side="left", padx=(8,0))
                tk.Button(bottom, text="Edit", command=lambda idx=i: self.edit_career_answer(idx)).pack(side="right", padx=6)

        btn_frame = tk.Frame(f, bg="#f0f8ff")
        btn_frame.pack(pady=12)
        tk.Button(btn_frame, text="◀ Back to Questions", bg="#f0f8ff", command=lambda: self.back_to_questions(mode)).grid(row=0, column=0, padx=8)
        tk.Button(btn_frame, text="Show Result 📊", bg=self.COLOR_ACCENT, fg="white", command=lambda: self.show_final_result(mode)).grid(row=0, column=1, padx=8)
        tk.Button(btn_frame, text="Restart 🏁", bg=self.COLOR_PRIMARY, fg="white", command=self.restart).grid(row=0, column=2, padx=8)

        self.show_frame("summary")

    def edit_stream_answer(self, index):
        self.stream_current_q = index
        prev = self.stream_answers[index]
        self.stream_selected.set(prev if prev is not None else -1)
        self.build_stream_ui()

    def edit_career_answer(self, index):
        # set stage and preselect
        self.career_stage = index + 1
        if len(self.career_answers) <= index:
            # ensure sized
            total = len(CAREER_QUESTIONS_12[self.career_stream])
            self.career_answers = [None] * total
        prev = self.career_answers[index]
        self.career_selected.set(prev if prev is not None else "")
        self.build_career_ui()

    def back_to_questions(self, mode):
        if mode == "stream":
            # jump to first unanswered or first question
            try:
                first_unanswered = next(i for i, a in enumerate(self.stream_answers) if a is None)
            except StopIteration:
                first_unanswered = 0
            self.stream_current_q = first_unanswered
            self.build_stream_ui()
        else:
            if self.career_stream is None:
                self.career_stage = 0
                self.build_career_ui()
                return
            try:
                first_unanswered = next(i for i, a in enumerate(self.career_answers) if a is None)
                self.career_stage = first_unanswered + 1
            except StopIteration:
                self.career_stage = 1
            self.build_career_ui()

    # ---------- Final results ----------
    def show_final_result(self, mode):
        if mode == "stream":
            # compute scores
            scores = [0,0,0]
            for q_i, ans_idx in enumerate(self.stream_answers):
                if ans_idx is None:
                    continue
                score_tuple = OPTIONS_10[q_i][ans_idx][1]
                for i, s in enumerate(score_tuple):
                    scores[i] += s
            max_idx = scores.index(max(scores))
            recommendation = STREAMS[max_idx]

            save_to_csv(
                "stream_results.csv",
                ["Name", "Age", "Class", "Answers", "Scores", "Recommendation"],
                [self.user_name, self.user_age, self.user_class,
                 "; ".join([OPTIONS_10[i][a][0] if a is not None else "(NA)" for i,a in enumerate(self.stream_answers)]),
                 str(scores), recommendation]
            )

            self.clear_frame("result")
            f = self.frames["result"]
            tk.Label(f, text=f"🎯 Recommended Stream: {recommendation}", font=self.FONT_TITLE, bg="#f0f8ff", fg="green").pack(pady=12)
            tk.Label(f, text="Your Answers:", font=self.FONT_SUB, bg="#f0f8ff").pack(pady=6)
            for i, ans_idx in enumerate(self.stream_answers, 1):
                ans_text = OPTIONS_10[i-1][ans_idx][0] if ans_idx is not None else "(No answer)"
                tk.Label(f, text=f"Q{i}: {ans_text}", bg="#f0f8ff").pack(anchor="w", padx=20)
            tk.Button(f, text="Restart 🏁", bg=self.COLOR_PRIMARY, fg="white", command=self.restart).pack(pady=12)
            self.show_frame("result")

            # graph
            plt.figure(figsize=(6,4))
            plt.bar(STREAMS, scores, color=["#4caf50","#2196f3","#ff9800"])
            plt.title(f"{self.user_name}'s Stream Scores")
            plt.ylabel("Score")
            plt.show()

        else:
            careers = CAREER_PATHS_12[self.career_stream]
            career_count = {c: 0 for c in careers}
            for ans in self.career_answers:
                if not ans:
                    continue
                for c in careers:
                    if c.lower() in ans.lower():
                        career_count[c] += 1

            top_career = max(career_count, key=career_count.get)

            save_to_csv(
                "career_results.csv",
                ["Name", "Age", "Class", "Stream", "Answers", "Top Career"],
                [self.user_name, self.user_age, self.user_class,
                 self.career_stream, "; ".join([a if a is not None else "(NA)" for a in self.career_answers]), top_career]
            )

            self.clear_frame("result")
            f = self.frames["result"]
            tk.Label(f, text=f"🎯 Recommended Careers in {self.career_stream}:", font=self.FONT_TITLE, bg="#f0f8ff", fg=self.COLOR_PRIMARY).pack(pady=12)
            for c, v in career_count.items():
                tk.Label(f, text=f"{c}: {v} votes", bg="#f0f8ff").pack(anchor="w", padx=20)
            tk.Label(f, text=f"\n✅ Suggested Career Path: {top_career}", font=self.FONT_SUB, fg="green", bg="#f0f8ff").pack(pady=12)
            tk.Button(f, text="Restart 🏁", bg=self.COLOR_PRIMARY, fg="white", command=self.restart).pack(pady=12)
            self.show_frame("result")

            # graph
            plt.figure(figsize=(6,4))
            plt.bar(list(career_count.keys()), list(career_count.values()), color="#4caf50")
            plt.title(f"{self.user_name}'s Career Choices in {self.career_stream}")
            plt.ylabel("Count")
            plt.xticks(rotation=20)
            plt.show()

    # ---------- restart ----------
    def restart(self):
        # clear
        self.user_name = ""
        self.user_age = ""
        self.user_class = None
        self.var_career.set("No")
        self.var_stream.set("No")
        self.stream_current_q = 0
        self.stream_answers = [None] * len(QUESTIONS_10)
        self.stream_selected.set(-1)
        self.career_stage = 0
        self.career_stream = None
        self.career_answers = []
        self.career_selected.set("")
        # clear entry boxes if present
        try:
            self.entry_name.delete(0, tk.END)
            self.entry_age.delete(0, tk.END)
            self.entry_class.set("")
        except Exception:
            pass
        self.build_welcome()

# ---------------------------- Run ----------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = PathBuddyApp(root)
    root.mainloop()
