import tkinter as tk
from tkinter import ttk, messagebox


COLORS = [
    "#9B8AFB",
    "#F0A35E",
    "#55CBA5",
    "#D68BE8",
    "#F07891",
    "#65C6D8",
    "#E6C66B"
]


def prepare_processes(processes):
    return [
        {
            "pid": p["pid"],
            "at": p["at"],
            "bt": p["bt"],
            "remaining": p["bt"],
            "order": i,
            "first_start": None,
            "ct": None
        }
        for i, p in enumerate(processes)
    ]


def compress_timeline(events):
    result = []

    for pid, start, end in events:
        if end <= start:
            continue

        if result and result[-1][0] == pid and result[-1][2] == start:
            result[-1] = (pid, result[-1][1], end)
        else:
            result.append((pid, start, end))

    return result


def calculate_metrics(processes):
    rows = []

    for p in sorted(processes, key=lambda x: x["order"]):
        tat = p["ct"] - p["at"]
        wt = tat - p["bt"]
        rt = p["first_start"] - p["at"]

        rows.append({
            "pid": p["pid"],
            "at": p["at"],
            "bt": p["bt"],
            "ct": p["ct"],
            "tat": tat,
            "wt": wt,
            "rt": rt
        })

    count = len(rows)

    averages = {
        key: sum(row[key] for row in rows) / count
        for key in ("ct", "tat", "wt", "rt")
    }

    return rows, averages


def run_fcfs(source):
    ps = prepare_processes(source)
    ordered = sorted(ps, key=lambda p: (p["at"], p["order"]))

    time = 0
    events = []

    for p in ordered:
        if time < p["at"]:
            events.append(("IDLE", time, p["at"]))
            time = p["at"]

        p["first_start"] = time
        start = time
        time += p["bt"]
        p["ct"] = time

        events.append((p["pid"], start, time))

    rows, averages = calculate_metrics(ps)

    return {
        "timeline": compress_timeline(events),
        "rows": rows,
        "averages": averages,
        "trace": []
    }


def run_sjf(source):
    ps = prepare_processes(source)

    time = 0
    completed = 0
    events = []
    total = len(ps)

    while completed < total:
        ready = [
            p for p in ps
            if p["ct"] is None and p["at"] <= time
        ]

        if not ready:
            next_at = min(
                p["at"] for p in ps if p["ct"] is None
            )

            events.append(("IDLE", time, next_at))
            time = next_at
            continue

        p = min(
            ready,
            key=lambda x: (x["bt"], x["at"], x["order"])
        )

        p["first_start"] = time
        start = time
        time += p["bt"]
        p["ct"] = time

        events.append((p["pid"], start, time))
        completed += 1

    rows, averages = calculate_metrics(ps)

    return {
        "timeline": compress_timeline(events),
        "rows": rows,
        "averages": averages,
        "trace": []
    }


def run_srtf(source):
    ps = prepare_processes(source)

    time = 0
    completed = 0
    events = []
    total = len(ps)

    while completed < total:
        ready = [
            p for p in ps
            if p["at"] <= time and p["remaining"] > 0
        ]

        if not ready:
            next_at = min(
                p["at"] for p in ps if p["remaining"] > 0
            )

            events.append(("IDLE", time, next_at))
            time = next_at
            continue

        p = min(
            ready,
            key=lambda x: (
                x["remaining"],
                x["at"],
                x["order"]
            )
        )

        if p["first_start"] is None:
            p["first_start"] = time

        start = time
        p["remaining"] -= 1
        time += 1

        events.append((p["pid"], start, time))

        if p["remaining"] == 0:
            p["ct"] = time
            completed += 1

    rows, averages = calculate_metrics(ps)

    return {
        "timeline": compress_timeline(events),
        "rows": rows,
        "averages": averages,
        "trace": []
    }


