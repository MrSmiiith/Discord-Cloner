import customtkinter as ctk
import requests, threading, time, base64, io, json
from PIL import Image, ImageDraw

API = "https://discord.com/api/v10"

BG_DARK = "#1e1f22"
BG_MID = "#2b2d31"
BG_LIGHT = "#313338"
BG_INPUT = "#1e1f22"
TEXT = "#dbdee1"
TEXT_MUTED = "#949ba4"
BLURPLE = "#5865f2"
GREEN = "#23a559"
RED = "#f23f43"
YELLOW = "#f0b232"


def api(token, method, path, **kw):
    h = {"Authorization": token, "Content-Type": "application/json"}
    for _ in range(5):
        r = getattr(requests, method)(f"{API}{path}", headers=h, **kw)
        if r.status_code == 429:
            time.sleep(r.json().get("retry_after", 1) + 0.5)
            continue
        if r.status_code == 204:
            return {}
        if r.ok:
            return r.json()
        return None
    return None


def dl_b64(url):
    try:
        r = requests.get(url, timeout=15)
        if r.ok:
            ct = r.headers.get("content-type", "image/png")
            return f"data:{ct};base64,{base64.b64encode(r.content).decode()}"
    except:
        pass
    return None


def map_overwrites(overwrites, role_map):
    out = []
    for ow in overwrites:
        rid = role_map.get(ow["id"], ow["id"]) if ow["type"] == 0 else ow["id"]
        out.append({"id": rid, "type": ow["type"], "allow": ow["allow"], "deny": ow["deny"]})
    return out


def make_circle(img, size=32):
    img = img.resize((size, size), Image.LANCZOS).convert("RGBA")
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size, size), fill=255)
    img.putalpha(mask)
    return img


def load_guild_icon(guild_id, icon_hash, size=32):
    if not icon_hash:
        img = Image.new("RGBA", (size, size), (88, 101, 242, 255))
        return ctk.CTkImage(img, size=(size, size))
    try:
        r = requests.get(f"https://cdn.discordapp.com/icons/{guild_id}/{icon_hash}.png?size=64", timeout=8)
        if r.ok:
            img = make_circle(Image.open(io.BytesIO(r.content)), size)
            return ctk.CTkImage(img, size=(size, size))
    except:
        pass
    img = Image.new("RGBA", (size, size), (88, 101, 242, 255))
    return ctk.CTkImage(img, size=(size, size))


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Discord Server Cloner")
        self.geometry("820x620")
        self.configure(fg_color=BG_DARK)
        self.resizable(False, False)
        ctk.set_appearance_mode("dark")

        self.token = ""
        self.guilds = []
        self.source = None
        self.dest = None
        self.clone_opts = {}
        self.msg_channels = []

        self.frames = {}
        container = ctk.CTkFrame(self, fg_color=BG_DARK)
        container.pack(fill="both", expand=True)

        for F in (TokenPage, ServerPage, OptionsPage, ChannelPickerPage, ClonePage):
            f = F(container, self)
            self.frames[F.__name__] = f
            f.place(relx=0, rely=0, relwidth=1, relheight=1)

        self.show("TokenPage")

    def show(self, name):
        f = self.frames[name]
        f.tkraise()
        if hasattr(f, "on_show"):
            f.on_show()


class TokenPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=BG_DARK)
        self.app = app

        wrap = ctk.CTkFrame(self, fg_color=BG_DARK, width=420)
        wrap.place(relx=0.5, rely=0.42, anchor="center")

        ctk.CTkLabel(wrap, text="Discord Server Cloner", font=("Segoe UI", 24, "bold"),
                      text_color=TEXT).pack(pady=(0, 4))
        ctk.CTkLabel(wrap, text="enter your token to get started", font=("Segoe UI", 13),
                      text_color=TEXT_MUTED).pack(pady=(0, 28))

        ctk.CTkLabel(wrap, text="TOKEN", font=("Segoe UI", 11, "bold"),
                      text_color=TEXT_MUTED, anchor="w").pack(fill="x", padx=2)
        self.entry = ctk.CTkEntry(wrap, height=44, fg_color=BG_INPUT, border_color="#3f4147",
                                   text_color=TEXT, placeholder_text="paste your token here",
                                   placeholder_text_color="#4e5058", font=("Segoe UI", 14),
                                   show="*", border_width=1, corner_radius=4)
        self.entry.pack(fill="x", pady=(4, 16))
        self.entry.bind("<Return>", lambda e: self.connect())

        self.btn = ctk.CTkButton(wrap, text="Login", height=44, fg_color=BLURPLE,
                                  hover_color="#4752c4", font=("Segoe UI", 15, "bold"),
                                  corner_radius=4, command=self.connect)
        self.btn.pack(fill="x")

        self.status = ctk.CTkLabel(wrap, text="", font=("Segoe UI", 12), text_color=RED)
        self.status.pack(pady=(12, 0))

        ctk.CTkLabel(self, text="by MrSmiiith — merzougrayane.com",
                      font=("Segoe UI", 11), text_color="#4e5058").place(relx=0.5, rely=0.95, anchor="center")

    def connect(self):
        tk = self.entry.get().strip()
        if not tk:
            return
        self.btn.configure(text="connecting...", state="disabled")
        self.status.configure(text="")

        def work():
            u = api(tk, "get", "/users/@me")
            if not u:
                self.after(0, lambda: self.btn.configure(text="Login", state="normal"))
                self.after(0, lambda: self.status.configure(text="invalid token, try again"))
                return
            guilds = api(tk, "get", "/users/@me/guilds") or []
            self.app.token = tk
            self.app.guilds = guilds
            self.after(0, lambda: self.btn.configure(text="Login", state="normal"))
            self.after(0, lambda: self.app.show("ServerPage"))

        threading.Thread(target=work, daemon=True).start()


class ServerPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=BG_DARK)
        self.app = app

        top = ctk.CTkFrame(self, fg_color=BG_MID, height=56, corner_radius=0)
        top.pack(fill="x")
        top.pack_propagate(False)
        ctk.CTkLabel(top, text="Select Servers", font=("Segoe UI", 16, "bold"),
                      text_color=TEXT).pack(side="left", padx=20)

        body = ctk.CTkFrame(self, fg_color=BG_DARK)
        body.pack(fill="both", expand=True, padx=32, pady=24)

        left = ctk.CTkFrame(body, fg_color=BG_DARK)
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))
        ctk.CTkLabel(left, text="SOURCE SERVER", font=("Segoe UI", 11, "bold"),
                      text_color=TEXT_MUTED).pack(anchor="w", pady=(0, 6))
        ctk.CTkLabel(left, text="the server you want to copy from", font=("Segoe UI", 11),
                      text_color="#4e5058").pack(anchor="w", pady=(0, 8))
        self.src_list = ctk.CTkScrollableFrame(left, fg_color=BG_MID, corner_radius=8,
                                                scrollbar_button_color="#3f4147")
        self.src_list.pack(fill="both", expand=True)

        right = ctk.CTkFrame(body, fg_color=BG_DARK)
        right.pack(side="right", fill="both", expand=True, padx=(12, 0))
        ctk.CTkLabel(right, text="DESTINATION SERVER", font=("Segoe UI", 11, "bold"),
                      text_color=TEXT_MUTED).pack(anchor="w", pady=(0, 6))
        ctk.CTkLabel(right, text="the server that will be overwritten", font=("Segoe UI", 11),
                      text_color="#4e5058").pack(anchor="w", pady=(0, 8))
        self.dst_list = ctk.CTkScrollableFrame(right, fg_color=BG_MID, corner_radius=8,
                                                scrollbar_button_color="#3f4147")
        self.dst_list.pack(fill="both", expand=True)

        bot = ctk.CTkFrame(self, fg_color=BG_MID, height=64, corner_radius=0)
        bot.pack(fill="x", side="bottom")
        bot.pack_propagate(False)
        ctk.CTkButton(bot, text="Back", width=80, height=36, fg_color="transparent",
                       hover_color="#3f4147", text_color=TEXT, font=("Segoe UI", 13),
                       corner_radius=4, command=lambda: app.show("TokenPage")).pack(side="left", padx=16, pady=14)
        self.next_btn = ctk.CTkButton(bot, text="Continue", width=110, height=36, fg_color=BLURPLE,
                                       hover_color="#4752c4", font=("Segoe UI", 13, "bold"),
                                       corner_radius=4, state="disabled", command=lambda: app.show("OptionsPage"))
        self.next_btn.pack(side="right", padx=16, pady=14)

        self.src_sel = None
        self.dst_sel = None
        self.src_btns = []
        self.dst_btns = []
        self._icons = {}

    def on_show(self):
        for w in self.src_list.winfo_children():
            w.destroy()
        for w in self.dst_list.winfo_children():
            w.destroy()
        self.src_btns.clear()
        self.dst_btns.clear()
        self._icons.clear()
        self.src_sel = None
        self.dst_sel = None
        self.app.source = None
        self.app.dest = None
        self.next_btn.configure(state="disabled")

        for g in self.app.guilds:
            sf = ctk.CTkFrame(self.src_list, fg_color="transparent", height=42)
            sf.pack(fill="x", pady=1, padx=4)
            sf.pack_propagate(False)
            s_icon = ctk.CTkLabel(sf, text="", width=28, height=28, fg_color=BLURPLE,
                                   corner_radius=14)
            s_icon.pack(side="left", padx=(6, 0), pady=7)
            sb = ctk.CTkButton(sf, text=g["name"], height=42, anchor="w",
                                fg_color="transparent", hover_color="#3f4147", text_color=TEXT,
                                font=("Segoe UI", 13), corner_radius=4,
                                command=lambda gid=g["id"]: self.pick_src(gid))
            sb.pack(side="left", fill="x", expand=True)
            sb._gid = g["id"]
            sb._frame = sf
            self.src_btns.append(sb)

            df = ctk.CTkFrame(self.dst_list, fg_color="transparent", height=42)
            df.pack(fill="x", pady=1, padx=4)
            df.pack_propagate(False)
            d_icon = ctk.CTkLabel(df, text="", width=28, height=28, fg_color=BLURPLE,
                                   corner_radius=14)
            d_icon.pack(side="left", padx=(6, 0), pady=7)
            db = ctk.CTkButton(df, text=g["name"], height=42, anchor="w",
                                fg_color="transparent", hover_color="#3f4147", text_color=TEXT,
                                font=("Segoe UI", 13), corner_radius=4,
                                command=lambda gid=g["id"]: self.pick_dst(gid))
            db.pack(side="left", fill="x", expand=True)
            db._gid = g["id"]
            db._frame = df
            self.dst_btns.append(db)

            threading.Thread(target=self._load_icon, args=(g, s_icon, d_icon), daemon=True).start()

    def _load_icon(self, guild, s_lbl, d_lbl):
        icon = load_guild_icon(guild["id"], guild.get("icon"), 28)
        self._icons[guild["id"]] = icon
        self.after(0, lambda: s_lbl.configure(image=icon, text="", fg_color="transparent"))
        self.after(0, lambda: d_lbl.configure(image=icon, text="", fg_color="transparent"))

    def pick_src(self, gid):
        self.src_sel = gid
        self.app.source = gid
        for b in self.src_btns:
            b._frame.configure(fg_color=("#4752c4" if b._gid == gid else "transparent"))
        self._check()

    def pick_dst(self, gid):
        self.dst_sel = gid
        self.app.dest = gid
        for b in self.dst_btns:
            b._frame.configure(fg_color=("#4752c4" if b._gid == gid else "transparent"))
        self._check()

    def _check(self):
        if self.src_sel and self.dst_sel and self.src_sel != self.dst_sel:
            self.next_btn.configure(state="normal")
        else:
            self.next_btn.configure(state="disabled")


class OptionsPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=BG_DARK)
        self.app = app

        top = ctk.CTkFrame(self, fg_color=BG_MID, height=56, corner_radius=0)
        top.pack(fill="x")
        top.pack_propagate(False)
        ctk.CTkLabel(top, text="Clone Options", font=("Segoe UI", 16, "bold"),
                      text_color=TEXT).pack(side="left", padx=20)

        body = ctk.CTkFrame(self, fg_color=BG_DARK)
        body.pack(fill="both", expand=True, padx=40, pady=24)

        ctk.CTkLabel(body, text="what do you want to clone?", font=("Segoe UI", 13),
                      text_color=TEXT_MUTED).pack(anchor="w", pady=(0, 16))

        opts = [
            ("settings", "Server Settings", "name, icon, banner, verification level"),
            ("roles", "Roles", "all roles with permissions and colors"),
            ("channels", "Channels", "categories, text & voice channels, permission overwrites"),
            ("emojis", "Emojis", "all custom emojis including animated"),
            ("messages", "Messages", "last 50 messages per channel via webhooks"),
            ("clean_dest", "Clean Destination First", "wipe all channels, roles, emojis before cloning"),
        ]
        self.checks = {}
        for key, label, desc in opts:
            row = ctk.CTkFrame(body, fg_color=BG_MID, corner_radius=8, height=52)
            row.pack(fill="x", pady=3)
            row.pack_propagate(False)
            var = ctk.BooleanVar(value=True)
            cb = ctk.CTkCheckBox(row, text="", variable=var, width=20, height=20,
                                  fg_color=BLURPLE, hover_color="#4752c4", border_color="#4e5058",
                                  corner_radius=4, border_width=2)
            cb.pack(side="left", padx=(14, 10), pady=14)
            tf = ctk.CTkFrame(row, fg_color="transparent")
            tf.pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(tf, text=label, font=("Segoe UI", 13, "bold"),
                          text_color=TEXT, anchor="w").pack(anchor="w")
            ctk.CTkLabel(tf, text=desc, font=("Segoe UI", 11),
                          text_color=TEXT_MUTED, anchor="w").pack(anchor="w")
            self.checks[key] = var

        bot = ctk.CTkFrame(self, fg_color=BG_MID, height=64, corner_radius=0)
        bot.pack(fill="x", side="bottom")
        bot.pack_propagate(False)
        ctk.CTkButton(bot, text="Back", width=80, height=36, fg_color="transparent",
                       hover_color="#3f4147", text_color=TEXT, font=("Segoe UI", 13),
                       corner_radius=4, command=lambda: app.show("ServerPage")).pack(side="left", padx=16, pady=14)

        bf = ctk.CTkFrame(bot, fg_color="transparent")
        bf.pack(side="right", padx=16, pady=14)
        ctk.CTkButton(bf, text="Select All", width=90, height=36, fg_color="transparent",
                       hover_color="#3f4147", text_color=TEXT_MUTED, font=("Segoe UI", 12),
                       corner_radius=4, command=lambda: self._toggle(True)).pack(side="left", padx=(0, 6))
        ctk.CTkButton(bf, text="Deselect All", width=90, height=36, fg_color="transparent",
                       hover_color="#3f4147", text_color=TEXT_MUTED, font=("Segoe UI", 12),
                       corner_radius=4, command=lambda: self._toggle(False)).pack(side="left", padx=(0, 12))
        ctk.CTkButton(bf, text="Continue", width=120, height=36, fg_color=GREEN,
                       hover_color="#1a8042", font=("Segoe UI", 13, "bold"),
                       corner_radius=4, command=self.next_step).pack(side="left")

    def _toggle(self, val):
        for v in self.checks.values():
            v.set(val)

    def next_step(self):
        opts = {k: v.get() for k, v in self.checks.items()}
        if not any(opts.values()):
            return
        self.app.clone_opts = opts
        if opts.get("messages"):
            self.app.show("ChannelPickerPage")
        else:
            self.app.msg_channels = []
            self.app.show("ClonePage")


class ChannelPickerPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=BG_DARK)
        self.app = app

        top = ctk.CTkFrame(self, fg_color=BG_MID, height=56, corner_radius=0)
        top.pack(fill="x")
        top.pack_propagate(False)
        ctk.CTkLabel(top, text="Select Channels for Messages", font=("Segoe UI", 16, "bold"),
                      text_color=TEXT).pack(side="left", padx=20)

        self.body = ctk.CTkFrame(self, fg_color=BG_DARK)
        self.body.pack(fill="both", expand=True, padx=32, pady=16)

        ctk.CTkLabel(self.body, text="pick which channels to copy messages from (last 50 each)",
                      font=("Segoe UI", 13), text_color=TEXT_MUTED).pack(anchor="w", pady=(0, 12))

        self.loading = ctk.CTkLabel(self.body, text="loading channels...", font=("Segoe UI", 13),
                                     text_color=TEXT_MUTED)

        self.scroll = ctk.CTkScrollableFrame(self.body, fg_color=BG_MID, corner_radius=8,
                                              scrollbar_button_color="#3f4147")
        self.scroll.pack(fill="both", expand=True)

        bot = ctk.CTkFrame(self, fg_color=BG_MID, height=64, corner_radius=0)
        bot.pack(fill="x", side="bottom")
        bot.pack_propagate(False)
        ctk.CTkButton(bot, text="Back", width=80, height=36, fg_color="transparent",
                       hover_color="#3f4147", text_color=TEXT, font=("Segoe UI", 13),
                       corner_radius=4, command=lambda: app.show("OptionsPage")).pack(side="left", padx=16, pady=14)

        bf = ctk.CTkFrame(bot, fg_color="transparent")
        bf.pack(side="right", padx=16, pady=14)
        ctk.CTkButton(bf, text="All", width=70, height=36, fg_color="transparent",
                       hover_color="#3f4147", text_color=TEXT_MUTED, font=("Segoe UI", 12),
                       corner_radius=4, command=lambda: self._toggle(True)).pack(side="left", padx=(0, 4))
        ctk.CTkButton(bf, text="None", width=70, height=36, fg_color="transparent",
                       hover_color="#3f4147", text_color=TEXT_MUTED, font=("Segoe UI", 12),
                       corner_radius=4, command=lambda: self._toggle(False)).pack(side="left", padx=(0, 12))
        ctk.CTkButton(bf, text="Start Clone", width=120, height=36, fg_color=GREEN,
                       hover_color="#1a8042", font=("Segoe UI", 13, "bold"),
                       corner_radius=4, command=self.start).pack(side="left")

        self.ch_vars = {}

    def on_show(self):
        for w in self.scroll.winfo_children():
            w.destroy()
        self.ch_vars.clear()
        self.loading.pack(pady=20)
        threading.Thread(target=self._fetch, daemon=True).start()

    def _fetch(self):
        channels = api(self.app.token, "get", f"/guilds/{self.app.source}/channels") or []
        text_chs = sorted([c for c in channels if c["type"] in (0, 5)], key=lambda c: c.get("position", 0))
        cats = {c["id"]: c["name"] for c in channels if c["type"] == 4}
        self.after(0, lambda: self._render(text_chs, cats))

    def _render(self, channels, cats):
        self.loading.pack_forget()
        current_cat = None
        for ch in channels:
            cat_id = ch.get("parent_id")
            cat_name = cats.get(cat_id, "no category") if cat_id else "no category"
            if cat_name != current_cat:
                current_cat = cat_name
                ctk.CTkLabel(self.scroll, text=cat_name.upper(), font=("Segoe UI", 10, "bold"),
                              text_color=TEXT_MUTED).pack(anchor="w", padx=8, pady=(12, 4))

            var = ctk.BooleanVar(value=True)
            prefix = "#" if ch["type"] == 0 else "📢"
            row = ctk.CTkFrame(self.scroll, fg_color="transparent", height=34)
            row.pack(fill="x", padx=4, pady=1)
            row.pack_propagate(False)
            cb = ctk.CTkCheckBox(row, text=f" {prefix} {ch['name']}", variable=var,
                                  width=20, height=20, fg_color=BLURPLE, hover_color="#4752c4",
                                  border_color="#4e5058", corner_radius=4, border_width=2,
                                  text_color=TEXT, font=("Segoe UI", 13))
            cb.pack(side="left", padx=(8, 0), pady=4)
            if ch.get("topic"):
                ctk.CTkLabel(row, text=ch["topic"][:40], font=("Segoe UI", 11),
                              text_color="#4e5058").pack(side="right", padx=8)
            self.ch_vars[ch["id"]] = var

    def _toggle(self, val):
        for v in self.ch_vars.values():
            v.set(val)

    def start(self):
        selected = [cid for cid, var in self.ch_vars.items() if var.get()]
        if not selected:
            return
        self.app.msg_channels = selected
        self.app.show("ClonePage")


