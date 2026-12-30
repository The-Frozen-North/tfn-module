"""The control panel window: buttons for building, running and setting up the server."""
import os
import queue
import subprocess
import sys
import threading
import time
import tkinter as tk
import traceback
import webbrowser
from tkinter import ttk

import config
import core
from widgets import (AMBER, AMBER_PALE, BLUE, GREEN, GREEN_PALE, LINE, OFF, PAPER, RED, RED_PALE, SIDE, SOFT, TEXT,
                     Dialog, Status, button, confirm, enable, frame, label, px, row, set_up, sharp_on_windows)

DOCKER_PAGE = "https://www.docker.com/products/docker-desktop/"


class Panel(tk.Tk):
    def __init__(self):
        super().__init__(className="TFN control panel")
        self.title("The Frozen North control panel")
        set_up(self)
        self.geometry(f"{px(1000)}x{px(740)}")
        self.minsize(px(960), px(640))
        self.events = queue.Queue()
        self.job = None
        self.job_title, self.job_note, self.job_start = "", "", 0
        self.now, self.module, self.version, self.sent = core.Status(), None, None, []
        self.scanned = False
        self.look_again = threading.Event()
        self.server_log = None

        self.side = frame(self, bg=SIDE)
        self.side.pack(side="left", fill="y")
        tk.Frame(self, bg=LINE, width=1).pack(side="left", fill="y")
        self.main = frame(self)
        self.main.pack(side="left", fill="both", expand=True)
        self.build_docker_bar()
        self.pages_area = frame(self.main)
        self.pages_area.pack(fill="x", padx=px(28), pady=(px(22), px(16)))
        self.build_log()
        self.pages, self.nav = {}, {}
        self.build_side()
        self.open_page("Dev server")

        self.protocol("WM_DELETE_WINDOW", self.leave)
        threading.Thread(target=self.watch, daemon=True).start()
        self.after(50, self.tick)
        self.render()

    # Layout

    def build_side(self):
        label(self.side, "The Frozen North", "TfnHead").pack(anchor="w", padx=px(16), pady=(px(22), px(14)))
        for page in (DevPage, SeedPage, LivePage, SettingsPage, ToolsPage):
            self.pages[page.name] = page(self)
            b = button(self.side, page.name, lambda n=page.name: self.open_page(n), "Nav.TButton")
            b.pack(fill="x", padx=px(8), pady=1)
            self.nav[page.name] = b
        self.docker_status = Status(self.side)
        self.docker_status.pack(side="bottom", anchor="w", padx=px(16), pady=px(16))
        tk.Frame(self.side, bg=SIDE, width=px(196), height=1).pack(side="bottom")

    def build_docker_bar(self):
        self.docker_bar = frame(self.main, bg=AMBER_PALE)
        self.docker_text = label(self.docker_bar, color=TEXT)
        self.docker_text.pack(side="left", padx=(px(28), px(12)), pady=px(10))
        self.docker_button = button(self.docker_bar, "", lambda: None)
        self.docker_button.pack(side="right", padx=px(28), pady=px(8))

    def build_log(self):
        bottom = frame(self.main)
        bottom.pack(fill="both", expand=True)
        tk.Frame(bottom, bg=LINE, height=1).pack(fill="x")
        self.bar = frame(bottom, bg=SIDE)
        self.bar_stop = button(self.bar, "Stop", self.stop_job)
        self.bar_text = label(self.bar)
        self.bar_text.pack(side="left", fill="x", expand=True, padx=px(28), pady=px(10))
        self.bar.bind("<Configure>", lambda e: self.bar_text.configure(wraplength=max(px(200), e.width - px(150))))

        head = self.log_head = frame(bottom)
        head.pack(fill="x", padx=px(18), pady=(px(6), 0))
        self.log_tabs = {}
        for name in ("Activity", "Server log"):
            self.log_tabs[name] = button(head, name, lambda n=name: self.show_log(n), "Tab.TButton")
            self.log_tabs[name].pack(side="left")
        button(head, "Copy", self.copy_log, "Link.TButton").pack(side="right", padx=px(8))
        body = frame(bottom)
        body.pack(fill="both", expand=True, padx=(px(28), px(10)), pady=(px(4), px(12)))
        self.logs = {}
        for name in self.log_tabs:
            box = frame(body)
            text = tk.Text(box, height=6, wrap="word", bg=PAPER, fg=TEXT, font="TfnMono", relief="flat", padx=0, pady=0,
                           highlightthickness=0, borderwidth=0, state="disabled", cursor="arrow", spacing1=px(1))
            bar = ttk.Scrollbar(box, command=text.yview)
            text.configure(yscrollcommand=bar.set)
            bar.pack(side="right", fill="y")
            text.pack(side="left", fill="both", expand=True)
            self.logs[name] = (box, text)
        self.show_log("Activity")

    def open_page(self, name):
        for key, page in self.pages.items():
            page.pack_forget()
            self.nav[key].state(["selected" if key == name else "!selected"])
        self.pages[name].pack(fill="x", anchor="n")
        self.page = self.pages[name]
        self.page.opened()
        self.look_again.set()

    # Log

    def show_log(self, name):
        for key, (box, _) in self.logs.items():
            box.pack_forget()
            self.log_tabs[key].state(["selected" if key == name else "!selected"])
        self.logs[name][0].pack(fill="both", expand=True)
        self.log_shown = name

    def write_log(self, name, lines):
        text = self.logs[name][1]
        at_end = text.yview()[1] > 0.99
        text.configure(state="normal")
        text.insert("end", "\n".join(lines) + "\n")
        extra = int(text.index("end").split(".")[0]) - 5000
        if extra > 0:
            text.delete("1.0", f"{extra}.0")
        text.configure(state="disabled")
        if at_end:
            text.see("end")

    def copy_log(self):
        self.clipboard_clear()
        self.clipboard_append(self.logs[self.log_shown][1].get("1.0", "end").strip())

    def follow_server(self):
        """Keep the Server log tab on whichever of our servers is running."""
        server = self.now.live or self.now.dev
        if not server or (self.server_log and self.server_log[0] == server.id):
            return
        if self.server_log:
            core.kill(self.server_log[1])
        process = subprocess.Popen([core.docker(), "logs", "-f", "--tail", "1000", server.id], stdin=subprocess.DEVNULL,
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace",
                                   **core.hidden())
        self.server_log = (server.id, process)

        def read():
            for line in process.stdout:
                self.events.put(("server", core.plain(line.rstrip())))
            process.wait()
        self.write_log("Server log", [f"--- {'live' if self.now.live else server.kind} server ---"])
        threading.Thread(target=read, daemon=True).start()

    # Jobs

    @property
    def busy(self):
        return self.job is not None

    def start(self, title, work):
        """Run work(job) in the background. What it returns is shown when it's done."""
        if self.busy:
            return
        self.job = job = core.Job(lambda line: self.events.put(("log", line)), lambda text: self.events.put(("note", text)))
        self.job_title, self.job_note, self.job_start = title, "", time.time()
        self.show_log("Activity")

        def run():
            try:
                result = ("done", "good", work(job) or "Done.")
            except core.Stopped:
                result = ("done", "stopped", f"{title}: stopped.")
            except core.Problem as problem:
                result = ("done", "bad", str(problem))
            except Exception:
                self.events.put(("log", traceback.format_exc()))
                result = ("done", "bad", "Something went wrong in the panel itself. The details are in the log.")
            self.events.put(result)
        threading.Thread(target=run, daemon=True).start()
        self.show_bar()
        self.render()

    def stop_job(self):
        if self.job:
            self.job_title = "Stopping"
            self.job_note = ""
            self.job.stop()

    def show_bar(self, kind=None, text=""):
        """The strip above the log: what's running, or how the last thing went."""
        back = {"good": GREEN_PALE, "bad": RED_PALE}.get(kind, SIDE)
        self.bar.configure(bg=back)
        if self.busy:
            seconds = int(time.time() - self.job_start)
            note = f", {self.job_note}" if self.job_note else ""
            text = f"{self.job_title}{note}  {seconds // 60}:{seconds % 60:02}"
            self.bar_stop.pack(side="right", padx=px(28), pady=px(6))
        else:
            self.bar_stop.pack_forget()
        self.bar_text.configure(bg=back, text=text)
        self.bar.pack(fill="x", before=self.log_head)

    # Keeping up with what's going on

    def watch(self):
        """Background thread: what's running, and what state the module is in."""
        turn = 0
        while True:
            try:
                self.events.put(("status", core.status()))
                self.events.put(("module", core.module_state(), core.sent_scripts()))
                if turn % 5 == 0 or self.look_again.is_set():
                    self.events.put(("version", core.source_version()))
            except Exception:
                self.events.put(("log", traceback.format_exc()))
            turn += 1
            self.look_again.clear()
            self.look_again.wait(3)

    def tick(self):
        # Booked first, so one mistake in here can't freeze the window for good.
        self.after(100, self.tick)
        lines, server, changed = [], [], False
        try:
            while True:
                event, *data = self.events.get_nowait()
                if event == "log":
                    lines.append(data[0])
                elif event == "server":
                    server.append(data[0])
                elif event == "note":
                    self.job_note = data[0]
                else:
                    changed = True
                    if event == "done":
                        self.job = None
                        lines.append(data[1])
                        self.show_bar(*data)
                        self.look_again.set()
                        self.page.opened()
                    elif event == "status":
                        self.now = data[0]
                        self.follow_server()
                    elif event == "module":
                        self.module, self.sent = data
                        self.scanned = True
                    elif event == "version":
                        self.version = data[0]
        except queue.Empty:
            pass
        if lines:
            self.write_log("Activity", lines)
        if server:
            self.write_log("Server log", server)
        if self.busy:
            self.show_bar()
        if changed:
            self.render()

    def render(self):
        self.render_docker()
        self.page.render()

    def render_docker(self):
        state = self.now.docker
        text, color = {"checking": ("Checking Docker", OFF), "ok": ("Docker is running", GREEN),
                       "off": ("Docker is off", RED), "missing": ("Docker isn't installed", RED),
                       "windows": ("Docker needs a switch", AMBER)}[state]
        self.docker_status.show(text, color)
        help_text, action, command = {
            "missing": ("Docker isn't installed. The server runs inside it, so install Docker Desktop first.",
                        "Get Docker Desktop", lambda: webbrowser.open(DOCKER_PAGE)),
            "off": ("Docker isn't running, so the server can't start. You can still build.", "Start Docker", self.start_docker),
            "windows": ("Docker is set to Windows containers. Right-click its tray icon and choose \"Switch to Linux "
                        "containers\".", "", None)}.get(state, ("", "", None))
        if help_text:
            self.docker_text.configure(text=help_text)
            self.docker_bar.pack(fill="x", before=self.pages_area)
            if action:
                self.docker_button.configure(text=action, command=command)
                self.docker_button.pack(side="right", padx=px(28), pady=px(8))
            else:
                self.docker_button.pack_forget()
        else:
            self.docker_bar.pack_forget()

    def start_docker(self):
        try:
            core.open_docker_desktop()
            self.write_log("Activity", ["Starting Docker Desktop. It can take a minute."])
        except core.Problem as problem:
            self.show_bar("bad", str(problem))

    def leave(self):
        if self.busy and not confirm(self, f"{self.job_title} isn't finished",
                                     "Closing the window stops it.", "Stop and close", danger=True):
            return
        if self.job:
            self.job.stop()
            limit = time.time() + 40    # a stopped seed run tidies up after itself
            while self.job and time.time() < limit:
                self.update()
                time.sleep(0.05)
        if self.server_log:
            core.kill(self.server_log[1])
        self.destroy()


