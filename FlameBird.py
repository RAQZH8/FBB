# FlameBird: the simplest tabbed browser. Searches with DuckDuckGo.
# FlameBird: the simplest tabbed browser. Searches with DuckDuckGo.
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote_plus

import wx
import wx.html2

from downloader import download, is_file

# ---------- SETTINGS (edit these) ----------
APP_NAME = "FlameBird"
HOME_PAGE = "https://duckduckgo.com"
LOGO = "FlameBirdBrowser.png"
ICON_FILE = "flamebird.ico"

# The folder of the .exe (or of this .py file)
FOLDER = Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent

# ---------- PRIVACY ----------
# Every start gets a new, empty browser profile. Old ones get deleted.
PREFIX = APP_NAME + "-private-"
PROFILE = Path(tempfile.mkdtemp(prefix=PREFIX))
os.environ["WEBVIEW2_USER_DATA_FOLDER"] = str(PROFILE)


def wipe_old():
    for folder in PROFILE.parent.glob(PREFIX + "*"):
        if folder != PROFILE:
            try:   # renaming fails if another window is still using it
                trash = folder.rename(folder.with_name(folder.name + "x"))
                shutil.rmtree(trash, ignore_errors=True)
            except OSError:
                pass


wipe_old()


class Browser(wx.Frame):
    def __init__(self):
        super().__init__(None, title=APP_NAME, size=(900, 600))
        if (FOLDER / ICON_FILE).exists():
            self.SetIcon(wx.Icon(str(FOLDER / ICON_FILE), wx.BITMAP_TYPE_ICO))

        panel = wx.Panel(self)

        # Very top: the small logo
        if (FOLDER / LOGO).exists():
            image = wx.Image(str(FOLDER / LOGO)).Scale(32, 32, wx.IMAGE_QUALITY_HIGH)
            logo = wx.StaticBitmap(panel, bitmap=wx.Bitmap(image))
        else:
            logo = wx.StaticText(panel, label=f"[{LOGO} is missing]")

        # Next row: buttons and search box
        top = wx.BoxSizer(wx.HORIZONTAL)
        for label, action in [("<", self.go_back), (">", self.go_forward),
                              ("Reload", self.reload), ("+", self.new_tab), ("Forget", self.forget), ("Download", self.download_button)]:
            button = wx.Button(panel, label=label, style=wx.BU_EXACTFIT)
            button.Bind(wx.EVT_BUTTON, action)
            top.Add(button)

        self.box = wx.TextCtrl(panel, style=wx.TE_PROCESS_ENTER)
        self.box.Bind(wx.EVT_TEXT_ENTER, self.search)
        top.Add(self.box, 1)

        # Left: list of tabs. Right: the web pages.
        self.sidebar = wx.ScrolledWindow(panel, size=(180, -1))
        self.sidebar.SetScrollRate(0, 10)
        self.tab_list = wx.BoxSizer(wx.VERTICAL)
        self.sidebar.SetSizer(self.tab_list)
        self.tabs = wx.Simplebook(panel)   # holds the pages, shows one at a time
        self.rows = {}                     # page -> (row, name button, x button)

        body = wx.BoxSizer(wx.HORIZONTAL)
        body.Add(self.sidebar, 0, wx.EXPAND)
        body.Add(self.tabs, 1, wx.EXPAND)

        page = wx.BoxSizer(wx.VERTICAL)
        page.Add(logo, 0, wx.LEFT | wx.TOP, 4)
        page.Add(top, 0, wx.EXPAND | wx.ALL, 4)
        page.Add(body, 1, wx.EXPAND)
        panel.SetSizer(page)
        self.new_tab()
        wx.CallLater(5000, wipe_old)   # the last window has closed by now

    def new_tab(self, event=None, url=HOME_PAGE):
        view = wx.html2.WebView.New(self.tabs, backend=wx.html2.WebViewBackendEdge)
        view.Bind(wx.html2.EVT_WEBVIEW_TITLE_CHANGED, self.rename_tab)
        view.Bind(wx.html2.EVT_WEBVIEW_NEWWINDOW, self.on_new_window)
        view.Bind(wx.html2.EVT_WEBVIEW_NAVIGATING, self.on_navigating)
        self.tabs.AddPage(view, "")

        # One row in the sidebar: [tab name][x]
        name = wx.Button(self.sidebar, label="New tab", style=wx.BU_LEFT)
        close = wx.Button(self.sidebar, label="\u00d7", style=wx.BU_EXACTFIT)
        name.Bind(wx.EVT_BUTTON, lambda e: self.show_tab(view))
        close.Bind(wx.EVT_BUTTON, lambda e: wx.CallAfter(self.close_tab, view))
        row = wx.BoxSizer(wx.HORIZONTAL)
        row.Add(name, 1)
        row.Add(close, 0)
        self.tab_list.Add(row, 0, wx.EXPAND | wx.BOTTOM, 2)
        self.rows[view] = (row, name, close)

        self.show_tab(view)
        view.LoadURL(url)

    def show_tab(self, view):
        self.tabs.SetSelection(self.tabs.FindPage(view))
        for page, (row, name, close) in self.rows.items():
            font = name.GetFont()
            font.SetWeight(wx.FONTWEIGHT_BOLD if page == view else wx.FONTWEIGHT_NORMAL)
            name.SetFont(font)
        self.sidebar.FitInside()
        self.sidebar.Layout()      # redraw the list

    def close_tab(self, view):
        if view not in self.rows or len(self.rows) == 1:   # keep at least one tab
            return
        number = self.tabs.FindPage(view)
        if view == self.tabs.GetCurrentPage():
            self.show_tab(self.tabs.GetPage(number - 1 if number else 1))
        row, name, close = self.rows.pop(view)
        name.Destroy()
        close.Destroy()
        self.tab_list.Remove(row)
        self.tabs.DeletePage(number)
        self.sidebar.FitInside()
        self.sidebar.Layout()      # redraw the list

    def rename_tab(self, event):
        view = event.GetEventObject()
        if view in self.rows:
            title = event.GetString()[:18].replace("&", "&&")
            self.rows[view][1].SetLabel(title or "New tab")

    def go_back(self, event):
        if self.tabs.GetCurrentPage().CanGoBack():
            self.tabs.GetCurrentPage().GoBack()

    def go_forward(self, event):
        if self.tabs.GetCurrentPage().CanGoForward():
            self.tabs.GetCurrentPage().GoForward()

    def on_navigating(self, event):
        if is_file(event.GetURL()):
            event.Veto()   # don't open it, download it
            wx.CallAfter(download, event.GetURL())

    def on_new_window(self, event):
        if is_file(event.GetURL()):
            download(event.GetURL())
        else:
            self.new_tab(url=event.GetURL())

    def download_button(self, event):
        typed = self.box.GetValue().strip()
        page = self.tabs.GetCurrentPage().GetCurrentURL()
        download(typed if typed.startswith("http") else page)

    def forget(self, event):
        """Restart with an empty profile: no history, cookies or cache."""
        command = [sys.executable]
        if not getattr(sys, "frozen", False):
            command.append(__file__)
        subprocess.Popen(command, env={**os.environ, "PYINSTALLER_RESET_ENVIRONMENT": "1"})
        self.Close()

    def reload(self, event):
        self.tabs.GetCurrentPage().Reload()

    def search(self, event):
        text = self.box.GetValue().strip()
        if "." in text and " " not in text:   # looks like a website
            url = text if "://" in text else "https://" + text
        else:
            url = "https://duckduckgo.com/?q=" + quote_plus(text)
        self.tabs.GetCurrentPage().LoadURL(url)


app = wx.App()
if wx.html2.WebView.IsBackendAvailable(wx.html2.WebViewBackendEdge):
    Browser().Show()
    app.MainLoop()
else:
    wx.MessageBox("Please install Microsoft Edge WebView2 Runtime.", APP_NAME)