class ClonePage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=BG_DARK)
        self.app = app

        top = ctk.CTkFrame(self, fg_color=BG_MID, height=56, corner_radius=0)
        top.pack(fill="x")
        top.pack_propagate(False)
        self.title_lbl = ctk.CTkLabel(top, text="Cloning...", font=("Segoe UI", 16, "bold"),
                                       text_color=TEXT)
        self.title_lbl.pack(side="left", padx=20)

        body = ctk.CTkFrame(self, fg_color=BG_DARK)
        body.pack(fill="both", expand=True, padx=20, pady=(16, 8))

        self.progress = ctk.CTkProgressBar(body, fg_color="#3f4147", progress_color=BLURPLE,
                                            height=6, corner_radius=3)
        self.progress.pack(fill="x", pady=(0, 12))
        self.progress.set(0)

        self.log = ctk.CTkTextbox(body, fg_color=BG_INPUT, text_color=TEXT_MUTED,
                                   font=("Cascadia Code", 12), corner_radius=8,
                                   border_width=1, border_color="#3f4147", wrap="word",
                                   state="disabled")
        self.log.pack(fill="both", expand=True)

        self.log.tag_config("success", foreground=GREEN)
        self.log.tag_config("error", foreground=RED)
        self.log.tag_config("warn", foreground=YELLOW)
        self.log.tag_config("info", foreground=TEXT_MUTED)

        bot = ctk.CTkFrame(self, fg_color=BG_MID, height=64, corner_radius=0)
        bot.pack(fill="x", side="bottom")
        bot.pack_propagate(False)
        self.done_btn = ctk.CTkButton(bot, text="Done", width=100, height=36, fg_color=BLURPLE,
                                       hover_color="#4752c4", font=("Segoe UI", 13, "bold"),
                                       corner_radius=4, state="disabled",
                                       command=lambda: app.show("TokenPage"))
        self.done_btn.pack(side="right", padx=16, pady=14)

        self.phases = 0

    def on_show(self):
        self.title_lbl.configure(text="Cloning...")
        self.done_btn.configure(state="disabled")
        self.progress.set(0)
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        self.log.configure(state="disabled")
        self.phases = 0
        threading.Thread(target=self.run_clone, daemon=True).start()

    def write(self, msg, tag="info"):
        def _w():
            self.log.configure(state="normal")
            ts = time.strftime("%H:%M:%S")
            self.log.insert("end", f"[{ts}] {msg}\n", tag)
            self.log.see("end")
            self.log.configure(state="disabled")
        self.after(0, _w)

    def bump(self):
        self.phases += 1
        val = min(0.95, self.phases / 6)
        self.after(0, lambda: self.progress.set(val))

    def run_clone(self):
        try:
            self._clone()
        except Exception as e:
            self.write(f"fatal error: {e}", "error")
        self.after(0, lambda: self.progress.set(1.0))
        self.after(0, lambda: self.title_lbl.configure(text="Clone Complete"))
        self.after(0, lambda: self.done_btn.configure(state="normal"))

    def _clone(self):
        token = self.app.token
        src, dst = self.app.source, self.app.dest
        opts = self.app.clone_opts

        self.write("fetching source server...")
        sg = api(token, "get", f"/guilds/{src}?with_counts=true")
        if not sg:
            return self.write("cant access source server", "error")
        self.write("fetching destination server...")
        dg = api(token, "get", f"/guilds/{dst}?with_counts=true")
        if not dg:
            return self.write("cant access destination server", "error")

        if opts.get("clean_dest"):
            self.write("wiping destination server...")
            for c in (api(token, "get", f"/guilds/{dst}/channels") or []):
                api(token, "delete", f"/channels/{c['id']}")
                time.sleep(0.3)
            for r in (api(token, "get", f"/guilds/{dst}/roles") or []):
                if r["id"] != dst and not r.get("managed"):
                    api(token, "delete", f"/guilds/{dst}/roles/{r['id']}")
                    time.sleep(0.3)
            for e in (api(token, "get", f"/guilds/{dst}/emojis") or []):
                api(token, "delete", f"/guilds/{dst}/emojis/{e['id']}")
                time.sleep(0.3)
            self.write("destination wiped", "success")
            self.bump()

        if opts.get("settings"):
            self.write("cloning server settings...")
            patch = {k: sg[k] for k in ["name", "verification_level", "default_message_notifications",
                     "explicit_content_filter", "afk_timeout", "system_channel_flags"] if k in sg}
            if sg.get("icon"):
                img = dl_b64(f"https://cdn.discordapp.com/icons/{src}/{sg['icon']}.png?size=512")
                if img: patch["icon"] = img
            if sg.get("banner"):
                img = dl_b64(f"https://cdn.discordapp.com/banners/{src}/{sg['banner']}.png?size=1024")
                if img: patch["banner"] = img
            api(token, "patch", f"/guilds/{dst}", json=patch)
            self.write("server settings done", "success")
            self.bump()

        role_map = {}
        self.write("cloning roles...")
        src_roles = api(token, "get", f"/guilds/{src}/roles") or []
        ev_src = next((r for r in src_roles if r["name"] == "@everyone"), None)
        if ev_src:
            ev_dst = next((r for r in (api(token, "get", f"/guilds/{dst}/roles") or [])
                          if r["name"] == "@everyone"), None)
            if ev_dst:
                api(token, "patch", f"/guilds/{dst}/roles/{ev_dst['id']}",
                    json={"permissions": ev_src["permissions"]})
                role_map[ev_src["id"]] = ev_dst["id"]
                self.write("  + @everyone synced")
        other_roles = sorted([r for r in src_roles if r["name"] != "@everyone"],
                            key=lambda r: r["position"], reverse=True)
        for r in other_roles:
            payload = {
                "name": r["name"], "permissions": str(r["permissions"]),
                "color": r["color"], "hoist": r["hoist"], "mentionable": r["mentionable"],
            }
            if r.get("icon"):
                ricon = dl_b64(f"https://cdn.discordapp.com/role-icons/{r['id']}/{r['icon']}.png?size=128")
                if ricon: payload["icon"] = ricon
            if r.get("unicode_emoji"):
                payload["unicode_emoji"] = r["unicode_emoji"]
            nr = api(token, "post", f"/guilds/{dst}/roles", json=payload)
            if nr:
                role_map[r["id"]] = nr["id"]
                self.write(f"  + {r['name']}")
            time.sleep(0.4)
        self.write(f"roles done ({len(role_map)})", "success")
        self.bump()

        cat_map, ch_map = {}, {}
        if opts.get("channels"):
            self.write("cloning channels...")
            sch = api(token, "get", f"/guilds/{src}/channels") or []

            for cat in sorted([c for c in sch if c["type"] == 4], key=lambda c: c["position"]):
                ow = map_overwrites(cat.get("permission_overwrites", []), role_map)
                p = {"name": cat["name"], "type": 4, "position": cat["position"],
                     "permission_overwrites": ow}
                if cat.get("nsfw"): p["nsfw"] = cat["nsfw"]
                nc = api(token, "post", f"/guilds/{dst}/channels", json=p)
                if nc:
                    cat_map[cat["id"]] = nc["id"]
                    self.write(f"  + {cat['name']} ({len(ow)} overwrites)")
                time.sleep(0.4)

            for ch in sorted([c for c in sch if c["type"] != 4], key=lambda c: c["position"]):
                ow = map_overwrites(ch.get("permission_overwrites", []), role_map)
                p = {"name": ch["name"], "type": ch["type"], "position": ch["position"],
                     "permission_overwrites": ow}
                if ch.get("topic"): p["topic"] = ch["topic"]
                if ch.get("nsfw"): p["nsfw"] = ch["nsfw"]
                if ch.get("rate_limit_per_user"): p["rate_limit_per_user"] = ch["rate_limit_per_user"]
                if ch.get("bitrate"): p["bitrate"] = min(ch["bitrate"], 96000)
                if ch.get("user_limit"): p["user_limit"] = ch["user_limit"]
                if ch.get("default_auto_archive_duration"): p["default_auto_archive_duration"] = ch["default_auto_archive_duration"]
                if ch.get("default_thread_rate_limit_per_user"): p["default_thread_rate_limit_per_user"] = ch["default_thread_rate_limit_per_user"]
                pid = cat_map.get(ch.get("parent_id"))
                if pid: p["parent_id"] = pid
                nc = api(token, "post", f"/guilds/{dst}/channels", json=p)
                if nc:
                    ch_map[ch["id"]] = nc["id"]
                    self.write(f"  + #{ch['name']} ({len(ow)} overwrites)")
                time.sleep(0.4)
            self.write(f"channels done ({len(cat_map)} categories, {len(ch_map)} channels)", "success")
            self.bump()

        if opts.get("emojis"):
            self.write("cloning emojis...")
            count = 0
            for e in (api(token, "get", f"/guilds/{src}/emojis") or []):
                ext = "gif" if e.get("animated") else "png"
                img = dl_b64(f"https://cdn.discordapp.com/emojis/{e['id']}.{ext}?size=128")
                if img:
                    r = api(token, "post", f"/guilds/{dst}/emojis", json={"name": e["name"], "image": img})
                    if r:
                        count += 1
                        self.write(f"  + :{e['name']}:")
                time.sleep(0.8)
            self.write(f"emojis done ({count})", "success")
            self.bump()

        if opts.get("messages"):
            selected = set(self.app.msg_channels)
            self.write(f"cloning messages ({len(selected)} channels selected)...")
            sch = api(token, "get", f"/guilds/{src}/channels") or []
            for ch in [c for c in sch if c["type"] in (0, 5) and c["id"] in selected]:
                did = ch_map.get(ch["id"])
                if not did:
                    continue
                msgs = api(token, "get", f"/channels/{ch['id']}/messages?limit=50")
                if not msgs:
                    continue
                msgs.reverse()
                wh = api(token, "post", f"/channels/{did}/webhooks", json={"name": "cloner"})
                if not wh:
                    continue
                wh_url = f"https://discord.com/api/webhooks/{wh['id']}/{wh['token']}"
                for m in msgs:
                    if not m.get("content") and not m.get("embeds") and not m.get("attachments"):
                        continue
                    body = {"username": m["author"].get("username", "Unknown")}
                    if m["author"].get("avatar"):
                        body["avatar_url"] = f"https://cdn.discordapp.com/avatars/{m['author']['id']}/{m['author']['avatar']}.png"
                    if m.get("content"): body["content"] = m["content"][:2000]
                    if m.get("embeds"): body["embeds"] = m["embeds"][:10]
                    if m.get("attachments"):
                        urls = " ".join(a["url"] for a in m["attachments"][:5])
                        body["content"] = (body.get("content", "") + "\n" + urls).strip()[:2000]
                    requests.post(wh_url, json=body)
                    time.sleep(0.6)
                api(token, "delete", f"/webhooks/{wh['id']}/{wh['token']}")
                self.write(f"  #{ch['name']} ({len(msgs)} msgs)")
                time.sleep(0.3)
            self.write("messages done", "success")
            self.bump()

        self.write("")
        self.write("clone complete!", "success")


if __name__ == "__main__":
    App().mainloop()
