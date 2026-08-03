#!/usr/bin/env python3
"""好看下载 — X (Twitter) 高清视频下载图形界面。"""

from __future__ import annotations

import os
import re
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from download_x_video import download_x_video

_PERCENT_RE = re.compile(r"([\d.]+)\s*%")

APP_TITLE = "好看下载"
DEFAULT_DIR = str(Path(__file__).resolve().parent / "downloads")
DEFAULT_PROXY = (
    os.environ.get("HTTPS_PROXY")
    or os.environ.get("HTTP_PROXY")
    or os.environ.get("ALL_PROXY")
    or "http://10.201.13.96:8080"
)
X_URL_RE = re.compile(
    r"^https?://(www\.)?(x\.com|twitter\.com)/.+",
    re.IGNORECASE,
)

# 视觉方向：深夜墨蓝 + 暖琥珀强调，避免紫渐变/奶油风
COLORS = {
    "bg": "#0f1419",
    "panel": "#1a2332",
    "input": "#243044",
    "text": "#e7ecf3",
    "muted": "#8b9bb4",
    "accent": "#e8a54b",
    "accent_hover": "#f0b96a",
    "ok": "#3ecf8e",
    "err": "#e85d5d",
    "border": "#2e3d52",
}


class XDownloaderApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("760x620")
        self.minsize(680, 560)
        self.configure(bg=COLORS["bg"])

        self._downloading = False
        self._build_style()
        self._build_ui()

    def _build_style(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("Root.TFrame", background=COLORS["bg"])
        style.configure("Panel.TFrame", background=COLORS["panel"])
        style.configure(
            "Title.TLabel",
            background=COLORS["bg"],
            foreground=COLORS["text"],
            font=("Segoe UI", 20, "bold"),
        )
        style.configure(
            "Sub.TLabel",
            background=COLORS["bg"],
            foreground=COLORS["muted"],
            font=("Segoe UI", 10),
        )
        style.configure(
            "Field.TLabel",
            background=COLORS["panel"],
            foreground=COLORS["muted"],
            font=("Segoe UI", 9),
        )
        style.configure(
            "Status.TLabel",
            background=COLORS["bg"],
            foreground=COLORS["muted"],
            font=("Segoe UI", 9),
        )
        style.configure(
            "Accent.TButton",
            background=COLORS["accent"],
            foreground="#1a1208",
            font=("Segoe UI", 11, "bold"),
            padding=(16, 10),
            borderwidth=0,
        )
        style.map(
            "Accent.TButton",
            background=[("active", COLORS["accent_hover"]), ("disabled", "#5a4a30")],
            foreground=[("disabled", "#2a2218")],
        )
        style.configure(
            "Ghost.TButton",
            background=COLORS["input"],
            foreground=COLORS["text"],
            font=("Segoe UI", 9),
            padding=(10, 6),
            borderwidth=0,
        )
        style.map("Ghost.TButton", background=[("active", COLORS["border"])])
        style.configure(
            "Download.Horizontal.TProgressbar",
            troughcolor=COLORS["input"],
            background=COLORS["accent"],
            bordercolor=COLORS["border"],
            lightcolor=COLORS["accent"],
            darkcolor=COLORS["accent"],
            thickness=16,
        )
        style.configure(
            "TCombobox",
            fieldbackground=COLORS["input"],
            background=COLORS["input"],
            foreground=COLORS["text"],
            arrowcolor=COLORS["text"],
            bordercolor=COLORS["border"],
            lightcolor=COLORS["border"],
            darkcolor=COLORS["border"],
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", COLORS["input"])],
            foreground=[("readonly", COLORS["text"])],
            selectbackground=[("readonly", COLORS["input"])],
            selectforeground=[("readonly", COLORS["text"])],
        )
        style.configure(
            "TCheckbutton",
            background=COLORS["panel"],
            foreground=COLORS["text"],
            font=("Segoe UI", 9),
        )
        style.map(
            "TCheckbutton",
            background=[("active", COLORS["panel"])],
            foreground=[("active", COLORS["text"])],
        )

    def _build_ui(self) -> None:
        root = ttk.Frame(self, style="Root.TFrame", padding=24)
        root.pack(fill=tk.BOTH, expand=True)

        ttk.Label(root, text=APP_TITLE, style="Title.TLabel").pack(anchor=tk.W)
        ttk.Label(
            root,
            text="粘贴 x.com / twitter.com 链接，下载最高画质 MP4",
            style="Sub.TLabel",
        ).pack(anchor=tk.W, pady=(4, 18))

        panel = ttk.Frame(root, style="Panel.TFrame", padding=18)
        panel.pack(fill=tk.X)

        # URL
        ttk.Label(panel, text="视频链接", style="Field.TLabel").pack(anchor=tk.W)
        self.url_var = tk.StringVar()
        url_entry = tk.Entry(
            panel,
            textvariable=self.url_var,
            bg=COLORS["input"],
            fg=COLORS["text"],
            insertbackground=COLORS["text"],
            relief=tk.FLAT,
            font=("Consolas", 11),
            highlightthickness=1,
            highlightbackground=COLORS["border"],
            highlightcolor=COLORS["accent"],
        )
        url_entry.pack(fill=tk.X, pady=(6, 14), ipady=8)
        url_entry.focus_set()

        # Output dir
        ttk.Label(panel, text="保存目录", style="Field.TLabel").pack(anchor=tk.W)
        dir_row = ttk.Frame(panel, style="Panel.TFrame")
        dir_row.pack(fill=tk.X, pady=(6, 14))
        self.dir_var = tk.StringVar(value=DEFAULT_DIR)
        dir_entry = tk.Entry(
            dir_row,
            textvariable=self.dir_var,
            bg=COLORS["input"],
            fg=COLORS["text"],
            insertbackground=COLORS["text"],
            relief=tk.FLAT,
            font=("Consolas", 10),
            highlightthickness=1,
            highlightbackground=COLORS["border"],
            highlightcolor=COLORS["accent"],
        )
        dir_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=6)
        ttk.Button(dir_row, text="浏览", style="Ghost.TButton", command=self._browse_dir).pack(
            side=tk.LEFT, padx=(8, 0)
        )

        # Options row
        opt_row = ttk.Frame(panel, style="Panel.TFrame")
        opt_row.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(opt_row, text="画质", style="Field.TLabel").pack(side=tk.LEFT)
        self.quality_var = tk.StringVar(value="最高 (MP4)")
        quality = ttk.Combobox(
            opt_row,
            textvariable=self.quality_var,
            values=["最高 (MP4)", "最高 1080p", "最高 720p"],
            state="readonly",
            width=14,
        )
        quality.pack(side=tk.LEFT, padx=(8, 20))

        ttk.Label(opt_row, text="Cookie 浏览器", style="Field.TLabel").pack(side=tk.LEFT)
        self.cookie_var = tk.StringVar(value="不使用")
        cookie = ttk.Combobox(
            opt_row,
            textvariable=self.cookie_var,
            values=["不使用", "chrome", "edge", "firefox"],
            state="readonly",
            width=10,
        )
        cookie.pack(side=tk.LEFT, padx=(8, 0))

        # Proxy
        proxy_row = ttk.Frame(panel, style="Panel.TFrame")
        proxy_row.pack(fill=tk.X, pady=(8, 0))
        self.proxy_enabled = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            proxy_row,
            text="使用代理",
            variable=self.proxy_enabled,
            style="TCheckbutton",
        ).pack(side=tk.LEFT)
        self.proxy_var = tk.StringVar(value=DEFAULT_PROXY)
        proxy_entry = tk.Entry(
            proxy_row,
            textvariable=self.proxy_var,
            bg=COLORS["input"],
            fg=COLORS["text"],
            insertbackground=COLORS["text"],
            relief=tk.FLAT,
            font=("Consolas", 10),
            highlightthickness=1,
            highlightbackground=COLORS["border"],
            highlightcolor=COLORS["accent"],
        )
        proxy_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0), ipady=4)

        # Playlist item
        pl_row = ttk.Frame(panel, style="Panel.TFrame")
        pl_row.pack(fill=tk.X, pady=(8, 0))
        ttk.Label(pl_row, text="多视频帖（可选序号，如 1 或 1,2）", style="Field.TLabel").pack(
            side=tk.LEFT
        )
        self.playlist_var = tk.StringVar()
        pl_entry = tk.Entry(
            pl_row,
            textvariable=self.playlist_var,
            bg=COLORS["input"],
            fg=COLORS["text"],
            insertbackground=COLORS["text"],
            relief=tk.FLAT,
            font=("Consolas", 10),
            width=12,
            highlightthickness=1,
            highlightbackground=COLORS["border"],
            highlightcolor=COLORS["accent"],
        )
        pl_entry.pack(side=tk.LEFT, padx=(10, 0), ipady=4)

        # Actions
        action = ttk.Frame(root, style="Root.TFrame")
        action.pack(fill=tk.X, pady=(18, 8))
        self.download_btn = ttk.Button(
            action,
            text="开始下载",
            style="Accent.TButton",
            command=self._start_download,
        )
        self.download_btn.pack(side=tk.LEFT)
        ttk.Button(
            action,
            text="打开目录",
            style="Ghost.TButton",
            command=self._open_dir,
        ).pack(side=tk.LEFT, padx=(10, 0))

        self.progress = ttk.Progressbar(
            root,
            style="Download.Horizontal.TProgressbar",
            mode="determinate",
            maximum=100,
        )
        self.progress.pack(fill=tk.X, pady=(4, 6), ipady=2)

        self.status_var = tk.StringVar(value="就绪")
        ttk.Label(root, textvariable=self.status_var, style="Status.TLabel").pack(anchor=tk.W)

        # Log
        ttk.Label(root, text="日志", style="Sub.TLabel").pack(anchor=tk.W, pady=(14, 4))
        log_frame = tk.Frame(root, bg=COLORS["panel"], highlightthickness=1, highlightbackground=COLORS["border"])
        log_frame.pack(fill=tk.BOTH, expand=True)
        self.log_text = tk.Text(
            log_frame,
            bg=COLORS["panel"],
            fg=COLORS["text"],
            insertbackground=COLORS["text"],
            relief=tk.FLAT,
            font=("Consolas", 10),
            wrap=tk.WORD,
            state=tk.DISABLED,
            padx=10,
            pady=8,
        )
        scroll = ttk.Scrollbar(log_frame, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=scroll.set)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.bind("<Return>", lambda _e: self._start_download())

    def _browse_dir(self) -> None:
        path = filedialog.askdirectory(initialdir=self.dir_var.get() or DEFAULT_DIR)
        if path:
            self.dir_var.set(path)

    def _open_dir(self) -> None:
        path = self.dir_var.get().strip() or DEFAULT_DIR
        os.makedirs(path, exist_ok=True)
        os.startfile(path)  # type: ignore[attr-defined]

    def _append_log(self, msg: str) -> None:
        self.log_text.configure(state=tk.NORMAL)
        self.log_text.insert(tk.END, msg + "\n")
        self.log_text.see(tk.END)
        self.log_text.configure(state=tk.DISABLED)

    def _format_selector(self) -> str:
        q = self.quality_var.get()
        if q == "最高 1080p":
            return "best[height<=1080][ext=mp4]/best[ext=mp4]/best"
        if q == "最高 720p":
            return "best[height<=720][ext=mp4]/best[ext=mp4]/best"
        return "best[ext=mp4]/best"

    def _start_download(self) -> None:
        if self._downloading:
            return

        url = self.url_var.get().strip()
        out_dir = self.dir_var.get().strip() or DEFAULT_DIR

        if not url:
            messagebox.showwarning(APP_TITLE, "请先粘贴视频链接。")
            return
        if not X_URL_RE.match(url):
            messagebox.showwarning(
                APP_TITLE,
                "链接格式不正确。\n请使用 https://x.com/... 或 https://twitter.com/... 链接。",
            )
            return

        cookie_choice = self.cookie_var.get()
        cookies_from_browser = None if cookie_choice == "不使用" else cookie_choice
        playlist = self.playlist_var.get().strip() or None
        proxy = self.proxy_var.get().strip() if self.proxy_enabled.get() else None
        if self.proxy_enabled.get() and not proxy:
            messagebox.showwarning(APP_TITLE, "已勾选代理，请填写代理地址。")
            return

        self._downloading = True
        self.download_btn.configure(state=tk.DISABLED)
        self._set_busy_progress(True)
        self.status_var.set("解析链接中…")
        self._append_log(f"开始: {url}")
        if proxy:
            self._append_log(f"代理: {proxy}")

        def worker() -> None:
            err_msg: str | None = None
            try:
                def on_progress(d: dict) -> None:
                    status = d.get("status")
                    if status == "downloading":
                        percent = self._extract_percent(d)
                        speed = str(d.get("_speed_str", "") or "").strip()
                        eta = str(d.get("_eta_str", "") or "").strip()
                        downloaded = d.get("downloaded_bytes") or 0
                        self.after(
                            0,
                            lambda p=percent, s=speed, e=eta, b=downloaded: self._update_progress(
                                p, s, e, b
                            ),
                        )
                    elif status == "finished":
                        self.after(0, lambda: self.status_var.set("处理中…"))

                def on_log(msg: str) -> None:
                    self.after(0, lambda m=msg: self._append_log(m))

                download_x_video(
                    url,
                    out_dir,
                    format_selector=self._format_selector(),
                    proxy=proxy,
                    cookies_from_browser=cookies_from_browser,
                    playlist_items=playlist,
                    progress_callback=on_progress,
                    log_callback=on_log,
                )
            except Exception as exc:  # noqa: BLE001
                err_msg = str(exc)

            if err_msg is None:
                self.after(0, self._on_success)
            else:
                self.after(0, lambda m=err_msg: self._on_error(m))

        threading.Thread(target=worker, daemon=True).start()

    @staticmethod
    def _extract_percent(d: dict) -> float | None:
        total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
        downloaded = d.get("downloaded_bytes") or 0
        if total:
            return downloaded * 100.0 / total
        raw = str(d.get("_percent_str", "") or "").strip()
        match = _PERCENT_RE.search(raw)
        if match:
            try:
                return float(match.group(1))
            except ValueError:
                return None
        return None

    def _set_busy_progress(self, busy: bool) -> None:
        if busy:
            self.progress.configure(mode="indeterminate")
            self.progress.start(12)
        else:
            self.progress.stop()
            self.progress.configure(mode="determinate", value=0)

    def _update_progress(
        self,
        percent: float | None,
        speed: str,
        eta: str,
        downloaded: int = 0,
    ) -> None:
        if percent is not None:
            if str(self.progress.cget("mode")) != "determinate":
                self.progress.stop()
                self.progress.configure(mode="determinate", maximum=100)
            self.progress.configure(value=max(0.0, min(100.0, percent)))
            parts = [f"{percent:.1f}%"]
        else:
            # 未知总大小时保持滚动条，并显示已下载字节
            if str(self.progress.cget("mode")) != "indeterminate":
                self._set_busy_progress(True)
            if downloaded:
                mb = downloaded / (1024 * 1024)
                parts = [f"已下载 {mb:.1f} MB"]
            else:
                parts = ["下载中…"]

        if speed:
            parts.append(speed)
        if eta and eta not in {"N/A", "Unknown"}:
            parts.append(f"ETA {eta}")
        self.status_var.set(" · ".join(parts))

    def _reset_ui(self) -> None:
        self._downloading = False
        self.download_btn.configure(state=tk.NORMAL)
        self._set_busy_progress(False)

    def _on_success(self) -> None:
        self._reset_ui()
        self.progress.configure(mode="determinate", value=100)
        self.status_var.set("完成")
        self._append_log("✓ 下载成功")
        messagebox.showinfo(APP_TITLE, f"下载完成！\n文件保存在:\n{self.dir_var.get()}")

    def _on_error(self, err: str) -> None:
        self._reset_ui()
        self.status_var.set("失败")
        self._append_log(f"✗ 错误: {err}")
        # 常见超时提示更友好
        tip = err
        if "timed out" in err.lower() or "timeout" in err.lower():
            tip = (
                f"{err}\n\n"
                "连接 X API 超时。请检查网络/代理后重试；"
                "敏感内容可尝试选择 Cookie 浏览器。"
            )
        messagebox.showerror(APP_TITLE, f"下载失败:\n{tip}")


def main() -> None:
    app = XDownloaderApp()
    app.mainloop()


if __name__ == "__main__":
    main()
