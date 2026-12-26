# Our own downloader, used by both browsers. Files go to the Downloads folder.
import re
import shutil
import threading
from pathlib import Path
from urllib.parse import unquote, urlparse
from urllib.request import Request, urlopen

import wx

DOWNLOADS = Path.home() / "Downloads"
# Links ending in these get downloaded (add your own)
FILE_TYPES = (".zip", ".rar", ".7z", ".pdf", ".exe", ".msi", ".iso", ".apk",
              ".mp3", ".mp4", ".docx", ".xlsx", ".pptx")


def is_file(url):
    return urlparse(url).path.lower().endswith(FILE_TYPES)


def download(url):
    """Ask first, then download in the background."""
    if not url.lower().startswith(("http://", "https://")):
        return
    if wx.MessageBox(f"Download this?\n\n{url[:200]}", "Download", wx.YES_NO) == wx.YES:
        threading.Thread(target=save, args=(url,)).start()


def save(url):
    path = None
    try:
        request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(request, timeout=30) as reply:
            name = reply.headers.get_filename() or unquote(urlparse(reply.url).path)
            name = name.replace("\\", "/").split("/")[-1]
            name = re.sub(r'[<>:"|?*\x00-\x1f]', "_", name).strip(". ") or "download"
            target = DOWNLOADS / name
            number = 1
            while target.exists():   # never overwrite a file
                target = DOWNLOADS / f"{Path(name).stem} ({number}){Path(name).suffix}"
                number += 1
            DOWNLOADS.mkdir(exist_ok=True)
            with open(target, "xb") as file:
                path = target
                shutil.copyfileobj(reply, file)
        message = f"Saved to:\n{path}"
    except Exception as error:
        if path:
            path.unlink(missing_ok=True)   # remove the half file
        message = f"Download failed:\n{error}"
    wx.CallAfter(wx.MessageBox, message, "Download")