class Page(tk.Frame):
    name = ""

    def __init__(self, panel):
        super().__init__(panel.pages_area, bg=PAPER)
        self.panel = panel
        self.build()

    def title(self, about):
        label(self, self.name, "TfnTitle").pack(anchor="w")
        label(self, about, color=SOFT, wrap=True).pack(anchor="w", pady=(px(4), px(14)))

    def section(self, text, top=20):
        label(self, text, "TfnHead").pack(anchor="w", pady=(px(top), px(6)))

    def opened(self):
        pass

    def render(self):
        pass


def server_status(status, now, server, off="Stopped"):
    if now.docker == "checking":
        status.show("Checking", OFF)
    elif not server:
        status.show(off, OFF)
    elif now.ready:
        status.show(f"Running. Direct Connect to 127.0.0.1:{core.PORT}", GREEN)
    else:
        status.show("Starting", AMBER)


class DevPage(Page):
    name = "Dev server"

    def build(self):
        self.title("Your own copy to test on. It isn't in the public server list.")
        self.status = Status(self)
        self.status.pack(anchor="w")
        bar = frame(self)
        bar.pack(anchor="w", pady=(px(10), 0))
        self.go = button(bar, "Start", self.start, "Main.TButton")
        self.again = button(bar, "Restart", self.start)
        self.stop = button(bar, "Stop", lambda: self.panel.start("Stopping the dev server", core.stop_dev))
        row(bar, self.go, self.again, self.stop)
        label(self, "It keeps running when you close this window.", color=SOFT).pack(anchor="w", pady=(px(8), 0))

        self.section("Module", 24)
        self.module = label(self)
        self.module.pack(anchor="w")
        bar = frame(self)
        bar.pack(anchor="w", pady=(px(10), 0))
        self.full = button(bar, "Build full module", self.build_full)
        self.quick = button(bar, "Build quick module...", self.build_quick)
        row(bar, self.full, self.quick)
        label(self, "A quick module has only the areas you pick, so it starts in seconds.", color=SOFT).pack(
            anchor="w", pady=(px(8), 0))

    def render(self):
        p, now, module = self.panel, self.panel.now, self.panel.module
        running = now.dev is not None and now.dev.kind == "dev"
        if now.dev and not running:
            self.status.show("Seeding is using the server. See the Seeding page.", AMBER)
        elif now.live:
            self.status.show("The live server is running here and uses the same port. Stop it first.", AMBER)
        elif now.other:
            self.status.show(f"Another server is using port {core.PORT}. Stop it first.", AMBER)
        else:
            server_status(self.status, now, now.dev)
        free = not p.busy
        blocked = now.live or now.other or (now.dev and not running)
        self.go.configure(text="Start" if module or not p.scanned else "Build and start")
        enable(self.go, free and now.docker == "ok" and not running and not blocked)
        enable(self.again, free and running)
        enable(self.stop, free and running)
        enable(self.full, free and not (now.dev and not running))
        enable(self.quick, free and not (now.dev and not running))
        self.module.configure(**module_text(p))

    def start(self):
        if self.panel.module:
            self.panel.start("Starting the dev server", core.start_dev)
        else:
            self.panel.start("Building the full module", self.build_and_start)

    @staticmethod
    def build_and_start(job):
        core.build_full(job)
        return core.start_dev(job)

    def rebuild(self, title, build):
        """The running server has the module file open, so it stops for a build and starts again after."""
        running = self.panel.now.dev is not None
        if running and not confirm(self.panel, "Stop the dev server to build?",
                                   "It has to stop while the module is built. It starts again afterwards.",
                                   "Build and restart"):
            return

        def work(job):
            if running:
                core.stop_dev(job)
            built = build(job)
            return f"{built} {core.start_dev(job)}" if running else built
        self.panel.start(title, work)

    def build_full(self):
        self.rebuild("Building the full module", core.build_full)

    def build_quick(self):
        areas = AreaPicker(self.panel).pick()
        if areas is not None:
            self.rebuild("Building the quick module", lambda job: core.build_quick(job, areas))


