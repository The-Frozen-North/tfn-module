"""Colours, fonts and the few building blocks every page uses."""
import subprocess
import sys
import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk

WIN = sys.platform == "win32"
MAC = sys.platform == "darwin"

# Every colour by what it's for. Within a theme no two may be the same, because
# switching themes finds each widget's role by its colour.
LIGHT = dict(paper="#ffffff", side="#f1f4f7", line="#d5dce3", edge="#aeb9c3", text="#17212b", soft="#56636f",
             off="#9aa5af", blue="#1b6399", blue_over="#134b75", link="#1b6398", pale="#dfeaf3", pale_text="#134b74",
             danger="#b3261e", danger_over="#8c1d17", green="#1b7a48", amber="#8a5600", red="#b3261d",
             amber_pale="#fdf3dc", red_pale="#fbe9e7", green_pale="#e3f3ea")
DARK = dict(paper="#161b21", side="#1f262e", line="#343e49", edge="#55616e", text="#e6ebf0", soft="#a3afbb",
            off="#6f7b87", blue="#2a74ae", blue_over="#3583c0", link="#74b6e8", pale="#24394b", pale_text="#b4d7f2",
            danger="#c4372e", danger_over="#d6493f", green="#55c48b", amber="#e3b457", red="#f2938b",
            amber_pale="#3b3018", red_pale="#452422", green_pale="#1c3729")
ON_FILL = "#ffffff"     # text on a blue or red button
colors = dict(LIGHT)    # the theme in use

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

    root.configure(background=colors["paper"])
    s = ttk.Style(root)
    # The native themes ignore colours on buttons, clam doesn't.
    s.theme_use("clam")
    n = px(16)
    root.ticks = [tk.PhotoImage(master=root, width=n, height=n) for _ in range(4)]
    s.element_create("Tick.indicator", "image", root.ticks[0], ("disabled", "selected", root.ticks[3]),
                     ("disabled", root.ticks[2]), ("selected", root.ticks[1]), sticky="w", width=px(24))
    s.layout("TCheckbutton", [("Checkbutton.padding", {"sticky": "nswe", "children": [
        ("Tick.indicator", {"side": "left", "sticky": ""}),
        ("Checkbutton.focus", {"side": "left", "sticky": "", "children": [
            ("Checkbutton.label", {"sticky": "nswe"})]})]})])
    style(root)


def style(root):
    """Give the buttons, fields and check boxes the colours of the theme in use."""
    c, s = colors, ttk.Style(root)
    paper, side, line, text, soft, off = (c[k] for k in ("paper", "side", "line", "text", "soft", "off"))
    s.configure(".", background=paper, foreground=text, font="TkDefaultFont", bordercolor=line, lightcolor=paper,
                darkcolor=paper, troughcolor=side, focuscolor=c["link"], insertcolor=text,
                selectbackground=c["pale"], selectforeground=text)
    for name, back, over, fore, edge in (("TButton", paper, side, text, c["edge"]),
                                         ("Main.TButton", c["blue"], c["blue_over"], ON_FILL, c["blue"]),
                                         ("Danger.TButton", c["danger"], c["danger_over"], ON_FILL, c["danger"])):
        s.configure(name, background=back, foreground=fore, bordercolor=edge, lightcolor=back, darkcolor=back,
                    padding=(px(13), px(6)), relief="raised", borderwidth=1, focuscolor=fore, focusthickness=1)
        s.map(name, relief=[], background=[("disabled", side), ("active", over)], foreground=[("disabled", off)],
              bordercolor=[("disabled", line), ("focus", text)], lightcolor=[("disabled", side), ("active", over)],
              darkcolor=[("disabled", side), ("active", over)])
    s.configure("Link.TButton", background=paper, foreground=c["link"], padding=(px(2), px(2)), borderwidth=0)
    s.map("Link.TButton", background=[("active", paper)], foreground=[("disabled", off), ("active", c["pale_text"])])
    s.configure("Nav.TButton", background=side, foreground=text, anchor="w", padding=(px(14), px(8)), borderwidth=0,
                focuscolor=c["link"])
    s.map("Nav.TButton", background=[("selected", c["pale"]), ("active", line)], foreground=[("selected", c["pale_text"])])
    s.configure("Mini.TButton", background=side, foreground=soft, padding=(px(8), px(4)), borderwidth=0, width=-4)
    s.map("Mini.TButton", background=[("selected", c["pale"]), ("active", line)], foreground=[("selected", c["pale_text"])])
    s.configure("Tab.TButton", background=paper, foreground=soft, padding=(px(10), px(5)), borderwidth=0)
    s.map("Tab.TButton", background=[("selected", c["pale"]), ("active", side)], foreground=[("selected", c["pale_text"])])
    s.configure("TEntry", fieldbackground=paper, foreground=text, bordercolor=c["edge"], padding=px(5))
    s.map("TEntry", bordercolor=[("focus", c["link"])], lightcolor=[("focus", c["link"])])
    s.configure("TCombobox", fieldbackground=paper, foreground=text, background=side, bordercolor=c["edge"], arrowcolor=soft,
                padding=px(5))
    s.map("TCombobox", fieldbackground=[("readonly", paper)], background=[("active", line)],
          bordercolor=[("focus", c["link"])], selectbackground=[("readonly", paper)], selectforeground=[("readonly", text)])
    s.configure("TCheckbutton", background=paper, foreground=text, padding=px(3))
    s.map("TCheckbutton", background=[("active", paper)], foreground=[("disabled", off)])
    s.configure("Vertical.TScrollbar", background=line, troughcolor=paper, bordercolor=paper, arrowcolor=soft, relief="flat")
    s.map("Vertical.TScrollbar", background=[("disabled", paper), ("active", off)])
    draw_ticks(root.ticks)


