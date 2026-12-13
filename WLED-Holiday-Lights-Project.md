# WLED Holiday Lights — Project Handoff

Updated 2026-12-13. The project now covers more than one WLED controller and the lights page is hosted on a Raspberry Pi. For the detailed change history, see `WLED-NOTES.md`.

## Overview

Holiday and everyday presets for LED lights on WLED controllers: the house roofline and the Christmas tree.

**Goal:** Keep on-device preset storage modest. The primary control path is a small web app that POSTs a state to each controller's local JSON API. Full `presets.json` swaps remain available for seasonal sets.

## Hardware and network

### Controllers

| Controller | Name | Address | LEDs | Firmware |
|------------|------|---------|------|----------|
| House roofline | `WLED-House` | `192.168.68.76` | 719 | WLED 16.0.1 “Niji” |
| Christmas tree | `WLED-Christmas-Tree` | DHCP, `192.168.68.98` as of 2026-12-13 (was `.100`) | 250 | WLED 16.0.1 |

- The page finds controllers automatically, so a changed address or a new controller does not need a code change. Controllers are identified by MAC address.
- Reserving addresses in the router (Deco app) is optional.

### House controller

- **Controller:** QuinLED Dig-Quad, ESP32, 4 MB flash
- **Web UI:** `http://192.168.68.76`. Also `http://wled-house.local`.
- **API base:** `http://192.168.68.76/json`
- **Saved static address:** `192.168.0.82` with gateway `0.0.0.0`. That address does not answer. Use `192.168.68.76`.
- **LEDs:** 719 RGB (not RGBW), WS2812, color order RGB
- **Power cap:** 24,000 mA. Per-LED estimate 55 mA. UI target FPS 42.
- **Boot:** power off, brightness 128, preset 3 “Security Lights”
- **Fallback AP name:** `WLED-QUAD1` (password is not returned by the API)

### LED outputs (house)

| Output | GPIO | Start | Length | Doc name |
|--------|------|-------|--------|----------|
| Bus 1 | 1 | 0 | 383 | Bottom roof line |
| Bus 2 | 16 | 383 | 336 | Top roof line |

The usual presets use one segment across both buses: `start: 0`, `stop: 719`.

Preset 28 “Spot Lights” is separate. It is 11 short solid-white windows, not the two roof lines:

`7–10`, `98–101`, `171–176`, `247–250`, `282–285`, `340–343`, `392–395`, `545–548`, `625–628`, `661–665`, `698–701`.

## Hosting on the Raspberry Pi

- The page moved off the WLED controller to a Raspberry Pi 3 running Raspberry Pi OS Lite (64-bit): host `pi-homeserver`, `192.168.68.92`, wired.
- **nginx** serves `/var/www/sites`. The lights page is at `http://192.168.68.92/lights/` (also `http://pi-homeserver.local/lights/`). `/lights/index.html` is a copy of the page.
- The page calls the controllers directly from the browser. WLED allows cross-origin requests, so no proxy is needed.
- The page can be added to a phone's home screen with its own icon (`manifest.json` and the icon files next to the page).
- The old copy on the controller, `http://192.168.68.76/wled-holiday-presets.html`, was removed. `/edit` on a controller is WLED's built-in file manager; the Pi has none, and its files are managed over SSH/scp.
- SSH from JENSEN_HOME_PC: `ssh jacob@192.168.68.92` (key login).

### Controller discovery

- `~/wled-pi/discover-wled.py` checks every address on the Pi's `/24` for `/json/info` and keeps the answers that look like WLED (they have `ver`, `mac`, `name`, and `leds.count`). It writes `/var/www/sites/lights/controllers.json` with each controller's name, IP, MAC, LED count, and version.
- A controller that misses a scan stays listed for 24 hours, marked stale.
- **There are no scheduled scans.** Discovery runs only when the scan helper starts (once, so the list exists after a reboot) and when the page's ↻ “Find controllers” button is pressed.
- `~/wled-pi/scan-api.py` is a small helper on port **8091**. `GET` or `POST /scan` runs discovery and returns the new `controllers.json`. It handles CORS and runs one scan at a time.
- `~/wled-pi/start-scan-api.sh` starts the helper if it isn't running. Jacob's crontab on the Pi:

```cron
@reboot /bin/sh /home/jacob/wled-pi/start-scan-api.sh
*/5 * * * * /bin/sh /home/jacob/wled-pi/start-scan-api.sh
```

- When installing crontab entries over SSH from PowerShell, don't pipe a multi-line script: Windows line endings make `crontab -` store a broken crontab. Use a direct command such as `ssh jacob@192.168.68.92 'printf ... | crontab -'`.

## What changed on 2026-10-12

The live show was left alone. It was still preset 13 “Halloween” (Twinklecat, brightness 255, segment `0–719`) after the file update.