def module_text(panel):
    module = panel.module
    if not panel.scanned:
        return {"text": "Checking", "fg": SOFT}
    if not module:
        return {"text": "Not built yet. The first build takes a few minutes, later ones only do what changed.", "fg": TEXT}
    what = f"Full module, all {module.total} areas." if module.full else \
        f"Quick module, {module.areas} of {module.total} areas."
    if not module.current:
        return {"text": f"{what} Files in src have changed since it was built.", "fg": AMBER}
    return {"text": f"{what} Up to date.", "fg": TEXT}


class AreaPicker(Dialog):
    def __init__(self, panel):
        super().__init__(panel, "Build a quick module")
        import dev_module
        self.names = core.area_names()
        always = {ref for ref in self.names if ref.startswith("_")} | {dev_module.entry_area()}
        self.chosen = {ref for ref in dev_module.saved_selection() if ref in self.names} - always
        self.always = len(always)
        self.names = {ref: name.replace("_PREFAB_", "Prefab: ") for ref, name in self.names.items() if ref not in always}
        label(self.body, "Which areas do you need?", "TfnHead").pack(anchor="w")
        label(self.body, "Doors to areas you leave out won't work, and their people and quests are missing.",
              color=SOFT, wraplength=px(520)).pack(anchor="w", pady=(px(4), px(10)))
        self.find = tk.StringVar()
        self.find.trace_add("write", lambda *a: self.fill())
        top = frame(self.body)
        top.pack(fill="x")
        label(top, "Find").pack(side="left", padx=(0, px(10)))
        entry = ttk.Entry(top, textvariable=self.find)
        entry.pack(side="left", fill="x", expand=True)
        box = frame(self.body)
        box.pack(fill="both", expand=True, pady=(px(8), px(8)))
        self.list = ttk.Treeview(box, columns=("ref",), height=13, selectmode="browse")
        self.list.heading("#0", text="Area", anchor="w")
        self.list.heading("ref", text="File name", anchor="w")
        self.list.column("#0", width=px(390))
        self.list.column("ref", width=px(140), stretch=False)
        bar = ttk.Scrollbar(box, command=self.list.yview)
        self.list.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        self.list.pack(side="left", fill="both", expand=True)
        self.list.bind("<ButtonRelease-1>", lambda e: self.toggle(self.list.identify_row(e.y)))
        self.list.bind("<space>", lambda e: self.toggle(self.list.focus()))
        entry.bind("<Down>", lambda e: self.list.focus_set())
        self.count = label(self.body, color=SOFT)
        self.count.pack(anchor="w")
        self.ok = self.buttons("Build", command=lambda: self.close(sorted(self.chosen)))
        self.entry = entry
        self.fill()

    def fill(self):
        words = self.find.get().lower().split()
        self.list.delete(*self.list.get_children())
        order = sorted(self.names.items(), key=lambda a: (a[0] not in self.chosen, a[1].startswith("Prefab"), a[1].lower()))
        for ref, name in order:
            if all(w in f"{name} {ref}".lower() for w in words):
                self.list.insert("", "end", iid=ref, text=f"  {name}", values=(ref,), image=self.tick(ref))
        self.say()

    def tick(self, ref):
        return self.master.ticks[1 if ref in self.chosen else 0]

    def toggle(self, ref):
        if ref:
            self.chosen ^= {ref}
            self.list.item(ref, image=self.tick(ref))
            self.say()

    def say(self):
        self.count.configure(text=f"{len(self.chosen)} picked, plus the start area and {self.always - 1} system areas.")
        enable(self.ok, bool(self.chosen))

    def pick(self):
        return self.show(self.entry)


