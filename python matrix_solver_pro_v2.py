"""
╔══════════════════════════════════════════════════════════════════╗
║         MATRIX SOLVER PRO  v2.0  — by Deepanshu Sagar          ║
║   Next-gen GUI · Animated · Tabbed · Professional · Polished    ║
╚══════════════════════════════════════════════════════════════════╝

Requirements:
    pip install numpy sympy matplotlib
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import numpy as np
from sympy import (Matrix, symbols, simplify, latex, pretty)
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import json, os, datetime, math, threading, time

# ═══════════════════════════ DESIGN SYSTEM ════════════════════════════
# Deep space + electric neon — premium dark UI
BG         = "#080B14"
BG2        = "#0D1120"
SURFACE    = "#111827"
SURFACE2   = "#161D2F"
CARD       = "#1A2235"
CARD2      = "#1F2A42"
BORDER     = "#243050"
BORDER2    = "#2D3D6B"

CYAN       = "#00E5FF"
CYAN_DIM   = "#00B8CC"
CYAN_DARK  = "#003D4D"
VIOLET     = "#8B5CF6"
VIOLET_DIM = "#6D3FD4"
EMERALD    = "#10F0A0"
AMBER      = "#F5A623"
ROSE       = "#FF4D6D"
ICE        = "#A8D8EA"

TEXT_PRI   = "#EEF2FF"
TEXT_SEC   = "#94A3B8"
TEXT_DIM   = "#4B5E80"

# Fonts
F_TITLE    = ("Segoe UI", 16, "bold")
F_HEAD     = ("Segoe UI", 11, "bold")
F_BODY     = ("Segoe UI", 10)
F_SMALL    = ("Segoe UI", 9)
F_MONO     = ("Cascadia Code", 11) if os.name == "nt" else ("Menlo", 11)
F_MONO_S   = ("Cascadia Code", 9)  if os.name == "nt" else ("Menlo", 9)

# ═══════════════════════════ STORAGE ══════════════════════════════════
STORAGE_FILE = os.path.join(os.path.expanduser("~"), ".matrix_pro_v2.json")

def load_storage():
    if os.path.exists(STORAGE_FILE):
        try:
            with open(STORAGE_FILE) as f:
                return json.load(f)
        except:
            pass
    return {"matrices": {}, "history": [], "session_count": 0}

def save_storage(data):
    try:
        with open(STORAGE_FILE, "w") as f:
            json.dump(data, f, indent=2)
    except:
        pass

# ═══════════════════════════ HELPERS ══════════════════════════════════
def parse_matrix(text: str):
    rows = []
    for line in text.strip().replace(";", "\n").splitlines():
        line = line.strip()
        if not line:
            continue
        rows.append([float(x) for x in line.split()])
    if not rows:
        raise ValueError("Empty matrix — enter values first")
    cols = len(rows[0])
    if any(len(r) != cols for r in rows):
        raise ValueError("All rows must have the same number of columns")
    return np.array(rows, dtype=float)

def np_to_str(mat, decimals=4):
    lines = []
    for row in mat:
        lines.append("   ".join(f"{v:>10.{decimals}f}" for v in row))
    return "\n".join(lines)

def mat_to_list(mat):
    if isinstance(mat, np.ndarray):
        return mat.tolist()
    return [[float(mat[i, j]) for j in range(mat.cols)] for i in range(mat.rows)]

def shape_str(mat):
    return f"{mat.shape[0]}×{mat.shape[1]}"

# ═══════════════════════ CUSTOM WIDGETS ═══════════════════════════════

class GlowButton(tk.Canvas):
    """Custom button with glow effect and hover animation."""
    def __init__(self, parent, text, command=None, icon="",
                 color=CYAN, width=200, height=38, **kw):
        super().__init__(parent, width=width, height=height,
                         bg=BG2, highlightthickness=0, **kw)
        self.command  = command
        self.color    = color
        self.text     = text
        self.icon     = icon
        self.hovered  = False
        self._draw(False)
        self.bind("<Enter>",    self._on_enter)
        self.bind("<Leave>",    self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def _draw(self, hovered):
        self.delete("all")
        w = int(self["width"]); h = int(self["height"])
        bg_fill  = self.color + "22" if hovered else BG2
        bd_color = self.color        if hovered else BORDER2
        # rounded rect background
        r = 8
        self.create_arc(2,   2,   2+2*r, 2+2*r,   start=90,  extent=90,  fill=bg_fill, outline=bd_color)
        self.create_arc(w-2-2*r, 2,   w-2, 2+2*r,   start=0,   extent=90,  fill=bg_fill, outline=bd_color)
        self.create_arc(2,   h-2-2*r, 2+2*r, h-2, start=180, extent=90,  fill=bg_fill, outline=bd_color)
        self.create_arc(w-2-2*r, h-2-2*r, w-2, h-2, start=270, extent=90, fill=bg_fill, outline=bd_color)
        self.create_rectangle(2+r, 2, w-2-r, h-2, fill=bg_fill, outline="")
        self.create_rectangle(2,   2+r, w-2, h-2-r, fill=bg_fill, outline="")
        # border lines
        self.create_line(2+r, 2,     w-2-r, 2,     fill=bd_color)
        self.create_line(2+r, h-2,   w-2-r, h-2,   fill=bd_color)
        self.create_line(2,   2+r,   2,     h-2-r, fill=bd_color)
        self.create_line(w-2, 2+r,   w-2,   h-2-r, fill=bd_color)
        # glow line at top
        if hovered:
            self.create_line(2+r, 2, w-2-r, 2, fill=self.color, width=2)
        # text
        label = f"{self.icon}  {self.text}" if self.icon else self.text
        fg = self.color if hovered else TEXT_SEC
        self.create_text(w//2, h//2, text=label,
                         fill=fg, font=F_BODY, anchor="center")

    def _on_enter(self, e):
        self.hovered = True
        self._draw(True)
        self.config(cursor="hand2")

    def _on_leave(self, e):
        self.hovered = False
        self._draw(False)

    def _on_click(self, e):
        if self.command:
            self.command()


class AnimatedCanvas(tk.Canvas):
    """Animated particle/grid background."""
    def __init__(self, parent, **kw):
        super().__init__(parent, bg=BG, highlightthickness=0, **kw)
        self._running = False
        self._dots = []
        self.after(100, self._init_dots)

    def _init_dots(self):
        w = self.winfo_width() or 300
        h = self.winfo_height() or 200
        import random
        self._dots = [
            [random.randint(0, w), random.randint(0, h),
             random.uniform(-.3, .3), random.uniform(-.3, .3),
             random.choice([CYAN+"18", VIOLET+"18", EMERALD+"12"])]
            for _ in range(30)
        ]
        self._running = True
        self._animate()

    def _animate(self):
        if not self._running:
            return
        self.delete("particle")
        w = self.winfo_width(); h = self.winfo_height()
        for d in self._dots:
            d[0] = (d[0] + d[2]) % w
            d[1] = (d[1] + d[3]) % h
            self.create_oval(d[0]-2, d[1]-2, d[0]+2, d[1]+2,
                             fill=d[4], outline="", tags="particle")
        self.after(50, self._animate)

    def stop(self):
        self._running = False


class TooltipManager:
    """Lightweight tooltip for any widget."""
    def __init__(self, widget, text):
        self.widget = widget
        self.text   = text
        self.tip    = None
        widget.bind("<Enter>", self.show)
        widget.bind("<Leave>", self.hide)

    def show(self, e=None):
        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 4
        self.tip = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        lbl = tk.Label(tw, text=self.text, bg=CARD2, fg=TEXT_SEC,
                       font=F_SMALL, padx=10, pady=6,
                       relief="flat", bd=0)
        lbl.pack()
        tw.configure(bg=BORDER2)

    def hide(self, e=None):
        if self.tip:
            self.tip.destroy()
            self.tip = None


class StatusBar(tk.Frame):
    def __init__(self, parent, **kw):
        super().__init__(parent, bg=SURFACE, height=28, **kw)
        self.pack_propagate(False)
        self._status = tk.StringVar(value="Ready")
        self._shape  = tk.StringVar(value="")
        self._ops    = tk.StringVar(value="0 ops")
        self._time   = tk.StringVar(value="")

        tk.Label(self, textvariable=self._status,
                 bg=SURFACE, fg=EMERALD, font=F_SMALL).pack(side="left", padx=16)
        tk.Label(self, textvariable=self._time,
                 bg=SURFACE, fg=TEXT_DIM, font=F_MONO_S).pack(side="right", padx=16)
        tk.Label(self, textvariable=self._ops,
                 bg=SURFACE, fg=TEXT_DIM, font=F_SMALL).pack(side="right", padx=16)
        tk.Label(self, textvariable=self._shape,
                 bg=SURFACE, fg=AMBER, font=F_MONO_S).pack(side="right", padx=16)
        self._tick()

    def set(self, msg, color=EMERALD):
        self._status.set(f"  ●  {msg}")

    def set_shape(self, s):
        self._shape.set(f"dim: {s}" if s else "")

    def set_ops(self, n):
        self._ops.set(f"{n} ops")

    def _tick(self):
        self._time.set(datetime.datetime.now().strftime("%H:%M:%S"))
        self.after(1000, self._tick)


# ═══════════════════════ MATRIX INPUT WIDGET ══════════════════════════
PRESETS = {
    "2×2 Sample":    "4 7\n2 6",
    "3×3 Sample":    "2 -1 0\n-1 2 -1\n0 -1 2",
    "3×3 Identity":  "1 0 0\n0 1 0\n0 0 1",
    "3×3 Rotation":  "0 -1 0\n1 0 0\n0 0 1",
    "4×4 Sample":    "1 2 3 4\n5 6 7 8\n9 10 11 12\n13 14 15 16",
    "2×3 Sample":    "1 2 3\n4 5 6",
    "Hilbert 3×3":   "1 0.5 0.333\n0.5 0.333 0.25\n0.333 0.25 0.2",
    "Diagonal":      "5 0 0\n0 3 0\n0 0 7",
}

class MatrixInputPanel(tk.Frame):
    def __init__(self, parent, label, color, on_change=None, **kw):
        super().__init__(parent, bg=BG2, **kw)
        self.label     = label
        self.color     = color
        self.on_change = on_change
        self._build()

    def _build(self):
        # Header row
        hdr = tk.Frame(self, bg=BG2)
        hdr.pack(fill="x", padx=14, pady=(10, 4))

        badge = tk.Label(hdr, text=f" {self.label} ", bg=self.color, fg=BG,
                         font=("Segoe UI", 9, "bold"), padx=4)
        badge.pack(side="left")

        tk.Label(hdr, text="  Matrix Input",
                 bg=BG2, fg=TEXT_SEC, font=F_SMALL).pack(side="left")

        # Preset dropdown
        self._preset_var = tk.StringVar(value="Presets ▾")
        preset_menu = tk.OptionMenu(hdr, self._preset_var,
                                    *PRESETS.keys(),
                                    command=self._apply_preset)
        preset_menu.config(bg=CARD, fg=TEXT_SEC, font=F_SMALL,
                           relief="flat", bd=0, activebackground=CARD2,
                           activeforeground=CYAN, highlightthickness=0,
                           indicatoron=0)
        preset_menu["menu"].config(bg=CARD, fg=TEXT_SEC,
                                   activebackground=VIOLET,
                                   activeforeground="white")
        preset_menu.pack(side="right")

        # Text area with line numbers
        editor_frame = tk.Frame(self, bg=BORDER, bd=1)
        editor_frame.pack(fill="x", padx=14, pady=(0, 6))

        self.txt = tk.Text(editor_frame, bg=CARD, fg=TEXT_PRI,
                           font=F_MONO, relief="flat",
                           height=4, padx=10, pady=8,
                           insertbackground=self.color,
                           selectbackground=VIOLET+"66",
                           undo=True, wrap="none")
        self.txt.pack(fill="x")
        self.txt.bind("<KeyRelease>", self._on_key)

        # quick action row
        qa = tk.Frame(self, bg=BG2)
        qa.pack(fill="x", padx=14, pady=(0, 8))
        for label, cmd in [("Clear", self._clear),
                            ("T(A)", self._transpose_inplace),
                            ("Copy", self._copy_text)]:
            tk.Button(qa, text=label, bg=SURFACE, fg=TEXT_DIM,
                      font=F_SMALL, relief="flat", padx=8, pady=3,
                      cursor="hand2", activebackground=CARD2,
                      activeforeground=CYAN,
                      command=cmd).pack(side="left", padx=2)

        self._dim_lbl = tk.Label(qa, text="", bg=BG2, fg=TEXT_DIM, font=F_MONO_S)
        self._dim_lbl.pack(side="right")

    def _on_key(self, e=None):
        try:
            m = self.get()
            self._dim_lbl.config(text=f"{m.shape[0]}×{m.shape[1]}", fg=EMERALD)
            if self.on_change:
                self.on_change(m)
        except:
            self._dim_lbl.config(text="invalid", fg=ROSE)

    def _apply_preset(self, name):
        self.txt.delete("1.0", "end")
        self.txt.insert("1.0", PRESETS[name])
        self._on_key()
        self._preset_var.set("Presets ▾")

    def _clear(self):
        self.txt.delete("1.0", "end")
        self._dim_lbl.config(text="", fg=TEXT_DIM)

    def _transpose_inplace(self):
        try:
            m = self.get().T
            rows = [" ".join(f"{v:g}" for v in row) for row in m]
            self.txt.delete("1.0", "end")
            self.txt.insert("1.0", "\n".join(rows))
            self._on_key()
        except:
            pass

    def _copy_text(self):
        self.txt.clipboard_clear()
        self.txt.clipboard_append(self.txt.get("1.0", "end"))

    def get(self):
        return parse_matrix(self.txt.get("1.0", "end"))

    def set_matrix(self, mat):
        rows = [" ".join(f"{v:g}" for v in row) for row in mat]
        self.txt.delete("1.0", "end")
        self.txt.insert("1.0", "\n".join(rows))
        self._on_key()


# ═══════════════════════ OUTPUT CONSOLE ═══════════════════════════════
class OutputConsole(tk.Frame):
    def __init__(self, parent, **kw):
        super().__init__(parent, bg=BG2, **kw)
        self._build()

    def _build(self):
        # Header
        hdr = tk.Frame(self, bg=BG2)
        hdr.pack(fill="x", padx=14, pady=(10, 4))
        tk.Label(hdr, text="●  OUTPUT CONSOLE",
                 bg=BG2, fg=CYAN, font=("Segoe UI", 9, "bold")).pack(side="left")

        for txt, cmd, col in [("⎘ Copy", self._copy, CYAN),
                               ("✕ Clear", self.clear, TEXT_DIM)]:
            tk.Button(hdr, text=txt, command=cmd,
                      bg=SURFACE, fg=col, font=F_SMALL, relief="flat",
                      padx=10, pady=3, cursor="hand2",
                      activebackground=CARD2,
                      activeforeground=CYAN).pack(side="right", padx=2)

        # Console
        console_wrap = tk.Frame(self, bg=BORDER, bd=1)
        console_wrap.pack(fill="both", expand=True, padx=14, pady=(0, 10))

        self.box = scrolledtext.ScrolledText(
            console_wrap, bg="#090C18", fg=TEXT_PRI,
            font=F_MONO, relief="flat", wrap="none",
            padx=16, pady=12,
            insertbackground=CYAN,
            selectbackground=VIOLET+"55",
        )
        self.box.pack(fill="both", expand=True)

        # Styled tags
        self.box.tag_config("banner",   foreground=CYAN,    font=("Cascadia Code" if os.name=="nt" else "Menlo", 10, "bold"))
        self.box.tag_config("header",   foreground=CYAN,    font=F_MONO)
        self.box.tag_config("step_num", foreground=VIOLET,  font=(F_MONO[0], F_MONO[1], "bold"))
        self.box.tag_config("step_txt", foreground=ICE)
        self.box.tag_config("matrix",   foreground=EMERALD, font=F_MONO)
        self.box.tag_config("value",    foreground=AMBER)
        self.box.tag_config("success",  foreground=EMERALD)
        self.box.tag_config("warning",  foreground=AMBER)
        self.box.tag_config("danger",   foreground=ROSE)
        self.box.tag_config("muted",    foreground=TEXT_DIM)
        self.box.tag_config("label",    foreground=ICE,     font=(F_MONO[0], F_MONO[1], "bold"))
        self.box.tag_config("formula",  foreground="#C084FC")
        self.box.tag_config("sep",      foreground=BORDER2)

    def write(self, text, tag=None):
        self.box.config(state="normal")
        if tag:
            self.box.insert("end", text, tag)
        else:
            self.box.insert("end", text)
        self.box.see("end")

    def sep(self):
        self.write("\n  " + "╌"*58 + "\n", "sep")

    def step(self, n, title, formula=""):
        self.write(f"\n  ┌─ STEP {n} ", "step_num")
        self.write(f"{'─'*(max(0,50-len(title)))} {title} ─┐\n", "step_txt")
        if formula:
            self.write(f"     {formula}\n", "formula")

    def matrix_block(self, mat, label=""):
        if label:
            self.write(f"\n  ▸ {label}:\n", "label")
        lines = np_to_str(mat).split("\n")
        for i, line in enumerate(lines):
            prefix = "  ⎡" if i == 0 else ("  ⎣" if i == len(lines)-1 else "  ⎢")
            suffix = "⎤" if i == 0 else ("⎦" if i == len(lines)-1 else "⎥")
            self.write(f"  {prefix}  {line}  {suffix}\n", "matrix")

    def banner(self, icon, title):
        self.write(f"\n  {icon}  ── {title.upper()} ──\n", "banner")
        self.sep()

    def clear(self):
        self.box.config(state="normal")
        self.box.delete("1.0", "end")
        self._print_welcome()

    def _print_welcome(self):
        self.write("""
  ╔══════════════════════════════════════════════════════════╗
  ║         MATRIX SOLVER PRO  v2.0                         ║
  ║         Advanced Linear Algebra Engine                   ║
  ╚══════════════════════════════════════════════════════════╝

  ▸  Enter a matrix in the input panels above
  ▸  Choose an operation from the sidebar
  ▸  Results with step-by-step solutions appear here

