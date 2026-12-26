# FBB
Hi there I am "Riyadh Abdulaziz AlQahtani" or "R.A.Q".
I made this Browser as light as I can and I call it "FlameBird Browser" -the name was chosen as a reference to "OKKU" from the "TOUHOU PROJECT" Suggested from my best friend "HyperAcidx"- the original idea was a browser that creates a virtual session and as soon as it closes all data and cookies gets deleted leaving no digital foot-print behind the user but due to some circumstances it got shrunk down to a "Semi-Browser that works by a Direct Web-View to the search engine 'DuckDuckGo' making it a light alternative to normal browsers and making it more safer because all stored user data are not saved in it since its a web-view that has a FORGET button and since it's a browser users can still download files and applications using it." 

CONTENT: 

# FlameBird

A tiny web browser that searches with DuckDuckGo, written in Python for Windows and Linux.

It has vertical tabs with close buttons, back, forward, reload and Forget button that LITERALLY deletes all data and all caches from the search engine deleting every digital foot-print and local saved data.

## Folder layout

The Windows files go in the main folder. The Linux files go in `linux/`.
The two `FlameBird.py` files share a name, so keep the two sets separate.

## Windows

You need Windows 10 or 11, [Python](https://www.python.org/downloads/), internet and Microsoft Edge WebView2 (most PCs already have it).
If the exe file doesn't work then proceed to do the following steps:
1. Download this project (**Code > Download ZIP**) and unzip it.
2. Double-click `build_FlameBird.bat`.
3. Open the app:
   `dist\FlameBird\FlameBird.exe` and make sure all logos and icons are presented in the folder "dist" if not copy them manually and paste them there

To run without building (Via Terminal):

```
pip install wxPython
py FlameBird.py
```

## Linux

Put any logo files in the `linux` folder.

### Run with Python (Ubuntu or Debian)

```
sudo apt install python3-gi gir1.2-gtk-4.0 gir1.2-webkit-6.0
cd linux
python3 FlameBird.py
```

### Build a Flatpak (most distros)

Install Flatpak first, then:

```
cd linux
sh build-linux.sh
flatpak install --user FlameBird.flatpak
flatpak run io.github.potato.FlameBird
```

The Flatpak adds FlameBird, with its icon, to your app menu. Running the `.py` file directly does not.

## Problems?

- **`py` is not recognized:** install Python and try again or type the comman without it.
- **A logo is missing:** check the file name, including capital letters.
- **The Windows build fails:** close the browser, check your internet and build again.

All Names -except "HyperAcidx" and "OKKU" and "TOUHOU PROJECT"-, logos, watermarks and files are all fully (Made by/Belongs to) "R.A.Q/R.U.I.S" and we are not held responsible for any-miss use of this project or any version downloaded from sites other than this and we will not allow any copyright fraud. 
by downloading this project you fully agree on not stealing any copyrighted name, symbol, logo, code, visual identity, licenses or any-other aspect that represents this project and its owner "Riyadh Abdulaziz AlQahtani" and you will be held full responsibility if otherwise. 