def run_round_robin(source, quantum):
    ps = prepare_processes(source)

    ordered = sorted(
        ps,
        key=lambda p: (p["at"], p["order"])
    )

    ready = []
    events = []
    trace = []

    time = 0
    next_index = 0
    completed = 0

    while completed < len(ps):

        if (
            not ready
            and next_index < len(ordered)
            and time < ordered[next_index]["at"]
        ):
            next_at = ordered[next_index]["at"]
            events.append(("IDLE", time, next_at))
            time = next_at

        while (
            next_index < len(ordered)
            and ordered[next_index]["at"] <= time
        ):
            ready.append(ordered[next_index])
            next_index += 1

        if not ready:
            continue

        p = ready.pop(0)

        if p["first_start"] is None:
            p["first_start"] = time

        start = time
        run_for = min(quantum, p["remaining"])

        p["remaining"] -= run_for
        time += run_for

        events.append((p["pid"], start, time))

        while (
            next_index < len(ordered)
            and ordered[next_index]["at"] <= time
        ):
            ready.append(ordered[next_index])
            next_index += 1

        trace.append({
            "pid": p["pid"],
            "start": start,
            "end": time,
            "ran": run_for,
            "remaining": p["remaining"]
        })

        if p["remaining"] == 0:
            p["ct"] = time
            completed += 1
        else:
            ready.append(p)

    rows, averages = calculate_metrics(ps)

    return {
        "timeline": compress_timeline(events),
        "rows": rows,
        "averages": averages,
        "trace": trace
    }


