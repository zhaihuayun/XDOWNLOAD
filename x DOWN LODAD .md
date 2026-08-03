Write me a Python program that can download high-definition videos from X.
请为我编写一个 Python 程序，能够从 X 平台下载高清视频。

已经思考 9 秒

Yes, you can do this with yt-dlp (the actively maintained fork of youtube-dl). It has excellent support for X (Twitter) and downloads the highest-quality MP4 rendition available by default.
是的，你可以使用 yt-dlp 来实现这一点（yt-dlp 是 youtube-dl 的一个持续维护的分支版本）。该工具对 X 平台有很好的支持，而且默认情况下会下载质量最高的 MP4 格式视频。1. Install the required package
1. 安装所需的软件包。bash

pip install -U yt-dlp

(Optional but recommended: also install ffmpeg so any needed remuxing works cleanly.)
（可选但建议安装：同时安装 ffmpeg，这样在需要进行重新编码处理时，一切都能顺利进行。）2. Simple Python script
2. 简单的 Python 脚本python

#!/usr/bin/env python3
"""
Download high-definition videos from X (Twitter) using yt-dlp.
"""

import os
import sys
import yt_dlp
def download_x_video(url: str, output_dir: str = "downloads") -> None:
    """
    Download the best available quality video from an X/Twitter post URL.
    """
    os.makedirs(output_dir, exist_ok=True)

    ydl_opts = {
        # Prefer the best single-file MP4 (X usually serves complete MP4s)
        "format": "best[ext=mp4]/best",
        # Nice filename: uploader - id - title.ext
        "outtmpl": os.path.join(output_dir, "%(uploader)s - %(id)s - %(title)s.%(ext)s"),
        # Progress display
        "progress_hooks": [progress_hook],
        # Quiet-ish but still show progress
        "quiet": False,
        "no_warnings": False,
        # Useful extras
        "writesubtitles": False,
        "writeautomaticsub": False,
        "ignoreerrors": False,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            title = info.get("title") or info.get("id") or "video"
            print(f"\n✓ Successfully downloaded: {title}")
            print(f"  Saved in: {os.path.abspath(output_dir)}")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
def progress_hook(d):
    if d["status"] == "downloading":
        percent = d.get("_percent_str", "N/A").strip()
        speed = d.get("_speed_str", "N/A").strip()
        eta = d.get("_eta_str", "N/A").strip()
        print(f"\rDownloading... {percent} at {speed} (ETA: {eta})", end="", flush=True)
    elif d["status"] == "finished":
        print("\nDownload finished, now processing...")
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python download_x_video.py <X_or_Twitter_URL> [output_directory]")
        print('Example: python download_x_video.py "https://x.com/user/status/1234567890"')
        sys.exit(1)

    url = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "downloads"
    download_x_video(url, output_dir)

How to use it
如何使用它bash

python download_x_video.py "https://x.com/username/status/1234567890123456789"

or with a custom folder:
或者使用自定义文件夹：bash

python download_x_video.py "https://x.com/username/status/1234567890123456789" my_videos

Useful extras
实用的小贴士/有用的一些额外功能List available qualities first (run in terminal):
先列出所有可用的品质选项（在终端中运行）：bash

yt-dlp -F "https://x.com/username/status/1234567890"

Force a specific format (edit the script or pass options):
强制使用特定格式（编辑脚本或设置相关选项）：python

"format": "best[height<=1080][ext=mp4]/best[ext=mp4]/best",

Sensitive / age-restricted / logged-in-only posts
敏感内容/仅限特定年龄群体查看/需登录后才能查看的帖子
Add cookies from your browser:
从浏览器中添加 Cookie：python

"cookiesfrombrowser": ("chrome",),   # or "firefox", "edge", etc.

or export cookies to a file and use "cookiefile": "cookies.txt"
或者将 Cookie 导出到文件中，然后使用“cookiefile”: “cookies.txt”来读取这些 Cookie。.Multiple videos in one post
一个帖子里包含多个视频
yt-dlp treats them as a small playlist. Use --playlist-items 1 (or 2, 3…) on the command line, or set "playlist_items": "1" in the options.
yt-dlp 将它们视为一个小型播放列表。可以在命令行中使用--playlist-items 1（或 2、3 等），或者在选项中设置“playlist_items”: “1”。Important notes
重要提示/注意事项Both x.com and twitter.com URLs work.
x.com 和 twitter.com 这两个网址都可以正常使用。
yt-dlp usually picks the highest-resolution progressive MP4 that X serves (often 720p–1080p; higher when available).
yt-dlp 通常会选择 X 平台提供的分辨率最高的渐进式 MP4 格式视频（通常是 720p 到 1080p；如果有更高分辨率的视频，也会被选中）。
Respect X’s Terms of Service and copyright law. Only download content you have the right to download/keep.
请遵守 X 的服务条款和版权法。请只下载那些您有权下载/保存的内容。
Keep yt-dlp updated (pip install -U yt-dlp) because X changes its endpoints occasionally.
请确保 yt-dlp 保持最新版本（使用 pip install -U yt-dlp 来更新），因为 X 会不时更改其接口地址。

This is the most reliable and actively maintained solution for high-definition X video downloads in Python.
这是 Python 环境下用于下载高清 X 视频最可靠、维护最完善的解决方案。