1. Segment stops of **720** and **800** were set to **719** so they match the real LED count. WLED was already clamping those at runtime. Autumn’s three interleaved segments (starts 0, 3, and 4) now end at 719. Spot Lights and preset 10 were left as they were.
2. Preset 29 “Haloween 2” was restored. On 16.0.1, effect **77** is **Copy Segment**. That preset was saved when 77 was **Meteor Smooth**. Copy Segment was reading custom slider 3 as source segment 16, which does not exist, so the roof faded out. It is now effect **76 Meteor** with the **Smooth** checkbox on (`o3: true`). Colors, palette 3 (`Colors 1&2`), speed, and intensity are unchanged. The stored name still has the original spelling.
3. `wled-holiday-presets.html` default IP is `192.168.68.76`. Halloween Classic uses effect **37 Chase 2**.

## On-device presets (house, as of 2026-10-12)

| ID | Name | Range | Effect |
|----|------|-------|--------|
| 1 | Snowflakes | 0–719 | Colortwinkles (74) |
| 2 | Autumn | 3 segments, stop 719 | Noise Pal (107) |
| 3 | Security Lights | 0–719, spacing 10 | Solid (0). Boot preset. |
| 4 | White Twinkle | 0–719 | Twinklefox (80) |
| 5 | St pattys day | 0–719 | Noise 2 (71) |
| 6 | Christmas 2 | 0–719 | Noise 3 (72) |
| 7 | White | 0–719 | Solid (0) |
| 8 | Easter | 0–719 | Blends (115) |
| 9 | Valentines 2 | 0–719 | Flow (110) |
| 10 | Turn Off | 0–100 | Chase (28), master brightness 1. Does not turn the house off. |
| 11 | Christmas Twinkle | 0–719 | Twinklefox (80) |
| 12 | Red, White, Blue | 0–719 | Noise 2 (71) |
| 13 | Halloween | 0–719 | Twinklecat (81). Was the live preset during this update. |
| 18 | Pride | 0–719 | Pride 2015 (63) |
| 19 | Christmas 3 | 0–719 | Blends (115) |
| 20 | Flicker Orange | 0–719 | Candle (88) |
| 22 | Valentines - Brittany | 0–719 | Colorwaves (67) |
| 24 | 3 Colors | 0–719 | Noise 3 (72) |
| 28 | Spot Lights | 11 windows above | Solid (0) |
| 29 | Haloween 2 | 0–719 | Meteor (76), Smooth on |
| 30 | Halloween 3 | 0–719 | Fire Flicker (45) |

Preset 0 is empty. IDs 14–17, 21, 23, and 25–27 were unused. Presets may have changed since; check `GET /presets.json`.

To turn the lights off, POST `{"on":false}`.

## Effect IDs on this firmware

IDs are for **16.0.1**. Check `GET /json/eff` after any firmware update. Two 16.0 changes already bit this install:

| Old meaning | ID now | What to use |
|-------------|--------|-------------|
| Halloween (retired in 0.14; was “running orange and purple”) | 53 is **Image** (needs a GIF on the filesystem) | **37 Chase 2**, with orange and purple already in the color slots |
| Meteor Smooth | 77 is **Copy Segment** | **76 Meteor** with checkbox 3 (Smooth) enabled |

Other IDs used by the web app, confirmed on the house controller:

| Preset | ID | Effect |
|--------|----|--------|
| Solids | 0 | Solid |
| Spooky Green Glow | 2 | Breathe |
| Orange Purple Chase | 28 | Chase |
| Halloween Classic | 37 | Chase 2 |
| Static Red Green White (every 3) | 84 | Solid Pattern Tri |
| Lightning Storm | 57 | Lightning |
| Orange Fire | 66 | Fire 2012 |
| Purple Twinkle | 74 | Colortwinkles |
| Witching Hour Twinklefox, White Twinkle | 80 | Twinklefox |
| Halloween Eyes | 82 | Halloween Eyes |

Chase 3 (54) still moves at speed 0, so it can't make a static pattern.

## JSON API

Docs: https://kno.wled.ge/interfaces/json-api/

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/json/state` | GET | Current state |
| `/json/state` | POST | Change the live lights |
| `/json/info` | GET | Version, LED count, filesystem, name, MAC |
| `/json/eff` | GET | Effect names. Index is the effect id. |
| `/json/fxdata` | GET | Slider and checkbox labels for each effect |
| `/json/pal` | GET | Palette names |
| `/json/cfg` | GET | Hardware, network, boot defaults. Wi-Fi password is not included. |
| `/presets.json` | GET | Download presets |
| `/wled-groups.json` | GET | The page's groups file on that controller |
| `/upload` | POST | Multipart upload. Field name `data`. |
| `/edit` | — | File browser in the web UI |

Apply a solid color:

```bash
curl -X POST http://192.168.68.76/json/state \
  -H "Content-Type: application/json" \
  -d '{"on":true,"bri":200,"seg":[{"id":0,"start":0,"stop":719,"col":[[255,100,0]],"fx":0}]}'
