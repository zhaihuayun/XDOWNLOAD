#!/usr/bin/env python3
"""Download high-definition videos from X (Twitter) using yt-dlp."""

from __future__ import annotations

import os
from typing import Any, Callable

import yt_dlp


ProgressCallback = Callable[[dict[str, Any]], None]
LogCallback = Callable[[str], None]


def normalize_proxy(proxy: str | None) -> str | None:
    """Normalize proxy URL; return None if empty."""
    if not proxy:
        return None
    value = proxy.strip()
    if not value:
        return None
    if "://" not in value:
        value = f"http://{value}"
    return value


def download_x_video(
    url: str,
    output_dir: str = "downloads",
    *,
    format_selector: str = "best[ext=mp4]/best",
    proxy: str | None = None,
    cookies_from_browser: str | None = None,
    cookiefile: str | None = None,
    playlist_items: str | None = None,
    progress_callback: ProgressCallback | None = None,
    log_callback: LogCallback | None = None,
) -> str:
    """
    Download the best available quality video from an X/Twitter post URL.
    Returns the absolute path of the output directory.
    """
    os.makedirs(output_dir, exist_ok=True)
    abs_out = os.path.abspath(output_dir)
    proxy = normalize_proxy(proxy)

    def _log(msg: str) -> None:
        if log_callback:
            log_callback(msg)

    def _hook(d: dict[str, Any]) -> None:
        if progress_callback:
            progress_callback(d)
            return
        if d.get("status") == "downloading":
            percent = str(d.get("_percent_str", "N/A")).strip()
            speed = str(d.get("_speed_str", "N/A")).strip()
            eta = str(d.get("_eta_str", "N/A")).strip()
            print(f"\rDownloading... {percent} at {speed} (ETA: {eta})", end="", flush=True)
        elif d.get("status") == "finished":
            print("\nDownload finished, now processing...")

    _log("正在连接 X / 解析视频信息…")
    if proxy:
        _log(f"使用代理: {proxy}")

    ydl_opts: dict[str, Any] = {
        "format": format_selector,
        "outtmpl": os.path.join(output_dir, "%(uploader)s - %(id)s - %(title)s.%(ext)s"),
        "progress_hooks": [_hook],
        "quiet": True,
        "no_warnings": True,
        "writesubtitles": False,
        "writeautomaticsub": False,
        "ignoreerrors": False,
        "noprogress": True,
        "socket_timeout": 30,
        "retries": 3,
        "fragment_retries": 3,
    }

    if proxy:
        ydl_opts["proxy"] = proxy
    if cookies_from_browser:
        ydl_opts["cookiesfrombrowser"] = (cookies_from_browser,)
    if cookiefile:
        ydl_opts["cookiefile"] = cookiefile
    if playlist_items:
        ydl_opts["playlist_items"] = playlist_items

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        if info is None:
            raise RuntimeError("未能获取视频信息，请检查链接是否有效。")

        if "entries" in info:
            titles = []
            for entry in info["entries"] or []:
                if entry:
                    titles.append(entry.get("title") or entry.get("id") or "video")
            title = ", ".join(titles) if titles else (info.get("title") or info.get("id") or "video")
        else:
            title = info.get("title") or info.get("id") or "video"

        _log(f"下载完成: {title}")
        _log(f"保存目录: {abs_out}")
        return abs_out


if __name__ == "__main__":
    import argparse
    import sys

    parser = argparse.ArgumentParser(description="Download HD videos from X/Twitter")
    parser.add_argument("url", help="X or Twitter post URL")
    parser.add_argument("output_dir", nargs="?", default="downloads")
    parser.add_argument(
        "--proxy",
        default=os.environ.get("HTTPS_PROXY")
        or os.environ.get("HTTP_PROXY")
        or os.environ.get("ALL_PROXY"),
        help="Proxy URL, e.g. http://127.0.0.1:7890 or socks5://127.0.0.1:1080",
    )
    args = parser.parse_args()

    try:
        download_x_video(args.url, args.output_dir, proxy=args.proxy, log_callback=print)
    except Exception as exc:  # noqa: BLE001
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
