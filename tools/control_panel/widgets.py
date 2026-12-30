"""Colours, fonts and the few building blocks every page uses."""
import sys
import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk

WIN = sys.platform == "win32"
MAC = sys.platform == "darwin"

PAPER, SIDE, LINE = "#ffffff", "#f1f4f7", "#d5dce3"
TEXT, SOFT = "#17212b", "#56636f"
BLUE, BLUE_DARK, BLUE_PALE = "#1b6399", "#134b75", "#dfeaf3"
GREEN, AMBER, RED, RED_DARK = "#1b7a48", "#8a5600", "#b3261e", "#8c1d17"
AMBER_PALE, RED_PALE, GREEN_PALE = "#fdf3dc", "#fbe9e7", "#e3f3ea"
OFF = "#9aa5af"

_scale = 1.0


def px(n):
    return round(n * _scale)


def sharp_on_windows():
    """Ask Windows not to blur the window on scaled screens. Has to run before Tk starts."""
    if WIN:
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError):
            pass


def set_up(root):
    global _scale
    # Macs scale by themselves.
    _scale = 1.0 if MAC else max(1.0, root.winfo_fpixels("1i") / 96)
    base = tkfont.nametofont("TkDefaultFont")
    if WIN:
        base.configure(family="Segoe UI", size=10)
    elif not MAC:
        base.configure(size=10)
    tkfont.nametofont("TkTextFont").configure(**{k: base.actual()[k] for k in ("family", "size")})
    size = base.actual()["size"]

    fonts = [("Title", {"size": size + 8, "weight": "bold"}), ("Head", {"size": size + 1, "weight": "bold"}),
             ("Bold", {"weight": "bold"})]
    root.fonts = [tkfont.Font(root, name=f"Tfn{n}", **{**base.actual(), **c}) for n, c in fonts]
    mono = "Consolas" if WIN else "Menlo" if MAC else "DejaVu Sans Mono"
    root.fonts.append(tkfont.Font(root, name="TfnMono", family=mono, size=size - 1))

    root.configure(background=PAPER)
    s = ttk.Style(root)
    # The native themes ignore colours on buttons, clam doesn't.
    s.theme_use("clam")
    s.configure(".", background=PAPER, foreground=TEXT, font="TkDefaultFont", bordercolor=LINE, lightcolor=PAPER,
                darkcolor=PAPER, troughcolor=SIDE, focuscolor=BLUE)
    for name, back, over, fore, edge in (("TButton", PAPER, SIDE, TEXT, "#aeb9c3"),
                                         ("Main.TButton", BLUE, BLUE_DARK, "#ffffff", BLUE),
                                         ("Danger.TButton", RED, RED_DARK, "#ffffff", RED)):
        s.configure(name, background=back, foreground=fore, bordercolor=edge, lightcolor=back, darkcolor=back,
                    padding=(px(13), px(6)), relief="raised", borderwidth=1, focuscolor=fore, focusthickness=1)
        s.map(name, relief=[], background=[("disabled", SIDE), ("active", over)], foreground=[("disabled", OFF)],
              bordercolor=[("disabled", LINE), ("focus", TEXT)], lightcolor=[("disabled", SIDE), ("active", over)],
              darkcolor=[("disabled", SIDE), ("active", over)])
    s.configure("Link.TButton", background=PAPER, foreground=BLUE, padding=(px(2), px(2)), borderwidth=0)
    s.map("Link.TButton", background=[("active", PAPER)], foreground=[("disabled", OFF), ("active", BLUE_DARK)])
    s.configure("Nav.TButton", background=SIDE, foreground=TEXT, anchor="w", padding=(px(14), px(8)), borderwidth=0,
                focuscolor=BLUE)
    s.map("Nav.TButton", background=[("selected", BLUE_PALE), ("active", LINE)], foreground=[("selected", BLUE_DARK)])
    s.configure("Tab.TButton", background=PAPER, foreground=SOFT, padding=(px(10), px(5)), borderwidth=0)
    s.map("Tab.TButton", background=[("selected", BLUE_PALE), ("active", SIDE)], foreground=[("selected", BLUE_DARK)])
    s.configure("TEntry", fieldbackground=PAPER, bordercolor="#aeb9c3", padding=px(5))
    s.map("TEntry", bordercolor=[("focus", BLUE)], lightcolor=[("focus", BLUE)])
    s.configure("TCombobox", fieldbackground=PAPER, bordercolor="#aeb9c3", arrowcolor=SOFT, padding=px(5))
    s.map("TCombobox", fieldbackground=[("readonly", PAPER)], bordercolor=[("focus", BLUE)],
          selectbackground=[("readonly", PAPER)], selectforeground=[("readonly", TEXT)])
    s.configure("TCheckbutton", background=PAPER, padding=px(3), indicatorcolor=PAPER)
    s.map("TCheckbutton", background=[("active", PAPER)], foreground=[("disabled", OFF)])
    root.ticks = ticks(root)
    s.element_create("Tick.indicator", "image", root.ticks[0], ("disabled", "selected", root.ticks[3]),
                     ("disabled", root.ticks[2]), ("selected", root.ticks[1]), sticky="w", width=px(24))
    s.layout("TCheckbutton", [("Checkbutton.padding", {"sticky": "nswe", "children": [
        ("Tick.indicator", {"side": "left", "sticky": ""}),
        ("Checkbutton.focus", {"side": "left", "sticky": "", "children": [
            ("Checkbutton.label", {"sticky": "nswe"})]})]})])
    s.configure("Vertical.TScrollbar", background=LINE, troughcolor=PAPER, bordercolor=PAPER, arrowcolor=SOFT, relief="flat")
    s.map("Vertical.TScrollbar", background=[("disabled", PAPER), ("active", OFF)])
    s.configure("Treeview", rowheight=px(26), fieldbackground=PAPER, background=PAPER, bordercolor=LINE)
    s.map("Treeview", background=[("selected", BLUE_PALE)], foreground=[("selected", TEXT)])
    s.configure("Treeview.Heading", background=SIDE, foreground=SOFT, relief="flat", padding=(px(6), px(4)))
    root.option_add("*TCombobox*Listbox.background", PAPER)
    root.option_add("*TCombobox*Listbox.foreground", TEXT)
    root.option_add("*TCombobox*Listbox.selectBackground", BLUE_PALE)
    root.option_add("*TCombobox*Listbox.selectForeground", TEXT)