def draw_ticks(images):
    """Check boxes as pictures: empty, ticked, and both again greyed out. clam draws a cross for a tick."""
    c, n = colors, px(16)
    looks = ((c["edge"], c["paper"], None), (c["blue"], c["blue"], ON_FILL), (c["line"], c["side"], None),
             (c["off"], c["off"], c["paper"]))
    for image, (edge, fill, mark) in zip(images, looks):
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


def system_is_dark():
    """What Windows or macOS is set to. Light when it won't say."""
    try:
        if WIN:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                                r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize") as key:
                return winreg.QueryValueEx(key, "AppsUseLightTheme")[0] == 0
        if MAC:
            return "Dark" in subprocess.run(["defaults", "read", "-g", "AppleInterfaceStyle"], capture_output=True,
                                            text=True, timeout=5).stdout
    except (OSError, subprocess.TimeoutExpired):
        pass
    return False


def use_theme(root, dark):
    """Switch the whole window over, in place, so nothing running or typed is lost."""
    new = DARK if dark else LIGHT
    swap = {colors[role]: new[role] for role in new}
    colors.update(new)
    style(root)
    recolor(root, swap)
    title_bar(root)


def recolor(widget, swap):
    if isinstance(widget, ttk.Combobox):
        # Its list is made by Tk itself, so it isn't among the children.
        popdown = widget.tk.call("ttk::combobox::PopdownWindow", widget)
        widget.tk.call(f"{popdown}.f.l", "configure", "-background", colors["paper"], "-foreground", colors["text"],
                       "-selectbackground", colors["pale"], "-selectforeground", colors["text"])
    elif not isinstance(widget, ttk.Widget):
        for option in ("background", "foreground", "insertbackground", "selectbackground", "selectforeground"):
            if option in widget.keys() and str(widget[option]) in swap:
                widget[option] = swap[str(widget[option])]
        if isinstance(widget, tk.Canvas):
            for item in widget.find_all():
                widget.itemconfigure(item, fill=swap.get(widget.itemcget(item, "fill"), colors["off"]))
    for child in widget.winfo_children():
        recolor(child, swap)


def title_bar(window):
    """The part the system draws. It only matters for looks, so anything that can't do it is left alone."""
    dark = colors["paper"] == DARK["paper"]
    try:
        if WIN:
            import ctypes
            window.update_idletasks()
            handle = ctypes.windll.user32.GetParent(window.winfo_id())
            on = ctypes.c_int(dark)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(handle, 20, ctypes.byref(on), ctypes.sizeof(on))
        elif MAC:
            window.tk.call("::tk::unsupported::MacWindowStyle", "appearance", window, "darkaqua" if dark else "aqua")
    except (AttributeError, OSError, tk.TclError):
        pass


def label(parent, text="", font="TkDefaultFont", color="text", back=None, wrap=False, **more):
    """`color` is one of the names in LIGHT and DARK."""
    out = tk.Label(parent, text=text, font=font, fg=colors[color], bg=back or parent["bg"], justify="left", anchor="w",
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
        self.dot.itemconfigure(self.circle, fill=colors[color])


class Dialog(tk.Toplevel):
    """A window that has to be answered. Escape or closing it means no."""

    def __init__(self, parent, title):
        super().__init__(parent, bg=colors["paper"])
        self.withdraw()
        self.title(title)
        self.transient(parent)
        self.answer = None
        self.body = frame(self)
        self.body.pack(fill="both", expand=True, padx=px(22), pady=(px(20), px(14)))
        self.feet = frame(self, bg=colors["side"])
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
        title_bar(self)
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