class SchedulingApp(tk.Tk):

    def __init__(self):
        super().__init__()

        self.title("CPU Scheduling Simulator")
        self.geometry("1050x720")
        self.minsize(900, 620)

        self.processes = []
        self.results = {}
        self.counter = 1

        self.quantum_var = tk.StringVar(value="3")
        self.pid_var = tk.StringVar(value="P1")
        self.at_var = tk.StringVar(value="0")
        self.bt_var = tk.StringVar(value="5")

        self.bg = "#11121C"
        self.panel = "#1B1C2A"
        self.panel2 = "#222334"
        self.text = "#E4E2F0"
        self.muted = "#A4A3B8"
        self.accent = "#B8A7FF"
        self.border = "#303143"

        self.configure(bg=self.bg)

        self._setup_dark_theme()
        self._build_ui()

    def _setup_dark_theme(self):
        style = ttk.Style()

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            ".",
            background=self.bg,
            foreground=self.text,
            font=("Segoe UI", 9)
        )

        style.configure(
            "TFrame",
            background=self.bg
        )

        style.configure(
            "TLabel",
            background=self.bg,
            foreground=self.text
        )

        style.configure(
            "TLabelframe",
            background=self.bg,
            foreground=self.text,
            bordercolor=self.border,
            relief="flat",
            borderwidth=1
        )

        style.configure(
            "TLabelframe.Label",
            background=self.bg,
            foreground=self.accent,
            font=("Segoe UI", 9, "bold")
        )

        style.configure(
            "TEntry",
            fieldbackground=self.panel2,
            foreground=self.text,
            insertcolor=self.text,
            bordercolor=self.border,
            lightcolor=self.border,
            darkcolor=self.border,
            padding=6
        )

        style.map(
            "TEntry",
            bordercolor=[("focus", self.accent)],
            lightcolor=[("focus", self.accent)],
            darkcolor=[("focus", self.accent)]
        )

        style.configure(
            "TButton",
            background=self.panel2,
            foreground=self.text,
            bordercolor=self.border,
            padding=(10, 6),
            relief="flat"
        )

        style.map(
            "TButton",
            background=[
                ("active", "#34354B"),
                ("pressed", "#292A3C")
            ],
            foreground=[
                ("active", "#FFFFFF")
            ],
            bordercolor=[
                ("active", self.border)
            ]
        )

        style.configure(
            "Accent.TButton",
            background="#7465C7",
            foreground="#FFFFFF",
            bordercolor="#7465C7",
            padding=(12, 7),
            font=("Segoe UI", 9, "bold")
        )

        style.map(
            "Accent.TButton",
            background=[
                ("active", "#8878DE"),
                ("pressed", "#6658B8")
            ],
            foreground=[
                ("active", "#FFFFFF")
            ]
        )

        style.configure(
            "TNotebook",
            background=self.bg,
            borderwidth=0,
            relief="flat"
        )

        style.configure(
            "TNotebook.Tab",
            background=self.panel2,
            foreground=self.muted,
            padding=(12, 7),
            borderwidth=0
        )

        style.map(
            "TNotebook.Tab",
            background=[
                ("selected", "#292A3C"),
                ("active", "#303147")
            ],
            foreground=[
                ("selected", self.accent),
                ("active", self.text)
            ]
        )

        style.configure(
            "Treeview",
            background=self.panel,
            fieldbackground=self.panel,
            foreground=self.text,
            rowheight=29,
            borderwidth=0,
            relief="flat"
        )

        style.configure(
            "Treeview.Heading",
            background=self.panel2,
            foreground=self.accent,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            borderwidth=0
        )

        style.map(
            "Treeview",
            background=[("selected", "#393650")],
            foreground=[("selected", "#FFFFFF")]
        )

        style.map(
            "Treeview.Heading",
            background=[("active", "#303147")],
            foreground=[("active", self.accent)]
        )

    def _build_ui(self):
        header = ttk.Frame(self, padding=(14, 12))
        header.pack(fill="x")

        ttk.Label(
            header,
            text="CPU Scheduling Simulator",
            font=("Segoe UI", 20, "bold"),
            foreground=self.accent
        ).pack(side="left")

        ttk.Label(
            header,
            text="FCFS  •  SJF  •  SRTF  •  Round Robin",
            foreground=self.muted
        ).pack(side="right", pady=8)

        inputbox = ttk.LabelFrame(
            self,
            text="Process Input",
            padding=10
        )

        inputbox.pack(
            fill="x",
            padx=14,
            pady=(0, 10)
        )

        ttk.Label(inputbox, text="Process ID").grid(
            row=0, column=0, padx=5, sticky="w"
        )

        ttk.Entry(
            inputbox,
            textvariable=self.pid_var,
            width=12
        ).grid(row=1, column=0, padx=5)

        ttk.Label(inputbox, text="Arrival Time").grid(
            row=0, column=1, padx=5, sticky="w"
        )

        ttk.Entry(
            inputbox,
            textvariable=self.at_var,
            width=12
        ).grid(row=1, column=1, padx=5)

        ttk.Label(inputbox, text="Burst Time").grid(
            row=0, column=2, padx=5, sticky="w"
        )

        ttk.Entry(
            inputbox,
            textvariable=self.bt_var,
            width=12
        ).grid(row=1, column=2, padx=5)

        ttk.Button(
            inputbox,
            text="Add Process",
            command=self.add_process
        ).grid(row=1, column=3, padx=6)

        ttk.Button(
            inputbox,
            text="Update Selected",
            command=self.update_process
        ).grid(row=1, column=4, padx=6)

        ttk.Button(
            inputbox,
            text="Remove Selected",
            command=self.remove_process
        ).grid(row=1, column=5, padx=6)

        ttk.Label(inputbox, text="RR Quantum").grid(
            row=0, column=6, padx=5, sticky="w"
        )

        ttk.Entry(
            inputbox,
            textvariable=self.quantum_var,
            width=8
        ).grid(row=1, column=6, padx=5)

        ttk.Button(
            inputbox,
            text="Load Sample",
            command=self.load_sample
        ).grid(row=1, column=7, padx=6)

        ttk.Button(
            inputbox,
            text="Clear All",
            command=self.clear_all
        ).grid(row=1, column=8, padx=6)

        self.process_tree = ttk.Treeview(
            self,
            columns=("pid", "at", "bt"),
            show="headings",
            height=5
        )

        for col, label, width in [
            ("pid", "Process", 160),
            ("at", "Arrival Time", 160),
            ("bt", "Burst Time", 160)
        ]:
            self.process_tree.heading(col, text=label)
            self.process_tree.column(
                col,
                width=width,
                anchor="center"
            )

        self.process_tree.pack(
            fill="x",
            padx=14,
            pady=(0, 10)
        )

        ttk.Button(
            self,
            text="Run All Algorithms",
            style="Accent.TButton",
            command=self.run_all
        ).pack(pady=(0, 10))

        self.tabs = ttk.Notebook(self)

        self.tabs.pack(
            fill="both",
            expand=True,
            padx=14,
            pady=(0, 14)
        )

        self.result_frames = {}

        for name in [
            "FCFS",
            "SJF",
            "SRTF",
            "Round Robin",
            "Comparison"
        ]:
            frame = ttk.Frame(
                self.tabs,
                padding=8
            )

            self.tabs.add(frame, text=name)
            self.result_frames[name] = frame

        self._show_welcome()

    def _show_welcome(self):
        for frame in self.result_frames.values():
            for child in frame.winfo_children():
                child.destroy()

            ttk.Label(
                frame,
                text="Add processes above, then click Run All Algorithms.",
                foreground=self.muted
            ).pack(pady=18)

    def _refresh_tree(self):
        for item in self.process_tree.get_children():
            self.process_tree.delete(item)

        for p in self.processes:
            self.process_tree.insert(
                "",
                "end",
                iid=p["pid"],
                values=(p["pid"], p["at"], p["bt"])
            )

    def _read_fields(self):
        pid = self.pid_var.get().strip()

        if not pid:
            raise ValueError("Process ID cannot be blank.")

        at = int(self.at_var.get())
        bt = int(self.bt_var.get())

        if at < 0 or bt <= 0:
            raise ValueError(
                "Arrival time must be >= 0 and burst time must be > 0."
            )

        return pid, at, bt

    def add_process(self):
        try:
            pid, at, bt = self._read_fields()

            if any(p["pid"] == pid for p in self.processes):
                raise ValueError("That Process ID already exists.")

            self.processes.append({
                "pid": pid,
                "at": at,
                "bt": bt,
                "order": len(self.processes)
            })

            self.counter += 1
            self.pid_var.set(f"P{self.counter}")

            self._refresh_tree()

        except (ValueError, TypeError) as e:
            messagebox.showerror("Invalid Input", str(e))

    def update_process(self):
        selected = self.process_tree.selection()

        if not selected:
            messagebox.showinfo(
                "Select Process",
                "Select a process row to update."
            )
            return

        try:
            old_id = selected[0]
            pid, at, bt = self._read_fields()

            if (
                pid != old_id
                and any(p["pid"] == pid for p in self.processes)
            ):
                raise ValueError("That Process ID already exists.")

            p = next(
                p for p in self.processes
                if p["pid"] == old_id
            )

            p.update(
                pid=pid,
                at=at,
                bt=bt
            )

            self._refresh_tree()

        except (ValueError, TypeError) as e:
            messagebox.showerror("Invalid Input", str(e))

    def remove_process(self):
        selected = self.process_tree.selection()

        if not selected:
            messagebox.showinfo(
                "Select Process",
                "Select a process row to remove."
            )
            return

        ids = set(selected)

        self.processes = [
            p for p in self.processes
            if p["pid"] not in ids
        ]

        self._refresh_tree()

    def clear_all(self):
        self.processes = []
        self.counter = 1

        self.pid_var.set("P1")
        self.at_var.set("0")
        self.bt_var.set("5")

        self._refresh_tree()
        self._show_welcome()

    def load_sample(self):
        self.processes = [
            {"pid": "P1", "at": 0, "bt": 7, "order": 0},
            {"pid": "P2", "at": 1, "bt": 4, "order": 1},
            {"pid": "P3", "at": 2, "bt": 3, "order": 2},
            {"pid": "P4", "at": 3, "bt": 5, "order": 3}
        ]

        self.counter = 5
        self.pid_var.set("P5")

        self._refresh_tree()

    def run_all(self):
        if not self.processes:
            messagebox.showwarning(
                "No Processes",
                "Add at least one process first."
            )
            return

        try:
            q = int(self.quantum_var.get())

            if q <= 0:
                raise ValueError(
                    "Round Robin quantum must be a positive integer."
                )

        except ValueError as e:
            messagebox.showerror("Invalid Quantum", str(e))
            return

        results = {
            "FCFS": run_fcfs(self.processes),
            "SJF": run_sjf(self.processes),
            "SRTF": run_srtf(self.processes),
            "Round Robin": run_round_robin(self.processes, q)
        }

        for name, result in results.items():
            self._render_result(name, result)

        self._render_comparison(results)
        self.tabs.select(self.result_frames["FCFS"])

    def _render_result(self, name, result):
        frame = self.result_frames[name]

        for child in frame.winfo_children():
            child.destroy()

        canvas = tk.Canvas(
            frame,
            height=150,
            bg=self.panel,
            highlightthickness=0,
            bd=0,
            relief="flat"
        )

        canvas.pack(
            fill="x",
            expand=True,
            pady=(2, 10)
        )

        canvas.bind(
            "<Configure>",
            lambda event, c=canvas, s=result["timeline"]:
            self._draw_gantt(c, s)
        )

        self.after_idle(
            lambda c=canvas, s=result["timeline"]:
            self._draw_gantt(c, s)
        )

        cols = ("pid", "ct", "tat", "wt", "rt")

        tree = ttk.Treeview(
            frame,
            columns=cols,
            show="headings",
            height=max(3, min(10, len(result["rows"])))
        )

        headings = {
            "pid": "Process",
            "ct": "CT",
            "tat": "TAT",
            "wt": "WT",
            "rt": "RT"
        }

        for col in cols:
            tree.heading(col, text=headings[col])
            tree.column(
                col,
                anchor="center",
                width=130
            )

        for row in sorted(
            result["rows"],
            key=lambda r: r["pid"]
        ):
            tree.insert(
                "",
                "end",
                values=(
                    row["pid"],
                    row["ct"],
                    row["tat"],
                    row["wt"],
                    row["rt"]
                )
            )

        tree.pack(fill="x")

        avg = result["averages"]

        ttk.Label(
            frame,
            text=(
                f"Average TAT: {avg['tat']:.2f}     "
                f"Average WT: {avg['wt']:.2f}     "
                f"Average RT: {avg['rt']:.2f}"
            ),
            font=("Segoe UI", 10, "bold"),
            foreground=self.accent
        ).pack(pady=8)

    def _draw_gantt(self, canvas, segments):
        canvas.delete("all")

        if not segments:
            return

        width = canvas.winfo_width()

        if width <= 1:
            return

        left = 30
        right = width - 25
        top = 38
        bottom = 100

        total = max(end for _, _, end in segments)

        if total <= 0:
            return

        scale = (right - left) / total

        canvas.create_text(
            12,
            15,
            anchor="w",
            text="Gantt Chart",
            fill=self.accent,
            font=("Segoe UI", 10, "bold")
        )

        for i, (pid, start, end) in enumerate(segments):
            x1 = left + start * scale
            x2 = left + end * scale

            if pid == "IDLE":
                color = "#454653"
            elif pid.startswith("P") and pid[1:].isdigit():
                color = COLORS[
                    (int(pid[1:]) - 1) % len(COLORS)
                ]
            else:
                color = COLORS[i % len(COLORS)]

            canvas.create_rectangle(
                x1,
                top,
                x2,
                bottom,
                fill=color,
                outline="#292A38",
                width=1
            )

            if x2 - x1 >= 30:
                canvas.create_text(
                    (x1 + x2) / 2,
                    (top + bottom) / 2,
                    text=pid,
                    fill="#171824",
                    font=("Segoe UI", 9, "bold")
                )

            canvas.create_text(
                x1,
                bottom + 14,
                text=str(start),
                fill=self.muted,
                anchor="n",
                font=("Segoe UI", 8)
            )

        canvas.create_text(
            right,
            bottom + 14,
            text=str(total),
            fill=self.muted,
            anchor="n",
            font=("Segoe UI", 8)
        )

    def _render_comparison(self, results):
        frame = self.result_frames["Comparison"]

        for child in frame.winfo_children():
            child.destroy()

        cols = ("algo", "tat", "wt", "rt")

        tree = ttk.Treeview(
            frame,
            columns=cols,
            show="headings",
            height=5
        )

        labels = {
            "algo": "Algorithm",
            "tat": "Average TAT",
            "wt": "Average WT",
            "rt": "Average RT"
        }

        for col in cols:
            tree.heading(col, text=labels[col])
            tree.column(
                col,
                anchor="center",
                width=180
            )

        for name, result in results.items():
            avg = result["averages"]

            tree.insert(
                "",
                "end",
                values=(
                    name,
                    f"{avg['tat']:.2f}",
                    f"{avg['wt']:.2f}",
                    f"{avg['rt']:.2f}"
                )
            )

        tree.pack(fill="x", pady=10)

        ttk.Label(
            frame,
            text="Lower average values generally indicate better performance for that metric.",
            foreground=self.muted
        ).pack(pady=5)


if __name__ == "__main__":
    app = SchedulingApp()
    app.mainloop()