def ticks(root):
    """Check boxes as pictures: empty, ticked, and both again greyed out. clam draws a cross for a tick."""
    n = px(16)
    made = []
    for edge, fill, mark in ((OFF, PAPER, None), (BLUE, BLUE, "#ffffff"), (LINE, SIDE, None), (OFF, OFF, "#ffffff")):
        image = tk.PhotoImage(master=root, width=n, height=n)
        image.put(edge, to=(0, 0, n, n))
        thick = max(1, px(1))
        image.put(fill, to=(thick, thick, n - thick, n - thick))
        if mark:
            pen = max(2, px(2))
            points = [(0.22 + t * 0.2, 0.50 + t * 0.22) for t in [i / n for i in range(n + 1)]]
            points += [(0.42 + t * 0.34, 0.72 - t * 0.44) for t in [i / n for i in range(n + 1)]]
            for x, y in points:
                x, y = round(x * n), round(y * n)
                image.put(mark, to=(x, y - pen // 2, x + pen - pen // 2, y + pen - pen // 2))
        made.append(image)
    return made


def label(parent, text="", font="TkDefaultFont", color=TEXT, back=None, wrap=False, **more):
    out = tk.Label(parent, text=text, font=font, fg=color, bg=back or parent["bg"], justify="left", anchor="w",
                   padx=0, pady=0, borderwidth=0, highlightthickness=0, **more)
    if wrap:
        # Wrap to the space there is, not to a fixed width.
        parent.bind("<Configure>", lambda e: out.configure(wraplength=e.width), add="+")
    return out


def frame(parent, **more):
    return tk.Frame(parent, bg=more.pop("bg", parent["bg"]), **more)


def button(parent, text, command, style="TButton", **more):
    return ttk.Button(parent, text=text, command=command, style=style, **more)


def enable(widget, on):
    widget.state(["!disabled" if on else "disabled"])


def row(parent, *widgets, gap=8):
    """Lay widgets out side by side. They have to be children of `parent`."""
    for w in widgets:
        w.pack(side="left", padx=(0, px(gap)))


class Status(tk.Frame):
    """A coloured dot and a line of text."""

    def __init__(self, parent):
        super().__init__(parent, bg=parent["bg"])
        n = px(10)
        self.dot = tk.Canvas(self, width=n, height=n, bg=self["bg"], highlightthickness=0)
        self.circle = self.dot.create_oval(1, 1, n - 1, n - 1, width=0)
        self.dot.pack(side="left", padx=(0, px(8)))
        self.text = label(self)
        self.text.pack(side="left")

    def show(self, text, color):
        self.text.configure(text=text)
        self.dot.itemconfigure(self.circle, fill=color)


class Dialog(tk.Toplevel):
    """A window that has to be answered. Escape or closing it means no."""

    def __init__(self, parent, title):
        super().__init__(parent, bg=PAPER)
        self.withdraw()
        self.title(title)
        self.transient(parent)
        self.answer = None
        self.body = frame(self)
        self.body.pack(fill="both", expand=True, padx=px(22), pady=(px(20), px(14)))
        self.feet = frame(self, bg=SIDE)
        self.feet.pack(fill="x")
        self.bind("<Escape>", lambda e: self.close(None))
        self.protocol("WM_DELETE_WINDOW", lambda: self.close(None))

    def buttons(self, yes, style="Main.TButton", command=None):
        inner = frame(self.feet)
        inner.pack(anchor="e", padx=px(22), pady=px(12))
        self.cancel = button(inner, "Cancel", lambda: self.close(None))
        ok = button(inner, yes, command or (lambda: self.close(True)), style)
        row(inner, self.cancel, ok)
        return ok

    def close(self, answer):
        self.answer = answer
        self.destroy()

    def show(self, focus):
        self.update_idletasks()
        parent = self.master
        x = parent.winfo_rootx() + (parent.winfo_width() - self.winfo_reqwidth()) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - self.winfo_reqheight()) // 3
        self.geometry(f"+{max(0, x)}+{max(0, y)}")
        self.deiconify()
        self.wait_visibility()
        self.grab_set()
        focus.focus_set()
        self.wait_window()
        return self.answer


def confirm(parent, title, text, yes, danger=False):
    d = Dialog(parent, title)
    label(d.body, title, "TfnHead").pack(anchor="w")
    label(d.body, text, wraplength=px(430)).pack(anchor="w", pady=(px(8), 0))
    ok = d.buttons(yes, "Danger.TButton" if danger else "Main.TButton")
    d.bind("<Return>", lambda e: d.focus_get().invoke() if isinstance(d.focus_get(), ttk.Button) else None)
    d.resizable(False, False)
    return bool(d.show(d.cancel if danger else ok))