SEEDS = [
    ("SEED_TREASURES", "Loot", "loot items were added, removed or changed"),
    ("SEED_SPAWNS", "Traps", "a trapped area was added or reshaped"),
    ("SEED_AREA_CONNECTIONS", "Area distances", "an area or a door between areas changed"),
    ("SEED_PRETTIFY_PLACEABLES", "Decoration", "tiles changed in a decorated area"),
    ("SEED_TREASUREMAPS", "Treasure maps", "tiles or the level changed in an area with maps"),
    ("SEED_SPELLBOOKS", "Caster spellbooks", "spell weights changed"),
]


class SeedPage(Page):
    name = "Seeding"

    def build(self):
        self.title("Works out loot, traps and maps ahead of time and saves them in seeded_database for you to commit.")
        grid = frame(self)
        grid.pack(anchor="w")
        label(grid, "Seed", "TfnBold").grid(row=0, column=0, sticky="w")
        label(grid, "Needed when", "TfnBold").grid(row=0, column=1, sticky="w", padx=(px(26), 0))
        self.ticks = {}
        on = core.stages_in_source()
        for i, (key, name, when) in enumerate(SEEDS, 1):
            self.ticks[key] = tk.BooleanVar(self, on[key])
            ttk.Checkbutton(grid, text=name, variable=self.ticks[key], command=self.render).grid(row=i, column=0, sticky="w")
            label(grid, when, color=SOFT).grid(row=i, column=1, sticky="w", padx=(px(26), 0))
        label(self, "Areas that haven't changed are skipped, so a normal run takes minutes. From nothing, decoration takes "
                    "about 40 minutes and treasure maps about 4 hours.", color=SOFT, wrap=True).pack(anchor="w", pady=(px(10), 0))
        bar = frame(self)
        bar.pack(anchor="w", pady=(px(14), 0))
        self.go = button(bar, "Start seeding", self.start, "Main.TButton")
        self.stop = button(bar, "Stop", self.stop_seeding)
        row(bar, self.go, self.stop)
        label(self, "Keep this window open until it's done. If you stop early, seeded_database stays as it was.",
              color=SOFT, wrap=True).pack(anchor="w", pady=(px(10), 0))

    def ready(self):
        module = self.panel.module
        return module and module.full and module.current

    def render(self):
        p = self.panel
        self.go.configure(text="Start seeding" if self.ready() or not p.scanned else "Build and seed")
        enable(self.go, not p.busy and p.now.docker == "ok" and not p.now.live and not p.now.other and p.scanned
               and any(v.get() for v in self.ticks.values()))
        # A seed server this window didn't start, from the Linux script or before a crash.
        stray = p.now.dev is not None and p.now.dev.kind == "seed" and not p.busy
        enable(self.stop, stray or (p.busy and p.job_title == "Seeding"))

    def start(self):
        if self.panel.now.dev and not confirm(self.panel, "Stop the running server to seed?",
                                              "Seeding uses the dev server's place, so that one has to stop.", "Stop and seed"):
            return
        stages, ready = [k for k, v in self.ticks.items() if v.get()], self.ready()

        def work(job):
            if not ready:
                core.stop_dev(job)
                core.build_full(job)
            return core.seed(job, stages)
        self.panel.start("Seeding", work)

    def stop_seeding(self):
        if self.panel.busy:
            self.panel.stop_job()
        else:
            self.panel.start("Stopping the seed server", core.stop_dev)


