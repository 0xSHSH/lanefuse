<img src="docs/logo.png" width="68" alt="LaneFuse">

# LaneFuse

**A Windows download manager for Wi-Fi and USB tethering**
LaneFuse edition, design and new tools by **Shanmukh Sharma**

LaneFuse splits supported file downloads across independent connections. For games, it distributes compatible launcher traffic. Use the built-in transfer planner to decide whether the time saved is worth your phone data.

![LaneFuse file downloads with simulated adapters](docs/screenshot.png)

## Quick start

Download the [installer or portable ZIP](https://github.com/0xSHSH/lanefuse/releases/tag/v1.2.0) on Windows 10 or 11 x64. Extract the entire portable folder before opening LaneFuse.exe. The binaries are unsigned. Windows may warn you. Keep security protections enabled and check the published SHA-256 values. Source instructions are below.

## Plan before downloading

Press **Ctrl+P** or **Plan & verify**. Enter decimal GB, Wi-Fi Mbps, phone Mbps and the maximum phone GB. The blue and orange bar shows estimated Wi-Fi and mobile shares. Choose **Apply to One file** or **Apply to Games and apps** to update that limit immediately. A game session has a separate budget. Estimates describe an ideal file transfer. Launchers may split traffic differently.

![Transfer planner and checksum tool](docs/planner.png)

For a 10 GB file at 15 Mbps on each link, Wi-Fi alone takes about 89 minutes. With a 2 GB mobile cap, the ideal time drops to about 71 minutes. With 5 GB available it drops to about 44 minutes. These are calculations assuming independent links and constant speeds. Server limits, shared upstream capacity and retries can change the result. This is not a speed test.

**Verify a download.** Paste the publisher’s trusted 64-character SHA-256 digest and select the completed file. Leave the field empty to calculate a digest for copying. The tool reads the file on a background thread. A matching hash checks file integrity, not publisher identity.

## Games and apps

![Game controls with simulated stores](docs/games.png)

Screenshots use the real Tk interface with simulated adapters and launcher availability. Store support is experimental. Epic assistance is for new installations only. No real game performance measurements were made for this edition.

## How to use it

1. **Connect both.** Join your WiFi, plug in your phone with a USB cable, and turn on USB tethering on the phone.
2. **Turn off WiFi on the phone itself.** Otherwise the phone may pass on the same WiFi instead of its mobile data.
3. **Open LaneFuse.** WiFi and Phone (USB) should both say "Connected".

Then choose a page at the top of the window.

### One file: when there is a download link

1. **Copy the link of the file.** On the website, right-click the download button and choose "Copy link".
2. **Press Paste, then Download.**

#### If it says the link opens a web page

Some websites only make the real link once the download starts:

1. Start the download in your browser.
2. Press Ctrl+J to see your downloads.
3. Right-click the download and choose "Copy download link".
4. Cancel it in the browser, and paste the link into LaneFuse.

### Games and apps: for Steam and Epic

Use the store’s official launcher and an account that owns the game.

1. **Press Turn on.**
2. **For Epic, tick "Use both connections for Epic games too".** Steam doesn't need this.
3. **Press Open next to Steam or Epic Games.** If it is open already, press Restart.
4. **Start or resume a download there.** Keep LaneFuse open until it is done.

Other game stores, like GOG Galaxy or Battle.net, should join in if you open them after turning this on. That hasn't
been tried yet.

Tick "Speed up all other programs too" for anything else that downloads over several connections at once. Apps from the
Microsoft Store can then take 20 seconds to go online, so untick it when you don't need it.

#### Why Epic needs a box of its own

Steam downloads a game through several connections, and LaneFuse can send each one a different way. Epic uses a single
one for a whole game. That one goes the way Windows prefers, which is usually the phone.

With the box ticked, LaneFuse looks at which parts of the game Epic will need next. It fetches some of them from Epic's
servers over the other connection, checks them, and puts them into the game's folder. Epic takes them from there and
checks them again.

- It works for new games, not for updates.
- It joins in once the first 20 MB have arrived, and leaves the very last parts to Epic. So small games gain little.
- Parts that are waiting take up to 3 GB on the disk until Epic has used them.
- Epic knows nothing about this, and a new version of Epic may put an end to it. When something looks different than
  expected, LaneFuse stops helping and says so. The download itself goes on as usual.

## Good to know

- **Mobile data.** The phone's share comes out of your data plan. When both connections are equally fast, that is about
  half: 25 GB of a 50 GB game. Each page has a box to set a limit. After that, WiFi carries on alone.
- **Windows itself may prefer the phone.** While it is plugged in, your browser and everything else may use mobile data
  too. LaneFuse's limits don't count that.
- **If one connection is much faster, there is little or nothing to gain.** Steam's connections are shared out evenly, so
  the slow side gets too many of them. A phone that did 360 Mbps alone still made 360 together with a 30 Mbps WiFi.
- **WiFi from a phone's hotspot uses mobile data too.** LaneFuse can't tell, so the limit doesn't count it.
- **A slow phone rests.** If the phone adds less than a tenth to the speed of a file, LaneFuse stops using it to save
  your data, and tries again now and then. It doesn't do that for games and apps.
- **Pausing.** You can pause a file, or close LaneFuse, and resume later. If one connection drops, the other carries on.
- **Closing LaneFuse while Steam or Epic is open.** They may still need it to go online. So it stays in the background
  until you close them.
- **What it changes in Windows.** While Games and apps is on, the proxy setting of Windows points to LaneFuse. That is
  "Use setup script" under Settings, Network & internet, Proxy. Turning it off or closing LaneFuse puts back what was
  there. After a crash, that happens the next time you open LaneFuse or start Windows.
- **Networks that need a proxy.** If Windows is set up to use one already, LaneFuse leaves it alone, and Games and apps
  can't be turned on.
- **WiFi with a login page.** Log in with your browser first.
- **Some websites can't send a file in parts.** Then only the faster connection is used, and pausing isn't possible.
- **VPN.** Downloads go around a VPN, not through it.
- **When something doesn't work.** `%APPDATA%\LaneFuse\last-run.txt` lists which programs connected to which websites,
  and over which connection. It stays on your computer, and each run replaces it.

## What it can't speed up

One connection can't be split. So only downloads that use several get faster, and new games from Epic. That leaves out
YouTube and other streaming, playing online, video calls, and what your browser downloads by itself. Torrents and files
you have to be logged in for don't work either.

Bonding services like Speedify can combine connections for those too, because everything goes through their servers.
LaneFuse has no servers in between. So it has no data limit of its own and no account, but it only helps with downloads.

## Running it from the code

You need Python 3.12 or newer, and nothing else:

```
pythonw LaneFuse.pyw
```

`python tests/run.py` runs all the tests. They use a pretend website on your own computer, so they need no internet.

`python tests/compare.py` measures what you gain on your own connections, by downloading a 35 MB file over each of them
alone and then over both. At 15 Mbps that takes about a minute. It uses up to 75 MB of mobile data.

`python build.py` makes `LaneFuse.zip`. It needs PyInstaller (`pip install pyinstaller==6.22.3`). With
[Inno Setup 6](https://jrsoftware.org/isinfo.php) it makes the installer too. The ones for download are
[made by GitHub](.github/workflows/release.yml) from the code on this page.

[docs/design.md](docs/design.md) explains how it works.

## License

[MIT](LICENSE): use it, change it and share it as you like. LaneFuse has nothing to do with Valve or Epic Games.


---

If you found this repository useful, you can support [Shanmukh Sharma’s open-source work](https://buymeacoffee.com/shanmukhsharma).

[![Buy me a coffee](https://img.shields.io/badge/Buy_me_a_coffee-FFDD00?style=flat-square&logo=buymeacoffee&logoColor=000000)](https://buymeacoffee.com/shanmukhsharma)
