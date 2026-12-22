import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

import main as core


# Simple color palette
C = {
    "bg": "#F0F4F8",
    
    "sidebar": "#1B2A3B",
    "topbar": "#162030",
    "white": "#FFFFFF",
    "p1_bg": "#FDEDEC",
    "p1_border": "#E74C3C",
    "p1_text": "#922B21",
    "p1_btn": "#C0392B",
    "p2_bg": "#FEF9E7",
    "p2_border": "#F39C12",
    "p2_text": "#7D6608",
    "p2_btn": "#D68910",
    "blue": "#2980B9",
    "teal": "#117A65",
    "green": "#1A7A4A",
    "green_bg": "#EAFAF1",
    "muted": "#7F8C8D",
    "border": "#D5D8DC",
    "edge": "#AEB6BF",
}


class ERApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ER Management System GUI")
        self.geometry("1100x700")
        self.minsize(900, 600)
        self.configure(bg=C["bg"])
        self._build_ui()
        self._tick()
        self.refresh()

    def _build_ui(self):
        self._build_topbar()

        body = tk.Frame(self, bg=C["bg"])
        body.pack(fill="both", expand=True)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        self._build_sidebar(body)
        self._build_right(body)

    def _build_topbar(self):
        bar = tk.Frame(self, bg=C["topbar"], height=52)
        bar.pack(fill="x")
        bar.pack_propagate(False)

        tk.Label(
            bar,
            text="ER Management System",
            bg=C["topbar"],
            fg="white",
            font=("Helvetica", 13, "bold"),
        ).place(x=20, y=8)
        tk.Label(
            bar,
            text="Heap Tree + Queue View",
            bg=C["topbar"],
            fg="#8899A6",
            font=("Helvetica", 9),
        ).place(x=20, y=30)

        self.lbl_p1 = self._pill(bar, "P1: 0", C["p1_btn"])
        self.lbl_p1.place(relx=1.0, x=-260, y=14)
        self.lbl_p2 = self._pill(bar, "P2: 0", C["p2_btn"])
        self.lbl_p2.place(relx=1.0, x=-180, y=14)
        self.lbl_clock = tk.Label(bar, bg=C["topbar"], fg="#8899A6", font=("Helvetica", 10))
        self.lbl_clock.place(relx=1.0, x=-90, y=17)

    def _pill(self, parent, text, color):
        return tk.Label(
            parent,
            text=text,
            bg=color,
            fg="white",
            font=("Helvetica", 9, "bold"),
            padx=10,
            pady=4,
        )

    def _build_sidebar(self, parent):
        sb = tk.Frame(parent, bg=C["sidebar"], width=220)
        sb.grid(row=0, column=0, sticky="ns")
        sb.pack_propagate(False)

        self._sb_section(sb, "ACTIONS")
        self._sb_btn(sb, "+ Admit Patient", C["blue"], self._open_admit)
        self._sb_btn(sb, "Treat Next", C["p1_btn"], self._treat_next)
        self._sb_btn(sb, "Peek Next", C["teal"], self._peek_next)

        self._sb_section(sb, "OTHER")
        self._sb_btn(sb, "Run Test Cases", "#4A5568", self._run_tests)
        self._sb_btn(sb, "View History", "#4A5568", self._view_history)
        self._sb_btn(sb, "Reset In-Memory Queue", "#4A5568", self._reset)

    def _sb_section(self, parent, text):
        tk.Label(
            parent,
            text=text,
            bg=C["sidebar"],
            fg="#8899A6",
            font=("Helvetica", 8, "bold"),
            anchor="w",
        ).pack(fill="x", padx=12, pady=(12, 2))

    def _sb_btn(self, parent, text, color, cmd):
        tk.Button(
            parent,
            text=text,
            bg=color,
            fg="white",
            font=("Helvetica", 10, "bold"),
            relief="flat",
            cursor="hand2",
            activebackground=color,
            activeforeground="white",
            command=cmd,
            pady=7,
        ).pack(fill="x", padx=10, pady=2)

    def _build_right(self, parent):
        right = tk.Frame(parent, bg=C["bg"])
        right.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        right.rowconfigure(0, weight=3)
        right.rowconfigure(1, weight=2)
        right.columnconfigure(0, weight=1)

        tree_panel = tk.Frame(right, bg=C["white"], highlightbackground=C["border"], highlightthickness=1)
        tree_panel.grid(row=0, column=0, sticky="nsew", pady=(0, 8))
        tree_panel.rowconfigure(1, weight=1)
        tree_panel.columnconfigure(0, weight=1)

        tk.Label(
            tree_panel,
            text="Heap Tree (storage layout)",
            bg=C["white"],
            fg="#1B2A3B",
            font=("Helvetica", 11, "bold"),
        ).grid(row=0, column=0, sticky="w", padx=12, pady=8)

        self.canvas = tk.Canvas(tree_panel, bg=C["bg"], highlightthickness=0)
        self.canvas.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))
        self.canvas.bind("<Configure>", lambda _e: self._draw_tree())

        q_panel = tk.Frame(right, bg=C["white"], highlightbackground=C["border"], highlightthickness=1)
        q_panel.grid(row=1, column=0, sticky="nsew")
        q_panel.rowconfigure(1, weight=1)
        q_panel.columnconfigure(0, weight=1)

        tk.Label(
            q_panel,
            text="Serving Order (priority order view)",
            bg=C["white"],
            fg="#1B2A3B",
            font=("Helvetica", 10, "bold"),
        ).grid(row=0, column=0, sticky="w", padx=12, pady=(8, 4))

        cols = ("#", "Name", "Priority", "Condition", "Arrival", "Status")
        self.table = ttk.Treeview(q_panel, columns=cols, show="headings", height=7)
        for col, width in zip(cols, (40, 170, 70, 190, 70, 90)):
            self.table.heading(col, text=col)
            self.table.column(col, width=width, anchor="center" if col == "#" else "w")
        self.table.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))
        self.table.tag_configure("p1", background=C["p1_bg"], foreground=C["p1_text"])
        self.table.tag_configure("p2", background=C["p2_bg"], foreground=C["p2_text"])

    def _draw_tree(self):
        c = self.canvas
        c.delete("all")
        w = c.winfo_width()
        h = c.winfo_height()

        if w < 20 or h < 20:
            return
        if not core.heap:
            c.create_text(w // 2, h // 2, text="Queue is empty", fill=C["muted"], font=("Helvetica", 12))
            return

        n = len(core.heap)
        positions = {}

        levels = []
        idx = 0
        level = 0
        while idx < n:
            count = min(2 ** level, n - idx)
            levels.append(list(range(idx, idx + count)))
            idx += count
            level += 1

        total_levels = len(levels)
        v_gap = min(90, (h - 40) / max(total_levels, 1))
        node_w, node_h = 120, 46

        for lvl, nodes in enumerate(levels):
            y = 30 + lvl * v_gap
            count = len(nodes)
            total_w = count * node_w + (count - 1) * 20
            start_x = (w - total_w) / 2
            for j, ni in enumerate(nodes):
                x = start_x + j * (node_w + 20) + node_w / 2
                positions[ni] = (x, y)

        for i in range(n):
            li, ri = 2 * i + 1, 2 * i + 2
            x1, y1 = positions[i]
            if li < n:
                x2, y2 = positions[li]
                c.create_line(x1, y1 + node_h, x2, y2, fill=C["edge"], width=1.5)
            if ri < n:
                x2, y2 = positions[ri]
                c.create_line(x1, y1 + node_h, x2, y2, fill=C["edge"], width=1.5)

        for i in range(n):
            x, y = positions[i]
            _pint, arr, pid = core.heap[i]
            p = core.patients[pid]
            pri = p["priority"]
            is_root = i == 0

            if is_root:
                bg, bd, fg = C["p1_btn"], C["p1_btn"], "white"
            elif pri == "P1":
                bg, bd, fg = C["p1_bg"], C["p1_border"], C["p1_text"]
            else:
                bg, bd, fg = C["p2_bg"], C["p2_border"], C["p2_text"]

            c.create_rectangle(x - node_w // 2, y, x + node_w // 2, y + node_h, fill=bg, outline=bd, width=2 if is_root else 1.2)
            c.create_text(x, y + 14, text=p["name"][:14], fill=fg, font=("Helvetica", 9, "bold"))
            c.create_text(x, y + 30, text=f"{pri}  arr#{arr}", fill=fg, font=("Helvetica", 8))

    def _refresh_table(self):
        for row in self.table.get_children():
            self.table.delete(row)

        temp = list(core.heap)
        rank = 1
        while temp:
            best = 0
            for i in range(len(temp)):
                if core.has_higher_priority(temp[i], temp[best]):
                    best = i
            item = temp.pop(best)
            pid = item[2]
            p = core.patients[pid]
            tag = "p1" if p["priority"] == "P1" else "p2"
            self.table.insert(
                "",
                "end",
                values=(rank, p["name"], p["priority"], p["condition"], f"arr#{p['arrival']}", p["status"]),
                tags=(tag,),
            )
            rank += 1

    def _refresh_stats(self):
        p1 = sum(1 for _a, _b, pid in core.heap if core.patients[pid]["priority"] == "P1")
        p2 = sum(1 for _a, _b, pid in core.heap if core.patients[pid]["priority"] == "P2")
        self.lbl_p1.config(text=f"P1: {p1}")
        self.lbl_p2.config(text=f"P2: {p2}")

    def refresh(self):
        self._draw_tree()
        self._refresh_table()
        self._refresh_stats()

    def _tick(self):
        self.lbl_clock.config(text=datetime.now().strftime("%H:%M:%S"))
        self.after(1000, self._tick)

    def _open_admit(self):
        win = tk.Toplevel(self)
        win.title("Admit Patient")
        win.geometry("420x360")
        win.configure(bg=C["white"])
        win.resizable(False, False)
        win.grab_set()

        tk.Label(win, text="Admit New Patient", bg=C["white"], fg=C["topbar"], font=("Helvetica", 13, "bold")).pack(pady=(16, 6))

        tk.Label(win, text="Patient Name", bg=C["white"], fg=C["muted"], font=("Helvetica", 9)).pack(anchor="w", padx=24)
        name_var = tk.StringVar()
        tk.Entry(win, textvariable=name_var, font=("Helvetica", 11), relief="solid", bd=1).pack(fill="x", padx=24, pady=(4, 10))

        tk.Label(win, text="Select Condition", bg=C["white"], fg=C["muted"], font=("Helvetica", 9)).pack(anchor="w", padx=24)
        lb = tk.Listbox(win, height=10, relief="solid", bd=1, exportselection=False, font=("Helvetica", 10))
        lb.pack(fill="both", expand=True, padx=24, pady=(4, 10))

        for cond, pri in core.CONDITION_OPTIONS:
            lb.insert("end", f"{cond} ({pri})")
        lb.select_set(0)

        def do_admit():
            name = name_var.get().strip()
            if not name:
                messagebox.showerror("Error", "Please enter patient name.", parent=win)
                return
            sel = lb.curselection()
            if not sel:
                messagebox.showerror("Error", "Please select a condition.", parent=win)
                return
            cond, pri = core.CONDITION_OPTIONS[sel[0]]
            core.insert_patient(name, cond, pri)
            self.refresh()
            win.destroy()
            self._flash(f"Admitted: {name} | {pri} | {cond}")

        tk.Button(win, text="Admit Patient", bg=C["blue"], fg="white", font=("Helvetica", 11, "bold"), relief="flat", command=do_admit).pack(fill="x", padx=24, pady=10)

    def _treat_next(self):
        pid = core.peek_patient()
        if pid is None:
            messagebox.showinfo("Empty", "No patients in queue.")
            return
        p = core.patients[pid]
        if not messagebox.askyesno("Treat Patient", f"Treat next patient?\n\nName: {p['name']}\nPriority: {p['priority']}\nCondition: {p['condition']}"):
            return
        core.remove_patient()
        self.refresh()
        self._flash(f"Treated: {p['name']} | {p['priority']} | {p['condition']}")

    def _peek_next(self):
        pid = core.peek_patient()
        if pid is None:
            messagebox.showinfo("Empty", "No patients in queue.")
            return
        p = core.patients[pid]
        messagebox.showinfo(
            "Next Patient",
            f"Name: {p['name']}\nPriority: {p['priority']}\nCondition: {p['condition']}\nArrival: #{p['arrival']}\nStatus: {p['status']}",
        )

    def _view_history(self):
        win = tk.Toplevel(self)
        win.title("History Log")
        win.geometry("700x430")
        win.configure(bg=C["white"])

        tk.Label(win, text="History (history.txt)", bg=C["white"], fg=C["topbar"], font=("Helvetica", 12, "bold")).pack(anchor="w", padx=14, pady=(10, 4))

        frame = tk.Frame(win, bg=C["white"])
        frame.pack(fill="both", expand=True, padx=12, pady=8)
        sb = tk.Scrollbar(frame)
        sb.pack(side="right", fill="y")
        txt = tk.Text(frame, yscrollcommand=sb.set, font=("Courier", 9), relief="solid", bd=1, wrap="none")
        sb.config(command=txt.yview)
        txt.pack(fill="both", expand=True)

        try:
            with open(core.HISTORY_FILE, "r", encoding="utf-8") as f:
                content = f.read()
        except FileNotFoundError:
            content = "(No history yet)"
        txt.insert("1.0", content)
        txt.config(state="disabled")

    def _run_tests(self):
        core.reset_system()
        sample = [
            ("Ali Khan", "General Weakness", "P2"),
            ("Sara Ahmed", "Unconscious", "P1"),
            ("Usman Tariq", "Minor Cut", "P2"),
            ("Fatima Noor", "Major Burn", "P1"),
        ]
        for name, cond, pri in sample:
            core.insert_patient(name, cond, pri)
        self.refresh()
        messagebox.showinfo("Test Cases", "Inserted 4 demo patients.")

    def _reset(self):
        if messagebox.askyesno("Reset", "Clear in-memory queue and patients?\n(history.txt remains unchanged)"):
            core.reset_system()
            self.refresh()
            self._flash("System reset.")

    def _flash(self, msg):
        if hasattr(self, "_flash_lbl"):
            self._flash_lbl.destroy()
        lbl = tk.Label(self, text=f"  {msg}  ", bg=C["green_bg"], fg=C["green"], font=("Helvetica", 9, "bold"))
        lbl.place(relx=0.5, rely=1.0, anchor="s", y=-6)
        self._flash_lbl = lbl
        self.after(2800, lbl.destroy)


if __name__ == "__main__":
    app = ERApp()
    app.mainloop()