class LivePage(Page):
    name = "Live server"

    def build(self):
        self.title("The server players join. Use this on the computer that hosts it.")
        self.status = Status(self)
        self.status.pack(anchor="w")
        self.version = label(self, color=SOFT)
        self.version.pack(anchor="w", pady=(px(6), 0))
        self.pull = tk.BooleanVar(self, True)
        self.pull_box = ttk.Checkbutton(self, text="Get the latest code from GitHub first", variable=self.pull)
        bar = frame(self)
        bar.pack(anchor="w", pady=(px(10), 0))
        self.go = button(bar, "Build and start...", self.update_server, "Main.TButton")
        self.again = button(bar, "Restart...", self.restart)
        self.stop = button(bar, "Stop...", self.stop_server)
        self.setup = button(bar, "Set up the live server", self.open_settings, "Main.TButton")
        row(bar, self.go, self.again, self.stop)
        self.bar = bar
        label(self, "Build and start puts the current code on the server. The old version keeps running until the build has "
                    "worked. Restart only applies changed settings.", color=SOFT, wrap=True).pack(anchor="w", pady=(px(12), 0))
        label(self, "Characters and everything players have saved are left alone.", color=SOFT).pack(anchor="w", pady=(px(4), 0))

    def render(self):
        p, now = self.panel, self.panel.now
        ready = config.live_is_set_up(core.ROOT)
        if now.dev:
            self.status.show("The dev server is running here and uses the same port. Stop it first.", AMBER)
        elif now.other:
            self.status.show(f"Another server is using port {core.PORT}. Stop it first.", AMBER)
        else:
            server_status(self.status, now, now.live, "Stopped" if ready else "Not set up on this computer")
        self.version.configure(text=self.version_text())
        for w in (self.go, self.again, self.stop):
            w.pack_forget()
        self.setup.pack_forget()
        row(self.bar, *((self.go, self.again, self.stop) if ready else (self.setup,)))
        free = not p.busy and now.docker == "ok" and not now.dev and not now.other
        enable(self.go, free)
        enable(self.again, free and (core.LIVE / "modules" / "TFN.mod").exists())
        enable(self.stop, not p.busy and now.live is not None)
        if ready and p.version:
            self.pull_box.pack(anchor="w", pady=(px(10), 0), before=self.bar)
        else:
            self.pull_box.pack_forget()

    def version_text(self):
        if not self.panel.version:
            return "Git isn't available here, so the code can't be updated from this window."
        branch, commit, changed = self.panel.version
        text = f"This folder is on {branch}, commit {commit}"
        if changed:
            text += f", with {changed} file{'s' if changed != 1 else ''} not committed. Those go live too"
        return text + "."

    def kicked(self):
        return "\n\nPlayers are disconnected." if self.panel.now.live else ""

    def update_server(self):
        pull = self.pull.get() and self.panel.version is not None
        text = f"{self.version_text()}\n\nThis replaces the live module, the override files and the six seeded databases." \
               f"\n\nIf this update changes saved data, back up server/servervault and server/database first.{self.kicked()}"
        if confirm(self.panel, "Put this version on the live server?", text, "Build and start", danger=True):
            self.panel.start("Updating the live server", lambda job: core.update_live(job, pull))

    def restart(self):
        if confirm(self.panel, "Restart the live server?", "It starts again with the same module." + self.kicked(),
                   "Restart", danger=True):
            self.panel.start("Restarting the live server", core.restart_live)

    def stop_server(self):
        if confirm(self.panel, "Stop the live server?", "Players are disconnected, and nobody can join until you start it.",
                   "Stop", danger=True):
            self.panel.start("Stopping the live server", core.stop_live)

    def open_settings(self):
        self.panel.pages["Settings"].show("Live server")
        self.panel.open_page("Settings")