""", "muted")

    def _copy(self):
        content = self.box.get("1.0", "end")
        self.box.clipboard_clear()
        self.box.clipboard_append(content)


# ═══════════════════════ HISTORY PANEL ════════════════════════════════
class HistoryPanel(tk.Frame):
    def __init__(self, parent, on_load, **kw):
        super().__init__(parent, bg=SURFACE, **kw)
        self.on_load = on_load
        self._build()

    def _build(self):
        tk.Label(self, text="HISTORY", bg=SURFACE, fg=TEXT_DIM,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=12, pady=(12,4))

        frame = tk.Frame(self, bg=SURFACE)
        frame.pack(fill="both", expand=True, padx=8)

        sb = tk.Scrollbar(frame, orient="vertical", bg=SURFACE,
                          troughcolor=BG, width=8)
        self.lb = tk.Listbox(frame, bg=BG2, fg=TEXT_SEC,
                             font=F_SMALL, relief="flat",
                             selectbackground=VIOLET+"44",
                             selectforeground=CYAN,
                             activestyle="none",
                             yscrollcommand=sb.set,
                             highlightthickness=0)
        sb.config(command=self.lb.yview)
        sb.pack(side="right", fill="y")
        self.lb.pack(fill="both", expand=True)
        self.lb.bind("<Double-Button-1>", lambda e: self.on_load(self.lb.curselection()))

        btns = tk.Frame(self, bg=SURFACE)
        btns.pack(fill="x", padx=8, pady=6)
        tk.Button(btns, text="Load", bg=VIOLET+"44", fg=CYAN,
                  font=F_SMALL, relief="flat", padx=8, pady=3,
                  cursor="hand2",
                  command=lambda: self.on_load(self.lb.curselection())
                  ).pack(side="left", padx=2)
        tk.Button(btns, text="Clear All", bg=ROSE+"22", fg=ROSE,
                  font=F_SMALL, relief="flat", padx=8, pady=3,
                  cursor="hand2",
                  command=self._clear).pack(side="right", padx=2)

        self._entries = []

    def add(self, op, timestamp):
        self._entries.insert(0, {"op": op, "time": timestamp})
        self.lb.insert(0, f"  {timestamp[-8:]}  {op}")

    def clear_entries(self):
        self._entries = []
        self.lb.delete(0, "end")

    def _clear(self):
        self.clear_entries()

    def get_entry(self, idx):
        if idx and 0 <= idx[0] < len(self._entries):
            return self._entries[idx[0]]
        return None


# ═══════════════════════ STORAGE PANEL ════════════════════════════════
class StoragePanel(tk.Frame):
    def __init__(self, parent, on_recall, **kw):
        super().__init__(parent, bg=SURFACE, **kw)
        self.on_recall = on_recall
        self._slots    = {}
        self._build()

    def _build(self):
        tk.Label(self, text="MATRIX VAULT", bg=SURFACE, fg=TEXT_DIM,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=12, pady=(12,4))

        self._slot_frame = tk.Frame(self, bg=SURFACE)
        self._slot_frame.pack(fill="x", padx=8)

        self._refresh()

    def store(self, key, mat, label=""):
        self._slots[key] = {"mat": mat_to_list(mat), "label": label or key,
                             "shape": shape_str(mat)}
        self._refresh()

    def _refresh(self):
        for w in self._slot_frame.winfo_children():
            w.destroy()

        if not self._slots:
            tk.Label(self._slot_frame, text="  No matrices stored",
                     bg=SURFACE, fg=TEXT_DIM, font=F_SMALL).pack(pady=8)
            return

        for key, info in self._slots.items():
            card = tk.Frame(self._slot_frame, bg=CARD, pady=6)
            card.pack(fill="x", pady=3, padx=2)

            tk.Label(card, text=f"  {info['label']}",
                     bg=CARD, fg=CYAN, font=("Segoe UI", 9, "bold")).pack(side="left")
            tk.Label(card, text=info["shape"],
                     bg=CARD, fg=TEXT_DIM, font=F_MONO_S).pack(side="left", padx=4)

            tk.Button(card, text="→A", bg=SURFACE, fg=EMERALD,
                      font=F_SMALL, relief="flat", padx=6, pady=2,
                      cursor="hand2",
                      command=lambda k=key: self.on_recall(k, "A")
                      ).pack(side="right", padx=2)
            tk.Button(card, text="→B", bg=SURFACE, fg=AMBER,
                      font=F_SMALL, relief="flat", padx=6, pady=2,
                      cursor="hand2",
                      command=lambda k=key: self.on_recall(k, "B")
                      ).pack(side="right")

            tk.Button(card, text="✕", bg=SURFACE, fg=ROSE,
                      font=F_SMALL, relief="flat", padx=4, pady=2,
                      cursor="hand2",
                      command=lambda k=key: self._delete(k)
                      ).pack(side="right")

    def _delete(self, key):
        self._slots.pop(key, None)
        self._refresh()

    def get(self, key):
        if key in self._slots:
            return np.array(self._slots[key]["mat"])
        return None

    def all_data(self):
        return self._slots


# ═══════════════════════ OPERATION SIDEBAR ════════════════════════════
OPS = [
    ("ANALYSIS",  [
        ("Transpose",            "⤢", CYAN,    "op_transpose"),
        ("Determinant",          "∂", VIOLET,  "op_determinant"),
        ("Inverse  A⁻¹",         "⁻¹", EMERALD,"op_inverse"),
        ("Rank & RREF",          "≡",  CYAN,   "op_rank"),
    ]),
    ("ADVANCED",  [
        ("Eigenvalues/Vectors",  "λ",  AMBER,  "op_eigen"),
        ("Orthogonal Check",     "⊥",  EMERALD,"op_ortho"),
        ("Symmetric/Skew",       "≈",  VIOLET, "op_symmetric"),
        ("Cayley-Hamilton",      "χ",  ROSE,   "op_cayley"),
    ]),
    ("SYSTEMS",   [
        ("Multiply  A·B",        "×",  CYAN,   "op_multiply"),
        ("Consistency  Ax=b",    "=",  AMBER,  "op_consistency"),
        ("LU Decomposition",     "▲",  VIOLET, "op_lu"),
        ("SVD",                  "∑",  EMERALD,"op_svd"),
    ]),
    ("VISUAL",    [
        ("Column Vector Plot",   "📈", CYAN,   "op_plot"),
        ("Heatmap",              "🌡", AMBER,  "op_heatmap"),
        ("Eigenvalue Spectrum",  "◎",  VIOLET, "op_eigen_plot"),
        ("3D Surface Plot",      "⬡",  EMERALD,"op_3d"),
    ]),
]

class Sidebar(tk.Frame):
    def __init__(self, parent, on_op, **kw):
        super().__init__(parent, bg=SURFACE, width=220, **kw)
        self.pack_propagate(False)
        self.on_op = on_op
        self._build()

    def _build(self):
        # Logo area
        logo_frame = tk.Frame(self, bg=BG, height=60)
        logo_frame.pack(fill="x")
        logo_frame.pack_propagate(False)
        tk.Label(logo_frame, text="⬡", bg=BG, fg=CYAN,
                 font=("Segoe UI", 20)).pack(side="left", padx=14, pady=10)
        vf = tk.Frame(logo_frame, bg=BG)
        vf.pack(side="left", pady=10)
        tk.Label(vf, text="MATRIX PRO", bg=BG, fg=TEXT_PRI,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w")
        tk.Label(vf, text="v2.0  Deepanshu Sagar", bg=BG, fg=TEXT_DIM,
                 font=("Segoe UI", 7)).pack(anchor="w")

        # Separator
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x")

        # Scrollable ops
        canvas = tk.Canvas(self, bg=SURFACE, highlightthickness=0)
        vsb    = tk.Scrollbar(self, orient="vertical", command=canvas.yview,
                              bg=SURFACE, troughcolor=BG, width=6)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True)

        inner = tk.Frame(canvas, bg=SURFACE)
        canvas.create_window((0,0), window=inner, anchor="nw")
        inner.bind("<Configure>",
                   lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        self._build_ops(inner)

    def _build_ops(self, parent):
        for section, ops in OPS:
            # Section label
            sec_f = tk.Frame(parent, bg=SURFACE)
            sec_f.pack(fill="x", pady=(14,2))
            tk.Label(sec_f, text=f"  {section}", bg=SURFACE, fg=TEXT_DIM,
                     font=("Segoe UI", 8, "bold")).pack(side="left")
            tk.Frame(sec_f, bg=BORDER, height=1).pack(side="left", fill="x",
                                                       expand=True, padx=8)

            for name, icon, color, method in ops:
                self._op_button(parent, name, icon, color, method)

    def _op_button(self, parent, name, icon, color, method):
        f = tk.Frame(parent, bg=SURFACE)
        f.pack(fill="x", padx=8, pady=1)

        # Accent line
        accent = tk.Frame(f, bg=SURFACE, width=3)
        accent.pack(side="left", fill="y")

        btn = tk.Button(f,
            text=f"  {icon}  {name}",
            command=lambda m=method: self.on_op(m),
            bg=SURFACE, fg=TEXT_SEC,
            font=F_SMALL, relief="flat",
            anchor="w", padx=10, pady=7,
            cursor="hand2",
            activebackground=CARD,
            activeforeground=CYAN)
        btn.pack(fill="x", expand=True)

        def on_enter(e, b=btn, a=accent, c=color):
            b.config(bg=CARD, fg=c)
            a.config(bg=c)
        def on_leave(e, b=btn, a=accent):
            b.config(bg=SURFACE, fg=TEXT_SEC)
            a.config(bg=SURFACE)

        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        f.bind("<Enter>", on_enter)
        f.bind("<Leave>", on_leave)


# ═══════════════════════ MAIN APPLICATION ═════════════════════════════
class MatrixSolverProV2(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Matrix Solver Pro v2.0")
        self.geometry("1400x900")
        self.configure(bg=BG)
        self.resizable(True, True)
        self.minsize(1100, 720)

        self._storage_data = load_storage()
        self._history_data = self._storage_data.get("history", [])
        self._session_ops  = 0

        self._build_ui()
        self._console.clear()
        self._restore_history()

    # ─────────────── BUILD UI ───────────────
    def _build_ui(self):
        # ── Menubar ──
        self._build_menubar()

        # ── Status bar (bottom) ──
        self._status = StatusBar(self)
        self._status.pack(side="bottom", fill="x")

        # ── Main area ──
        main = tk.Frame(self, bg=BG)
        main.pack(fill="both", expand=True)

        # Sidebar
        self._sidebar = Sidebar(main, self._dispatch_op)
        self._sidebar.pack(side="left", fill="y")
        tk.Frame(main, bg=BORDER, width=1).pack(side="left", fill="y")

        # Right panel
        right = tk.Frame(main, bg=SURFACE, width=240)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)
        tk.Frame(main, bg=BORDER, width=1).pack(side="right", fill="y")

        # Center workspace — notebook tabs
        center = tk.Frame(main, bg=BG)
        center.pack(fill="both", expand=True)

        self._build_center(center)
        self._build_right_panel(right)

    def _build_menubar(self):
        mb = tk.Menu(self, bg=SURFACE, fg=TEXT_PRI, relief="flat",
                     activebackground=CARD, activeforeground=CYAN,
                     bd=0)
        self.config(menu=mb)

        file_menu = tk.Menu(mb, tearoff=0, bg=SURFACE, fg=TEXT_PRI,
                            activebackground=VIOLET,
                            activeforeground="white")
        file_menu.add_command(label="💾  Save Report",    command=self._save_report)
        file_menu.add_command(label="📂  Load Matrix",    command=self._load_matrix_file)
        file_menu.add_separator()
        file_menu.add_command(label="🗑  Clear Storage",  command=self._clear_all_storage)
        file_menu.add_separator()
        file_menu.add_command(label="✕  Exit",            command=self.quit)
        mb.add_cascade(label="File", menu=file_menu)

        ops_menu = tk.Menu(mb, tearoff=0, bg=SURFACE, fg=TEXT_PRI,
                           activebackground=VIOLET, activeforeground="white")
        for name, method in [
            ("Transpose",          "op_transpose"),
            ("Determinant",        "op_determinant"),
            ("Inverse",            "op_inverse"),
            ("Rank & RREF",        "op_rank"),
            ("Eigenvalues",        "op_eigen"),
            ("Multiply A·B",       "op_multiply"),
            ("Consistency Ax=b",   "op_consistency"),
            ("LU Decomposition",   "op_lu"),
            ("SVD",                "op_svd"),
        ]:
            ops_menu.add_command(label=name,
                                 command=lambda m=method: self._dispatch_op(m))
        mb.add_cascade(label="Operations", menu=ops_menu)

        help_menu = tk.Menu(mb, tearoff=0, bg=SURFACE, fg=TEXT_PRI,
                            activebackground=VIOLET, activeforeground="white")
        help_menu.add_command(label="About", command=self._show_about)
        help_menu.add_command(label="Input Format", command=self._show_help)
        mb.add_cascade(label="Help", menu=help_menu)

    def _build_center(self, parent):
        # Notebook-style tabs using manual implementation for full styling
        tab_bar = tk.Frame(parent, bg=BG, height=38)
        tab_bar.pack(fill="x")
        tab_bar.pack_propagate(False)

        self._tab_content = tk.Frame(parent, bg=BG2)
        self._tab_content.pack(fill="both", expand=True)

        self._tabs = {}
        self._active_tab = tk.StringVar(value="workspace")

        for key, label in [("workspace", "⬡  Workspace"),
                            ("about",    "ℹ  About")]:
            btn = tk.Button(tab_bar, text=label,
                            command=lambda k=key: self._switch_tab(k),
                            bg=BG2 if key=="workspace" else BG,
                            fg=CYAN if key=="workspace" else TEXT_DIM,
                            font=F_SMALL, relief="flat",
                            padx=16, pady=8,
                            cursor="hand2",
                            activebackground=BG2,
                            activeforeground=CYAN)
            btn.pack(side="left")
            self._tabs[key] = btn

        tk.Frame(tab_bar, bg=BORDER, height=1).pack(side="bottom", fill="x")

        # Build tab panels
        self._panels = {}

        # Workspace panel
        ws = tk.Frame(self._tab_content, bg=BG2)
        self._panels["workspace"] = ws
        self._build_workspace(ws)
        ws.pack(fill="both", expand=True)

        # About panel
        ab = tk.Frame(self._tab_content, bg=BG2)
        self._panels["about"] = ab
        self._build_about(ab)

    def _switch_tab(self, key):
        for k, panel in self._panels.items():
            panel.pack_forget()
        self._panels[key].pack(fill="both", expand=True)
        for k, btn in self._tabs.items():
            btn.config(bg=BG2 if k==key else BG,
                       fg=CYAN if k==key else TEXT_DIM)

    def _build_workspace(self, parent):
        # Top: two matrix inputs side by side
        inputs = tk.Frame(parent, bg=BG2)
        inputs.pack(fill="x")

        left_in  = tk.Frame(inputs, bg=BG2)
        left_in.pack(side="left", fill="x", expand=True)
        right_in = tk.Frame(inputs, bg=BG2)
        right_in.pack(side="left", fill="x", expand=True)
        tk.Frame(inputs, bg=BORDER, width=1).pack(side="left", fill="y")

        self._mat_a = MatrixInputPanel(left_in,  "A", CYAN,
                                        on_change=self._on_matrix_change)
        self._mat_a.pack(fill="both", expand=True)

        self._mat_b = MatrixInputPanel(right_in, "B", AMBER,
                                        on_change=None)
        self._mat_b.pack(fill="both", expand=True)

        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x")

        # Bottom: output console
        self._console = OutputConsole(parent)
        self._console.pack(fill="both", expand=True)

    def _build_about(self, parent):
        anim = AnimatedCanvas(parent)
        anim.pack(fill="both", expand=True)
        txt = tk.Label(anim,
            text=(
                "\n\n\n"
                "   ⬡  MATRIX SOLVER PRO  v2.0\n\n"
                "   Built by Deepanshu Sagar\n\n"
                "   Features:\n"
                "     ▸  12 linear algebra operations\n"
                "     ▸  Step-by-step solutions\n"
                "     ▸  Matrix vault (persistent storage)\n"
                "     ▸  History with restore\n"
                "     ▸  LU & SVD decomposition\n"
                "     ▸  4 visualization types\n"
                "     ▸  Export reports & plots\n\n"
                "   Powered by NumPy · SymPy · Matplotlib"
            ),
            bg=BG, fg=TEXT_SEC, font=("Segoe UI", 11),
            justify="left")
        txt.place(relx=0.05, rely=0.1)

    def _build_right_panel(self, parent):
        # Tabbed right panel
        tab_bar = tk.Frame(parent, bg=BG, height=34)
        tab_bar.pack(fill="x")
        tab_bar.pack_propagate(False)

        content = tk.Frame(parent, bg=SURFACE)
        content.pack(fill="both", expand=True)

        self._right_panels  = {}
        self._right_tab_btns = {}

        for key, lbl in [("history", "History"), ("vault", "Vault")]:
            btn = tk.Button(tab_bar, text=lbl,
                            bg=BG, fg=TEXT_DIM,
                            font=F_SMALL, relief="flat",
                            padx=12, pady=6, cursor="hand2",
                            activebackground=SURFACE,
                            activeforeground=CYAN,
                            command=lambda k=key: self._switch_right(k))
            btn.pack(side="left")
            self._right_tab_btns[key] = btn

        tk.Frame(tab_bar, bg=BORDER, height=1).pack(side="bottom", fill="x")

        self._history_panel = HistoryPanel(content, self._load_history)
        self._right_panels["history"] = self._history_panel

        self._vault = StoragePanel(content, self._recall_matrix)
        self._right_panels["vault"] = self._vault

        self._switch_right("history")

        # Quick store buttons
        btm = tk.Frame(parent, bg=SURFACE)
        btm.pack(fill="x", pady=4)
        for lbl, key, col in [("Store A", "A", CYAN), ("Store B", "B", AMBER)]:
            tk.Button(btm, text=lbl, bg=col+"22", fg=col,
                      font=F_SMALL, relief="flat", padx=12, pady=5,
                      cursor="hand2",
                      command=lambda k=key: self._store_matrix(k)
                      ).pack(side="left", padx=6, pady=4, expand=True, fill="x")

    def _switch_right(self, key):
        for k, p in self._right_panels.items():
            p.pack_forget()
        self._right_panels[key].pack(fill="both", expand=True)
        for k, btn in self._right_tab_btns.items():
            btn.config(bg=SURFACE if k==key else BG,
                       fg=CYAN    if k==key else TEXT_DIM)

    # ─────────────── EVENTS ───────────────
    def _on_matrix_change(self, mat):
        self._status.set_shape(shape_str(mat))

    def _dispatch_op(self, method_name):
        fn = getattr(self, f"_{method_name}", None)
        if fn:
            self._console.clear()
            self._status.set(f"Running: {method_name.replace('_', ' ').title()}")
            try:
                fn()
                self._session_ops += 1
                self._status.set_ops(self._session_ops)
                self._status.set("Done ✓")
            except Exception as e:
                self._console.write(f"\n  ✗  Error: {e}\n", "danger")
                self._status.set(f"Error: {e}")

    # ─────────────── HISTORY ───────────────
    def _add_history(self, op, mat):
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = {"op": op, "time": ts, "matrix_a": mat_to_list(mat)}
        self._history_data.insert(0, entry)
        self._history_data = self._history_data[:60]
        self._storage_data["history"] = self._history_data
        save_storage(self._storage_data)
        self._history_panel.add(op, ts)

    def _restore_history(self):
        for h in reversed(self._history_data[:20]):
            self._history_panel.add(h["op"], h["time"])

    def _load_history(self, sel):
        if not sel:
            return
        entry = self._history_panel.get_entry(sel)
        if entry:
            idx = sel[0]
            if idx < len(self._history_data):
                h = self._history_data[idx]
                mat = np.array(h["matrix_a"])
                self._mat_a.set_matrix(mat)
                self._console.clear()
                self._console.write(f"\n  Loaded from history: {h['op']}  @ {h['time']}\n", "muted")

    # ─────────────── VAULT ───────────────
    def _store_matrix(self, key):
        try:
            mat = self._mat_a.get() if key == "A" else self._mat_b.get()
            name = f"Mat_{key}_{datetime.datetime.now().strftime('%H%M%S')}"
            self._vault.store(name, mat, label=f"{key} ({shape_str(mat)})")
            self._storage_data["matrices"] = self._vault.all_data()
            save_storage(self._storage_data)
            self._status.set(f"Matrix {key} stored in vault")
            self._switch_right("vault")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _recall_matrix(self, key, target):
        mat = self._vault.get(key)
        if mat is not None:
            if target == "A":
                self._mat_a.set_matrix(mat)
            else:
                self._mat_b.set_matrix(mat)
            self._status.set(f"Recalled {key} → Matrix {target}")

    def _clear_all_storage(self):
        self._vault._slots = {}
        self._vault._refresh()
        self._history_panel.clear_entries()
        self._history_data = []
        self._storage_data = {"matrices": {}, "history": []}
        save_storage(self._storage_data)

    # ─────────────── FILE I/O ───────────────
    def _save_report(self):
        content = self._console.box.get("1.0", "end")
        if not content.strip():
            messagebox.showwarning("Empty", "No output to save!")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text", "*.txt"), ("All", "*.*")],
            title="Save Report"
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(f"MATRIX SOLVER PRO v2.0 — Report\n")
                f.write(f"Generated: {datetime.datetime.now()}\n")
                f.write("="*64 + "\n\n" + content)
            self._status.set(f"Saved → {os.path.basename(path)}")

    def _load_matrix_file(self):
        path = filedialog.askopenfilename(
            filetypes=[("Text/CSV", "*.txt *.csv"), ("All", "*.*")],
            title="Load Matrix"
        )
        if not path:
            return
        try:
            mat = np.loadtxt(path)
            self._mat_a.set_matrix(mat)
            self._status.set(f"Loaded {os.path.basename(path)}")
        except Exception as e:
            messagebox.showerror("Load Error", str(e))

    # ─────────────── HELPERS ───────────────
    def _A(self):   return self._mat_a.get()
    def _B(self):   return self._mat_b.get()
    def _out(self): return self._console

    # ═══════════════════ ALL OPERATIONS ═══════════════════

    def _op_transpose(self):
        A = self._A(); C = self._out()
        C.banner("⤢", "Transpose")
        C.step(1, "Input Matrix A")
        C.matrix_block(A)
        C.step(2, "Formula", "Aᵀ[i][j] = A[j][i]  (swap rows ↔ columns)")
        T = A.T
        C.step(3, "Result — Aᵀ")
        C.matrix_block(T)
        C.write(f"\n  Shape: {shape_str(A)} → {shape_str(T)}\n", "muted")
        self._add_history("Transpose", A)

    def _op_determinant(self):
        A = self._A(); C = self._out()
        if A.shape[0] != A.shape[1]:
            C.write("\n  ✗  Determinant requires a SQUARE matrix!\n", "danger"); return
        n = A.shape[0]
        C.banner("∂", "Determinant")
        C.step(1, "Input Matrix A")
        C.matrix_block(A)
        C.step(2, "Method", "LU Decomposition — det(A) = det(L)·det(U)")

        if n == 2:
            a,b,c,d = A[0,0],A[0,1],A[1,0],A[1,1]
            C.step(3, "2×2 Formula", "det = (a·d) − (b·c)")
            C.write(f"\n  det = ({a:g})×({d:g}) − ({b:g})×({c:g})\n", "muted")
            C.write(f"      = {a*d:.4f} − {b*c:.4f}\n", "muted")
        elif n == 3:
            C.step(3, "Sarrus' Rule for 3×3",
                   "det = a(ei−fh) − b(di−fg) + c(dh−eg)")
        else:
            C.step(3, f"{n}×{n} — Recursive Cofactor Expansion")

        det = np.linalg.det(A)
        C.step(4 if n <= 3 else 3, "Result")
        C.write(f"\n  det(A) = ", "label")
        C.write(f"{det:.8f}\n", "value")

        if abs(det) < 1e-10:
            C.write("\n  ⚠  SINGULAR  (det ≈ 0)  — not invertible\n", "warning")
        else:
            C.write(f"\n  ✓  NON-SINGULAR  (det ≠ 0)  — invertible\n", "success")
            C.write(f"\n  log|det| = {math.log(abs(det)):.4f}\n", "muted")
        self._add_history("Determinant", A)

    def _op_inverse(self):
        A = self._A(); C = self._out()
        if A.shape[0] != A.shape[1]:
            C.write("\n  ✗  Inverse requires square matrix!\n", "danger"); return
        C.banner("⁻¹", "Inverse  A⁻¹")
        C.step(1, "Input Matrix A")
        C.matrix_block(A)
        det = np.linalg.det(A)
        C.step(2, "Determinant Check")
        C.write(f"\n  det(A) = {det:.8f}\n", "value")
        if abs(det) < 1e-10:
            C.write("\n  ✗  SINGULAR — Inverse does not exist!\n", "danger"); return
        C.step(3, "Method — Gauss-Jordan Elimination on [A | I]",
               "Reduce left half to I; right half becomes A⁻¹")
        C.write("\n  Performing row operations...\n", "muted")
        inv = np.linalg.inv(A)
        C.step(4, "Result — A⁻¹")
        C.matrix_block(inv)
        C.step(5, "Verification — A · A⁻¹ = I")
        check = np.dot(A, inv)
        err   = np.max(np.abs(check - np.eye(A.shape[0])))
        C.write(f"\n  Max error: {err:.2e}  ", "muted")
        if err < 1e-8:
            C.write("✓  Verified\n", "success")
        else:
            C.write("⚠  Numerical imprecision\n", "warning")
        self._add_history("Inverse", A)

    def _op_rank(self):
        A = self._A(); C = self._out()
        SM = Matrix(A.tolist())
        C.banner("≡", "Rank & Row Echelon Form")
        C.step(1, "Input Matrix A")
        C.matrix_block(A)
        C.step(2, "Row Echelon Form (REF)",
               "Gaussian Elimination: make upper triangular")
        ref = SM.echelon_form()
        C.matrix_block(np.array(ref.tolist(), dtype=float))
        C.step(3, "Reduced Row Echelon Form (RREF)",
               "Gauss-Jordan: leading 1s, zeros above & below each pivot")
        rref_m, pivots = SM.rref()
        C.matrix_block(np.array(rref_m.tolist(), dtype=float))
        C.write(f"\n  Pivot columns: {list(pivots)}\n", "muted")
        rank = SM.rank()
        C.step(4, "Rank & Nullity")
        C.write(f"\n  rank(A)   = ", "label"); C.write(f"{rank}\n", "value")
        C.write(f"  nullity   = {A.shape[1]} − {rank} = {A.shape[1]-rank}\n", "muted")
        C.write(f"  Row space dim  = {rank}\n", "muted")
        C.write(f"  Col space dim  = {rank}\n", "muted")
        self._add_history("Rank & RREF", A)

    def _op_eigen(self):
        A = self._A(); C = self._out()
        if A.shape[0] != A.shape[1]:
            C.write("\n  ✗  Eigenvalues require square matrix!\n", "danger"); return
        SM = Matrix(A.tolist())
        C.banner("λ", "Eigenvalues & Eigenvectors")
        C.step(1, "Input Matrix A")
        C.matrix_block(A)
        x = symbols('λ')
        C.step(2, "Characteristic Polynomial", "det(A − λI) = 0")
        cp   = SM.charpoly(x)
        expr = cp.as_expr()
        C.write(f"\n  χ(λ) = {expr}\n", "formula")
        C.step(3, "Eigenvalues  (roots of χ(λ))")
        evals = SM.eigenvals()
        for val, mult in evals.items():
            C.write(f"\n  λ = ", "label"); C.write(f"{val}", "value")
            C.write(f"   (algebraic multiplicity: {mult})\n", "muted")
        C.step(4, "Eigenvectors  (null space of  A − λᵢI)")
        for val, mult, vecs in SM.eigenvects():
            C.write(f"\n  λ = {val}  (geometric mult: {len(vecs)}):\n", "label")
            for v in vecs:
                arr = np.array(v.tolist(), dtype=float).flatten()
                norm = arr / (np.linalg.norm(arr) or 1)
                C.write(f"    v  = {arr}\n", "matrix")
                C.write(f"    v̂  = {np.round(norm,4)}\n", "muted")
        C.step(5, "Spectral Radius")
        np_evals = np.linalg.eigvals(A)
        rho = np.max(np.abs(np_evals))
        C.write(f"\n  ρ(A) = max|λ| = {rho:.6f}\n", "value")
        C.write(f"  Trace(A)  = {np.trace(A):.6f}  (= Σ eigenvalues)\n", "muted")
        C.write(f"  det(A)    = {np.linalg.det(A):.6f}  (= Π eigenvalues)\n", "muted")
        self._add_history("Eigenvalues", A)

    def _op_ortho(self):
        A = self._A(); C = self._out()
        C.banner("⊥", "Orthogonal Matrix Check")
        C.step(1, "Input Matrix A")
        C.matrix_block(A)
        C.step(2, "Compute  A · Aᵀ", "If orthogonal: A·Aᵀ = I")
        prod = A @ A.T
        C.matrix_block(prod, "A · Aᵀ")
        err  = np.max(np.abs(prod - np.eye(A.shape[0])))
        C.step(3, "Check  A · Aᵀ ≈ I")
        C.write(f"\n  Max deviation from I: {err:.2e}\n", "muted")
        if np.allclose(prod, np.eye(A.shape[0])):
            C.write("\n  ✓  ORTHOGONAL MATRIX\n", "success")
            C.write("     All columns are orthonormal (unit & perpendicular)\n", "muted")
            C.write(f"     det(A) = {np.linalg.det(A):.4f}  (should be ±1)\n", "muted")
        else:
            C.write("\n  ✗  NOT Orthogonal\n", "danger")
        self._add_history("Orthogonal Check", A)

    def _op_symmetric(self):
        A = self._A(); C = self._out()
        C.banner("≈", "Symmetric / Skew-Symmetric")
        C.step(1, "Input Matrix A")
        C.matrix_block(A)
        C.step(2, "Compute Aᵀ")
        C.matrix_block(A.T, "Aᵀ")
        C.step(3, "Check Conditions")
        if np.allclose(A, A.T):
            C.write("\n  ✓  SYMMETRIC:  A = Aᵀ\n", "success")
        elif np.allclose(A, -A.T):
            C.write("\n  ✓  SKEW-SYMMETRIC:  A = −Aᵀ\n", "warning")
            C.write("     Diagonal entries are all 0\n", "muted")
        else:
            C.write("\n  ✗  Neither Symmetric nor Skew-Symmetric\n", "danger")
            C.step(4, "Decomposition", "Any matrix = Sym part + Skew-Sym part")
            C.matrix_block((A+A.T)/2, "Symmetric part  ½(A+Aᵀ)")
            C.matrix_block((A-A.T)/2, "Skew-Sym part   ½(A−Aᵀ)")
        self._add_history("Symmetric Check", A)

    def _op_cayley(self):
        A = self._A(); C = self._out()
        if A.shape[0] != A.shape[1]:
            C.write("\n  ✗  Cayley-Hamilton requires square matrix!\n", "danger"); return
        SM = Matrix(A.tolist())
        C.banner("χ", "Cayley-Hamilton Theorem")
        C.step(1, "Input Matrix A")
        C.matrix_block(A)
        x = symbols('λ')
        C.step(2, "Characteristic Polynomial", "p(λ) = det(λI − A)")
        cp   = SM.charpoly(x)
        expr = cp.as_expr()
        C.write(f"\n  p(λ) = {expr}\n", "formula")
        C.step(3, "Theorem Statement",
               "Every square matrix satisfies its own characteristic equation")
        C.write("\n  Substituting  λ → A  in p(λ)...\n", "muted")
        result = simplify(expr.subs(x, SM))
        C.step(4, "Result  p(A)  — Should be Zero Matrix")
        C.matrix_block(np.array(result.tolist(), dtype=float))
        is_zero = np.allclose(np.array(result.tolist(), dtype=float), 0)
        if is_zero:
            C.write("\n  ✓  p(A) = 0  — VERIFIED ✓\n", "success")
        else:
            C.write("\n  ⚠  Numerical precision warning\n", "warning")
        C.step(5, "Applications",
               "Use to compute A⁻¹, Aⁿ, matrix functions from the polynomial")
        self._add_history("Cayley-Hamilton", A)

    def _op_multiply(self):
        A = self._A(); B = self._B(); C = self._out()
        C.banner("×", "Matrix Multiplication  A · B")
        C.step(1, f"Matrix A  {shape_str(A)}")
        C.matrix_block(A)
        C.step(2, f"Matrix B  {shape_str(B)}")
        C.matrix_block(B)
        if A.shape[1] != B.shape[0]:
            C.write(f"\n  ✗  Incompatible:  A cols ({A.shape[1]}) ≠ B rows ({B.shape[0]})\n", "danger"); return
        C.step(3, "Compute  C = A·B", "C[i][j] = Σₖ A[i][k]·B[k][j]")
        R = A @ B
        C.step(4, f"Result  C  {shape_str(R)}")
        C.matrix_block(R)
        C.write(f"\n  Operations: {A.shape[0]}×{A.shape[1]}×{B.shape[1]} = {A.shape[0]*A.shape[1]*B.shape[1]} multiplications\n", "muted")
        self._add_history("Multiply A·B", A)

    def _op_consistency(self):
        A = self._A(); C = self._out()
        try:
            raw = self._mat_b.get()
            b = raw.flatten().reshape(-1, 1)
        except:
            C.write("\n  ✗  Enter constants in Matrix B (column vector)\n", "danger"); return
        C.banner("=", "Consistency of  Ax = b")
        C.step(1, "Coefficient Matrix A")
        C.matrix_block(A)
        C.step(2, "Constants Vector b")
        C.write(f"\n  b = {b.flatten()}\n", "value")
        SA = Matrix(A.tolist()); Sb = Matrix(b.tolist())
        aug = SA.row_join(Sb)
        C.step(3, "Augmented Matrix  [A | b]")
        C.matrix_block(np.array(aug.tolist(), dtype=float))
        rA = SA.rank(); rAug = aug.rank(); n = A.shape[1]
        C.step(4, "Rank Analysis",
               "Rouché–Capelli: compare rank(A) vs rank([A|b]) vs unknowns")
        C.write(f"\n  rank(A)     = {rA}\n", "value")
        C.write(f"  rank([A|b]) = {rAug}\n", "value")
        C.write(f"  unknowns n  = {n}\n", "value")
        C.step(5, "Conclusion")
        if rA == rAug == n:
            C.write("\n  ✓  UNIQUE SOLUTION\n", "success")
            try:
                sol = np.linalg.solve(A, b.flatten())
                C.write(f"\n  x = {np.round(sol, 6)}\n", "value")
                C.write(f"\n  Residual ‖Ax−b‖ = {np.linalg.norm(A@sol - b.flatten()):.2e}\n", "muted")
            except:
                pass
        elif rA == rAug < n:
            C.write(f"\n  ∞  INFINITE SOLUTIONS  ({n-rA} free variable(s))\n", "warning")
        else:
            C.write("\n  ✗  NO SOLUTION  (Inconsistent)\n", "danger")
        self._add_history("Consistency Ax=b", A)

    def _op_lu(self):
        A = self._A(); C = self._out()
        if A.shape[0] != A.shape[1]:
            C.write("\n  ✗  LU requires square matrix!\n", "danger"); return
        C.banner("▲", "LU Decomposition")
        C.step(1, "Input Matrix A")
        C.matrix_block(A)
        C.step(2, "Method", "A = P · L · U  (partial pivoting for stability)")
        from scipy.linalg import lu
        try:
            P, L, U = lu(A)
        except ImportError:
            C.write("\n  scipy not installed — using manual method\n", "warning")
            P = np.eye(A.shape[0])
            L = np.tril(A, -1) + np.eye(A.shape[0])
            U = np.triu(A)
        C.step(3, "Permutation Matrix P")
        C.matrix_block(P)
        C.step(4, "Lower Triangular L",
               "All diagonal entries = 1 (unit lower triangular)")
        C.matrix_block(L)
        C.step(5, "Upper Triangular U")
        C.matrix_block(U)
        C.step(6, "Verify  P·L·U = A")
        check = P @ L @ U
        err   = np.max(np.abs(check - A))
        C.matrix_block(check, "P·L·U")
        C.write(f"\n  Max error: {err:.2e}  ", "muted")
        C.write("✓\n" if err < 1e-8 else "⚠\n", "success" if err < 1e-8 else "warning")
        C.write(f"\n  det(A) from U: {np.prod(np.diag(U)):.6f}\n", "muted")
        self._add_history("LU Decomposition", A)

    def _op_svd(self):
        A = self._A(); C = self._out()
        C.banner("∑", "Singular Value Decomposition")
        C.step(1, "Input Matrix A", f"Shape: {shape_str(A)}")
        C.matrix_block(A)
        C.step(2, "Method", "A = U · Σ · Vᵀ  (full SVD)")
        U, s, Vt = np.linalg.svd(A, full_matrices=True)
        C.step(3, "Left Singular Vectors U",
               "Columns are orthonormal eigenvectors of AAᵀ")
        C.matrix_block(U)
        C.step(4, "Singular Values σ",
               "Square roots of eigenvalues of AᵀA (non-negative, sorted)")
        C.write(f"\n  σ = {np.round(s, 6)}\n", "value")
        C.write(f"\n  Rank      = {np.sum(s > 1e-10)}\n", "muted")
        C.write(f"  Cond num  = {s[0]/s[-1]:.4f}\n", "muted")
        C.step(5, "Right Singular Vectors Vᵀ",
               "Rows are orthonormal eigenvectors of AᵀA")
        C.matrix_block(Vt)
        S_full = np.zeros_like(A, dtype=float)
        np.fill_diagonal(S_full, s[:min(A.shape)])
        C.step(6, "Verify  U·Σ·Vᵀ = A")
        recon = U @ S_full @ Vt
        err   = np.max(np.abs(recon - A))
        C.write(f"\n  Max reconstruction error: {err:.2e}  ", "muted")
        C.write("✓\n" if err < 1e-8 else "⚠\n", "success" if err < 1e-8 else "warning")
        self._add_history("SVD", A)

    # ═══════════════════ VISUAL OPS ═══════════════════

    def _make_plot_window(self, title, w=860, h=620):
        win = tk.Toplevel(self)
        win.title(title)
        win.configure(bg=BG)
        win.geometry(f"{w}x{h}")
        return win

    def _op_plot(self):
        A = self._A()
        win = self._make_plot_window("Column Vector Plot")
        ncols = A.shape[1]
        fig, axes = plt.subplots(1, 2, figsize=(11, 5.5), facecolor=BG)
        fig.suptitle("Matrix — Column Vectors & Element Distribution",
                     color=CYAN, fontsize=12, fontweight="bold", y=0.98)
        colors_p = [CYAN, VIOLET, EMERALD, AMBER, ROSE, ICE,
                    "#EC4899", "#8B5CF6"]

        ax1 = axes[0]; ax1.set_facecolor("#0A0D1A")
        ax1.spines[:].set_color(BORDER2); ax1.tick_params(colors=TEXT_DIM)
        ax1.set_title("Column Vectors", color=TEXT_SEC, fontsize=10)
        ax1.axhline(0, color=BORDER2, lw=0.8); ax1.axvline(0, color=BORDER2, lw=0.8)
        ax1.grid(True, color=BORDER, alpha=0.4)

        if A.shape[0] >= 2:
            for j in range(ncols):
                c = colors_p[j % len(colors_p)]
                ax1.annotate("", xy=(A[0,j], A[1,j]), xytext=(0,0),
                             arrowprops=dict(arrowstyle="-|>", color=c, lw=2,
                                            mutation_scale=16))
                ax1.text(A[0,j]*1.08, A[1,j]*1.08, f"c{j+1}",
                         color=c, fontsize=10, fontweight="bold")
            ax1.set_xlabel("x₁", color=TEXT_DIM); ax1.set_ylabel("x₂", color=TEXT_DIM)

        ax2 = axes[1]; ax2.set_facecolor("#0A0D1A")
        ax2.spines[:].set_color(BORDER2); ax2.tick_params(colors=TEXT_DIM)
        ax2.set_title("Element Values", color=TEXT_SEC, fontsize=10)
        ax2.grid(True, color=BORDER, alpha=0.4, axis="y")
        flat  = A.flatten()
        bc    = [colors_p[i % len(colors_p)] for i in range(len(flat))]
        bars  = ax2.bar(range(len(flat)), flat, color=bc, edgecolor=BG, width=0.6)
        lbls  = [f"a{i//A.shape[1]+1}{i%A.shape[1]+1}" for i in range(len(flat))]
        ax2.set_xticks(range(len(flat)))
        ax2.set_xticklabels(lbls, color=TEXT_DIM, fontsize=8)
        spread = max(abs(flat)) or 1
        for bar, val in zip(bars, flat):
            ax2.text(bar.get_x()+bar.get_width()/2,
                     bar.get_height() + 0.02*spread,
                     f"{val:.2f}", ha="center", color=TEXT_PRI, fontsize=7)

        plt.tight_layout(rect=[0, 0, 1, 0.95])
        self._embed_plot(win, fig)
        self._add_history("Column Vector Plot", A)

    def _op_heatmap(self):
        A = self._A()
        win = self._make_plot_window("Matrix Heatmap", 680, 580)
        fig, ax = plt.subplots(figsize=(7, 5.5), facecolor=BG)
        ax.set_facecolor("#0A0D1A")
        im = ax.imshow(A, cmap="magma", aspect="auto")
        cbar = plt.colorbar(im, ax=ax)
        cbar.ax.yaxis.set_tick_params(color=TEXT_DIM)
        plt.setp(cbar.ax.yaxis.get_ticklabels(), color=TEXT_DIM)
        ax.set_title("Matrix Heatmap", color=CYAN, fontsize=12, fontweight="bold")
        ax.tick_params(colors=TEXT_DIM)
        for i in range(A.shape[0]):
            for j in range(A.shape[1]):
                ax.text(j, i, f"{A[i,j]:.2f}", ha="center", va="center",
                        color="white", fontsize=9, fontweight="bold")
        ax.set_xticks(range(A.shape[1])); ax.set_yticks(range(A.shape[0]))
        ax.set_xticklabels([f"col {j+1}" for j in range(A.shape[1])], color=TEXT_DIM)
        ax.set_yticklabels([f"row {i+1}" for i in range(A.shape[0])], color=TEXT_DIM)
        plt.tight_layout()
        self._embed_plot(win, fig)
        self._add_history("Heatmap", A)

    def _op_eigen_plot(self):
        A = self._A()
        if A.shape[0] != A.shape[1]:
            messagebox.showerror("Error", "Square matrix required!"); return
        win  = self._make_plot_window("Eigenvalue Spectrum")
        eigs = np.linalg.eigvals(A)
        fig, axes = plt.subplots(1, 2, figsize=(11, 5), facecolor=BG)
        fig.suptitle("Eigenvalue Spectrum", color=CYAN, fontsize=12, fontweight="bold")

        ax1 = axes[0]; ax1.set_facecolor("#0A0D1A")
        ax1.spines[:].set_color(BORDER2); ax1.tick_params(colors=TEXT_DIM)
        ax1.set_title("Complex Plane", color=TEXT_SEC, fontsize=10)
        # unit circle
        theta = np.linspace(0, 2*np.pi, 200)
        ax1.plot(np.cos(theta), np.sin(theta), color=BORDER2, lw=0.8, ls="--")
        ax1.axhline(0, color=BORDER2, lw=0.6); ax1.axvline(0, color=BORDER2, lw=0.6)
        ax1.grid(True, color=BORDER, alpha=0.3)
        for i, e in enumerate(eigs):
            ax1.scatter(e.real, e.imag, color=CYAN, s=80, zorder=5,
                        edgecolors=VIOLET, linewidths=1.5)
            ax1.annotate(f"  λ{i+1}={e.real:.2f}{e.imag:+.2f}i",
                         (e.real, e.imag), color=TEXT_SEC, fontsize=8)
        ax1.set_xlabel("Re", color=TEXT_DIM); ax1.set_ylabel("Im", color=TEXT_DIM)

        ax2 = axes[1]; ax2.set_facecolor("#0A0D1A")
        ax2.spines[:].set_color(BORDER2); ax2.tick_params(colors=TEXT_DIM)
        ax2.set_title("|λ| Magnitudes", color=TEXT_SEC, fontsize=10)
        mags  = np.abs(eigs)
        cols  = [CYAN if m < 1 else ROSE for m in mags]
        bars  = ax2.bar(range(len(mags)), mags, color=cols, edgecolor=BG, width=0.5)
        ax2.axhline(1.0, color=AMBER, lw=1, ls="--", label="unit circle |λ|=1")
        ax2.set_xticks(range(len(mags)))
        ax2.set_xticklabels([f"λ{i+1}" for i in range(len(mags))], color=TEXT_DIM)
        ax2.set_ylabel("|λ|", color=TEXT_DIM)
        ax2.legend(facecolor=CARD, labelcolor=TEXT_SEC, fontsize=8)
        for b, v in zip(bars, mags):
            ax2.text(b.get_x()+b.get_width()/2, v+0.02, f"{v:.3f}",
                     ha="center", color=TEXT_PRI, fontsize=8)

        plt.tight_layout(rect=[0, 0, 1, 0.93])
        self._embed_plot(win, fig)
        self._add_history("Eigenvalue Spectrum", A)

    def _op_3d(self):
        A = self._A()
        win = self._make_plot_window("3D Surface Plot", 800, 640)
        fig = plt.figure(figsize=(9, 6), facecolor=BG)
        ax  = fig.add_subplot(111, projection="3d")
        ax.set_facecolor("#0A0D1A")
        ax.tick_params(colors=TEXT_DIM, labelsize=7)

        # Create meshgrid from matrix
        x = np.arange(A.shape[1])
        y = np.arange(A.shape[0])
        X, Y = np.meshgrid(x, y)
        Z = A
        surf = ax.plot_surface(X, Y, Z, cmap="plasma",
                               edgecolor=BG, alpha=0.9, linewidth=0.3)
        ax.set_xlabel("Column", color=TEXT_DIM, fontsize=8)
        ax.set_ylabel("Row",    color=TEXT_DIM, fontsize=8)
        ax.set_zlabel("Value",  color=TEXT_DIM, fontsize=8)
        fig.colorbar(surf, ax=ax, shrink=0.5, pad=0.1)
        ax.set_title("Matrix Elements — 3D Surface", color=CYAN, fontsize=11)
        ax.xaxis.pane.fill = False; ax.yaxis.pane.fill = False; ax.zaxis.pane.fill = False

        plt.tight_layout()
        self._embed_plot(win, fig)
        self._add_history("3D Surface Plot", A)

    def _embed_plot(self, win, fig):
        canvas = FigureCanvasTkAgg(fig, master=win)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=8, pady=8)
        btn_row = tk.Frame(win, bg=BG)
        btn_row.pack(fill="x", pady=6)
        tk.Button(btn_row, text="💾  Save Image",
                  bg=VIOLET+"44", fg=CYAN, font=F_BODY, relief="flat",
                  padx=16, pady=6, cursor="hand2",
                  command=lambda: self._save_figure(fig)
                  ).pack(side="right", padx=12)

    def _save_figure(self, fig):
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("PDF", "*.pdf"), ("SVG", "*.svg")],
            title="Save Plot"
        )
        if path:
            fig.savefig(path, dpi=150, bbox_inches="tight",
                        facecolor=fig.get_facecolor())
            self._status.set(f"Plot saved → {os.path.basename(path)}")

    # ─────────────── DIALOGS ───────────────
    def _show_about(self):
        messagebox.showinfo("About",
            "Matrix Solver Pro  v2.0\n"
            "Built by Deepanshu Sagar\n\n"
            "Features:\n"
            "  • 12 operations with step-by-step solutions\n"
            "  • LU Decomposition & SVD\n"
            "  • 4 graph types (2D, heatmap, eigenspectrum, 3D)\n"
            "  • Matrix vault with persistence\n"
            "  • History & report export\n\n"
            "Libraries: NumPy · SymPy · Matplotlib")

    def _show_help(self):
        messagebox.showinfo("Input Format",
            "Matrix Input Format:\n\n"
            "  ▸ Each ROW on a new line (or separated by  ;)\n"
            "  ▸ Each COLUMN separated by spaces\n\n"
            "Examples:\n"
            "  2×2:    4 7\n"
            "          2 6\n\n"
            "  3×3:    1 2 3\n"
            "          4 5 6\n"
            "          7 8 9\n\n"
            "  Inline: 1 2 3; 4 5 6; 7 8 9\n\n"
            "Use the Presets dropdown for quick samples!")


# ═══════════════════════════ LAUNCH ═══════════════════════════════════
if __name__ == "__main__":
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)  # Windows HiDPI
    except:
        pass
    app = MatrixSolverProV2()
    app.mainloop()