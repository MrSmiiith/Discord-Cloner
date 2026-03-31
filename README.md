<p align="center">
  <img src="https://img.shields.io/badge/python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/license-MIT-green?style=for-the-badge" />
  <img src="https://img.shields.io/badge/platform-windows%20%7C%20linux-lightgrey?style=for-the-badge" />
  <img src="https://img.shields.io/badge/discord-API%20v10-5865F2?style=for-the-badge&logo=discord&logoColor=white" />
</p>

<h1 align="center">Discord Server Cloner</h1>

<p align="center">
  a desktop app that clones a discord server into another one.<br>
  roles, channels, emojis, messages — everything.<br><br>
  paste your token, pick two servers, choose what to copy, hit start.
</p>

---

## Screenshots

| | |
|---|---|
| ![login](screenshots/1-login.png) | ![servers](screenshots/2-servers.png) |
| ![options](screenshots/3-options.png) | ![cloning](screenshots/4-cloning.png) |
| ![result](screenshots/5-result-rules.png) | ![messages](screenshots/6-result-messages.png) |

---

## Features

- server settings (name, icon, banner, verification level)
- all roles with exact permissions, colors, and icons
- full channel structure (categories, text, voice) with all permission overwrites
- all custom emojis including animated ones
- last 50 messages per channel using webhooks (keeps original usernames and avatars)
- you pick which channels to copy messages from
- optionally wipes the destination server before cloning
- real-time progress log

---

## Install on Windows

**step 1 — install python**

1. go to [python.org/downloads](https://www.python.org/downloads/)
2. click the big yellow "Download Python" button
3. run the installer
4. **IMPORTANT**: check the box that says `Add Python to PATH` at the bottom of the installer
5. click "Install Now" and wait

**step 2 — download the app**

1. click the green **Code** button on this page, then **Download ZIP**
2. extract the ZIP somewhere (like your Desktop)

**step 3 — run it**

1. open the extracted folder
2. click the address bar at the top of the folder, type `cmd` and press Enter
3. type these commands one by one:

```
pip install -r requirements.txt
python app.py
```

done. the app opens.

---

## Install on Linux

```bash
git clone https://github.com/MrSmiiith/Discord-Cloner.git
cd Discord-Cloner
pip install -r requirements.txt
python3 app.py
```

if `pip` doesnt work try `pip3`.

if you get "externally managed environment" error:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 app.py
```

---

## How to Use

1. open the app
2. paste your discord token and click **Login**
3. pick the server you want to copy **from** (left side) and the one to copy **into** (right side)
4. click **Continue**
5. check or uncheck what you want to clone
6. if you checked Messages, you can pick which specific channels to copy messages from
7. click **Start Clone** and watch the live log

when it says "clone complete" you're done.

---

## How to Get Your Token

1. open Discord in your **browser** (not the desktop app)
2. press `F12` to open developer tools
3. go to the **Network** tab
4. type `api` in the filter box
5. click on any request and look at the headers
6. find `Authorization` — thats your token

---

## Requirements

- python 3.10 or newer
- discord account with access to both servers
- admin/owner permissions on the destination server

---

## Disclaimer

this is for **educational purposes only**. using user tokens goes against discord's terms of service. use at your own risk. im not responsible for anything that happens to your account.

---

## License

MIT — do whatever you want with it. see [LICENSE](LICENSE).

---

<p align="center">
  this is one of the <b>smothy discord projects</b><br>
  more open source discord tools coming soon — system bots, music bots, game bots, and more.<br><br>
  <a href="https://merzougrayane.com">merzougrayane.com</a> · <a href="https://github.com/MrSmiiith">github.com/MrSmiiith</a>
</p>