DIFFICULTY = ["Easy", "Normal", "Hardcore rules", "Very difficult"]


class SettingsPage(Page):
    name = "Settings"

    def build(self):
        label(self, self.name, "TfnTitle").pack(anchor="w")
        tabs = frame(self)
        tabs.pack(anchor="w", pady=(px(10), px(12)))
        self.tabs, self.forms = {}, {"Dev server": self.dev_form(), "Game rules": self.rules_form(),
                                     "Live server": self.live_form()}
        for name in self.forms:
            self.tabs[name] = button(tabs, name, lambda n=name: self.show(n), "Tab.TButton")
            self.tabs[name].pack(side="left", padx=(0, px(4)))
        foot = frame(self)
        self.foot = foot
        self.save_button = button(foot, "Save", self.save, "Main.TButton")
        self.save_button.pack(side="left")
        self.saved = label(foot, color=SOFT)
        self.saved.pack(side="left", padx=px(12))
        self.show("Dev server")

    def show(self, name):
        self.shown = name
        for key, form in self.forms.items():
            form.pack_forget()
            self.tabs[key].state(["selected" if key == name else "!selected"])
        self.foot.pack_forget()
        self.forms[name].pack(fill="x")
        self.foot.pack(fill="x", pady=(px(16), 0))
        self.saved.configure(text="", fg=SOFT)
        self.load()

    # The three forms

    def form(self, about):
        f = frame(self)
        label(f, about, color=SOFT, wrap=True).pack(anchor="w", pady=(0, px(10)))
        f.grid_area = frame(f)
        f.grid_area.pack(anchor="w")
        f.values = {}
        return f

    def field(self, form, key, text, at, kind="text", width=19, choices=(), hint=""):
        grid, (r, c) = form.grid_area, at
        pad = (px(28) if c else 0, 0)
        if kind == "check":
            var = tk.BooleanVar(self)
            w = ttk.Checkbutton(grid, text=text, variable=var)
            w.grid(row=r, column=c * 2, columnspan=2, sticky="w", padx=pad, pady=px(3))
        else:
            var = tk.StringVar(self)
            label(grid, text).grid(row=r, column=c * 2, sticky="w", padx=pad, pady=px(4))
            cell = frame(grid)
            cell.grid(row=r, column=c * 2 + 1, sticky="w", padx=(px(12), 0), pady=px(4))
            if kind == "choice":
                w = ttk.Combobox(cell, textvariable=var, values=choices, state="readonly", width=width - 2)
            else:
                w = ttk.Entry(cell, textvariable=var, width=width, show="\u2022" if kind == "secret" else "")
            if kind == "secret":
                # Show what's typed only while you're in the field.
                w.bind("<FocusIn>", lambda e: w.configure(show=""))
                w.bind("<FocusOut>", lambda e: w.configure(show="\u2022"))
            w.pack(side="left")
            if hint:
                label(cell, hint, color=SOFT).pack(side="left", padx=px(12))
        form.values[key] = var

    def dev_form(self):
        f = self.form("Only for the dev server on this computer. Kept in .env, which isn't in git.")
        self.field(f, "dm_password", "DM password", (0, 0))
        self.field(f, "decoration", "Show decoration (starts a few seconds slower)", (1, 0), "check")
        return f

    def rules_form(self):
        f = self.form("Every server uses these, the live one too. They're in config/common.env, so commit the change.")
        self.field(f, "NWN_MAXCLIENTS", "Most players online", (0, 0), width=8)
        self.field(f, "NWN_MINLEVEL", "Lowest level", (1, 0), width=8)
        self.field(f, "NWN_MAXLEVEL", "Highest level", (2, 0), width=8, hint="The module is balanced for 12.")
        self.field(f, "NWN_DIFFICULTY", "Difficulty", (3, 0), "choice", 20, DIFFICULTY)
        self.field(f, "NWN_ONEPARTY", "Everyone is in one party", (4, 0), "check")
        self.field(f, "NWN_PAUSEANDPLAY", "Players can pause the game", (5, 0), "check")
        button(f, "Open common.env for the plugin switches", lambda: self.open_file(core.ROOT / "config" / "common.env"),
               "Link.TButton").pack(anchor="w", pady=(px(8), 0))
        return f

    def live_form(self):
        f = self.form("Kept in the server folder on this computer, which isn't in git.")
        self.field(f, "name", "Server name", (0, 0))
        self.field(f, "public", "Show in the public server list", (0, 1), "check")
        self.field(f, "dm_password", "DM password", (1, 0), "secret")
        self.field(f, "player_password", "Player password", (1, 1), "secret")
        self.field(f, "admin_name", "Developer", (2, 0))
        self.field(f, "admin_key", "CD key", (2, 1))
        self.field(f, "admin2_name", "Second developer", (3, 0))
        self.field(f, "admin2_key", "CD key", (3, 1))
        self.field(f, "webhook", "Discord webhook", (4, 0), "secret")
        self.field(f, "bug_webhook", "Bug reports webhook", (4, 1), "secret")
        label(f, "A developer is a player name with its CD key. Leave the player password empty to let anyone in.",
              color=SOFT, wrap=True).pack(anchor="w", pady=(px(8), 0))
        return f

    # Loading and saving

    def load(self):
        form = self.forms[self.shown]
        if self.shown == "Dev server":
            values = config.dev_settings(core.ROOT)
        elif self.shown == "Game rules":
            values = config.rules(core.ROOT)
            level = values["NWN_DIFFICULTY"]
            values["NWN_DIFFICULTY"] = DIFFICULTY[int(level) - 1] if level in ("1", "2", "3", "4") else ""
            for key in ("NWN_ONEPARTY", "NWN_PAUSEANDPLAY"):
                values[key] = values[key] == "1"
        else:
            values = config.live_settings(core.ROOT)
        for key, var in form.values.items():
            var.set(values[key])

    def save(self):
        values = {key: var.get() for key, var in self.forms[self.shown].values.items()}
        now, running = self.panel.now, None
        try:
            if self.shown == "Dev server":
                config.save_dev_settings(core.ROOT, values)
                running = now.dev
            elif self.shown == "Game rules":
                values["NWN_DIFFICULTY"] = str(DIFFICULTY.index(values["NWN_DIFFICULTY"]) + 1) \
                    if values["NWN_DIFFICULTY"] in DIFFICULTY else ""
                for key in ("NWN_ONEPARTY", "NWN_PAUSEANDPLAY"):
                    values[key] = str(int(values[key]))
                config.save_rules(core.ROOT, values)
                running = now.dev or now.live
            else:
                config.save_live_settings(core.ROOT, values)
                running = now.live
        except (ValueError, OSError) as error:
            self.saved.configure(text=str(error), fg=RED)
            return
        self.load()
        self.saved.configure(text="Saved. Restart the server to use it." if running else "Saved.", fg=GREEN)

    def open_file(self, path):
        try:
            core.open_path(path)
        except (core.Problem, OSError) as problem:
            self.saved.configure(text=str(problem), fg=RED)