```

Read-only checks:

```bash
curl -s http://192.168.68.76/json/info
curl -s http://192.168.68.76/json/state
curl -s http://192.168.68.76/presets.json
curl -s http://192.168.68.92/lights/controllers.json
```

`{"psave":<id>}` writes the **current** live state over that preset. Do not use it to edit a slot unless the lights are already showing the look you want to store. Replacing `/presets.json` does not change the live output until a preset is loaded.

Uploading files to a controller from PowerShell: use `curl.exe -F "data=@<file>;filename=<name>" http://<ip>/upload`. PowerShell's `-Form` mangles the filename.

## Web app

File: `wled-holiday-presets.html`, served from the Pi at `http://192.168.68.92/lights/`.

### Controllers

- A drop-down at the top lists the discovered controllers as “name (IP)”, built from `controllers.json`. If that can't be read, it uses the last list saved in the browser, then the built-in `WLED-House` at `192.168.68.76`.
- The ↻ “Find controllers” button asks the Pi's scan helper to scan now.
- The page reopens on the last controller picked, found by MAC address, so it follows a controller whose IP changed. On a first visit it picks the controller whose name contains “house”.
- `?c=` opens a controller by name, part of its name, or MAC. `?c=tree` opens the tree; `?c=house` opens the house.
- Built-in page presets are written for the house's 719 LEDs and are resized to the selected controller's LED count.
- Settings such as the group filter and last preset are kept separately for each controller, keyed by MAC.

### Presets and groups

- The list combines the selected controller's own presets, the page's built-in presets (in `PAGE_PRESETS`), and looks saved from the page.
- Groups include Everyday, Halloween, Christmas, Autumn, Valentine, Easter, St. Patrick, Patriotic, and Pride. The page opens to the seasonal group.
- Each controller keeps its own `wled-groups.json` with its groups, assignments, saved looks, and hidden presets. The controllers do not share this file. It is created the first time groups are saved for that controller.
- Each preset is shown in its own box with an orange line along the bottom, so its group picker clearly belongs to it.
- The preset that is playing is highlighted, and its name is shown after the status line at the top.
- Tap a preset to POST its state to `/json/state`.

### Buttons on each preset

- **Save (floppy-disk icon):** asks “Replace [preset] with what the lights show now?” with Cancel and Update. The preset keeps its name and group.
- **Copy:** copies the preset, with a “Copy to” drop-down of controllers. Copying to another controller saves the copy in that controller's `wled-groups.json`, in the chosen group, resized to that controller's LED count. Segment starts stay the same so patterns like starts 0, 3, 6 stay lined up, and segments that run to the end of the strip end at the new count. Playlists are copied without resizing.
- **Delete:** deletes a controller preset or a saved look. Built-in page presets are hidden instead.
- **Save Preview** at the top saves the current lights as a new preset or over an existing one, with a name and group.

### Live preview

- The preview shows the live LED colors. On the house they are drawn over the house photo; other controllers show the lights without the photo.
- The live stream (`{lv:true}` over the WebSocket) makes the house flicker, because sending all 719 LEDs takes extra work from the controller. The preview starts paused. **Keep it paused on the house** unless testing new designs with the house lights off. The tree does not flicker.

## Updating the page

1. Edit the page and syntax-check its JavaScript.
2. On JENSEN_HOME_PC, back up the Pi's files first, for example `scp -r jacob@192.168.68.92:/var/www/sites/lights C:\Users\jjens\wled-backup\<dated name>\`.
3. Copy the new page: `scp wled-holiday-presets.html jacob@192.168.68.92:/var/www/sites/lights/wled-holiday-presets.html`
4. Refresh the `/lights/` copy: `ssh jacob@192.168.68.92 "cp /var/www/sites/lights/wled-holiday-presets.html /var/www/sites/lights/index.html"`
5. Check that the served files match by hash: `curl.exe -s http://192.168.68.92/lights/`.

No sudo is needed, because the site files belong to `jacob`. Backups are kept in `C:\Users\jjens\wled-backup\`.

## Repo files

- `WLED-Holiday-Lights-Project.md` — this handoff (formerly `WLED-House-Lights-Project.md`)
- `WLED-NOTES.md` — detailed project notes and change log
- `wled-holiday-presets.html` — the lights page
- `manifest.json`, `icon-*.png`, `apple-touch-icon.png`, `favicon*` — home-screen icons
- `pi/` — Pi scripts: `discover-wled.py`, `scan-api.py`, `start-scan-api.sh`, `setup-pi-web.sh`, and `site-index.html`
- `MyHouse.JPG` — house photo for the preview
- `Presets/presets-backup-2026-10-12.json` — house device file before the stop and Meteor fixes
- `Presets/presets.json` — file uploaded to the house controller on 2026-10-12
- `Backup/` — house config and presets backup from 2026-10-12