class ToolsPage(Page):
    name = "Tools"

    def build(self):
        self.title("For editing the module.")
        self.section("Moonglow Toolset", 0)
        bar = frame(self)
        bar.pack(anchor="w")
        self.moonglow = button(bar, "Open Moonglow", lambda: self.panel.start("Opening Moonglow", core.open_moonglow))
        self.newer = button(bar, "Get the newest version", lambda: self.panel.start(
            "Updating Moonglow", lambda job: core.open_moonglow(job, update=True)))
        row(bar, self.moonglow, self.newer)
        self.about = label(self, color=SOFT)
        self.about.pack(anchor="w", pady=(px(6), 0))

        self.section("Try one script")
        bar = frame(self)
        bar.pack(anchor="w")
        self.script = tk.StringVar(self)
        self.script.trace_add("write", lambda *a: self.render())
        entry = ttk.Entry(bar, textvariable=self.script, width=22)
        entry.bind("<Return>", lambda e: self.check.invoke())
        self.check = button(bar, "Check that it compiles", lambda: self.run("Checking", core.check_script))
        self.send = button(bar, "Send to the dev server", lambda: self.run("Sending", core.send_script))
        row(bar, entry, self.check, self.send)
        label(self, "Sending puts the script on the running server without a build or a restart.", color=SOFT).pack(
            anchor="w", pady=(px(6), 0))
        slot = frame(self, height=1)
        slot.pack(anchor="w")
        self.sent_row = frame(slot)
        self.sent = label(self.sent_row)
        self.clear = button(self.sent_row, "Clear", self.clear_sent, "Link.TButton")
        self.sent.pack(side="left")
        self.clear.pack(side="left", padx=px(8))

        self.section("Folders")
        bar = frame(self)
        bar.pack(anchor="w")
        row(bar, *(button(bar, text, lambda p=path: self.open(p)) for text, path in (
            ("Module source", core.SRC), ("Dev server", core.BUILD), ("Dev server logs", core.BUILD / "logs"),
            ("Live server", core.LIVE))))

    def render(self):
        p = self.panel
        for w in (self.moonglow, self.newer):
            enable(w, not p.busy)
        self.about.configure(text="It edits src directly. Build the module to see your changes in the game."
                             if core.moonglow().exists() else "The first time, this downloads it from GitHub.")
        named = bool(self.script.get().strip())
        enable(self.check, not p.busy and named)
        enable(self.send, not p.busy and named and p.now.dev is not None and p.now.dev.kind == "dev")
        if p.sent:
            shown = ", ".join(p.sent[:4]) + (f" and {len(p.sent) - 4} more" if len(p.sent) > 4 else "")
            self.sent.configure(text=f"On the server in place of the module's own: {shown}.")
            self.sent_row.pack()
        else:
            self.sent_row.pack_forget()
        enable(self.clear, not p.busy)

    def run(self, title, work):
        name = self.script.get()
        self.panel.start(f"{title} {name.strip()}", lambda job: work(job, name))

    def clear_sent(self):
        core.clear_sent_scripts()
        self.panel.look_again.set()

    def open(self, path):
        try:
            core.open_path(path)
        except (core.Problem, OSError) as problem:
            self.panel.show_bar("bad", str(problem))


def only_one():
    """Two panels building at once would trip over each other. Returns the lock, or None if there's another."""
    core.BUILD.mkdir(exist_ok=True)
    lock = open(core.BUILD / "control-panel.lock", "a")
    try:
        if core.WIN:
            import msvcrt
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        lock.close()
        return None
    return lock


def main():
    from tkinter import messagebox
    os.chdir(core.ROOT)
    sys.path.insert(1, str(core.ROOT / "tools"))    # dev_module
    lock = only_one()
    sharp_on_windows()
    if not lock:
        tk.Tk().withdraw()
        messagebox.showinfo("The Frozen North control panel", "The control panel is already open.")
        return
    try:
        panel = Panel()
    except Exception:
        # Started without a console, so a crash here would otherwise show nothing at all.
        messagebox.showerror("The Frozen North control panel", traceback.format_exc()[-1500:])
        raise
    panel.mainloop()
