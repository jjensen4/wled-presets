# WLED Holiday Lights: Project Notes

This is Jacob's home lights project. It is unrelated to Hodavo, and the WLED Lights bot owns it.

## Hardware and controller
- The controller is an ESP32 running WLED **v16.0.1**.
- It drives **719 LEDs** in one segment (0–718) along the roofline, at about 42 fps.
- Its address is `192.168.68.76` on Jacob's home network. My computer (the box) can't reach that network.

## Custom page (currently on the controller)
- The page is at `http://192.168.68.76/wled-holiday-presets.html`, a single HTML file.
- Files on the controller:
  - `wled-holiday-presets.html` is the page.
  - `wled-groups.json` is the group library: groups, preset-to-group assignments, saved "looks" and hidden presets. The page reads it and writes it back.
  - `presets.json` holds WLED's own presets (keys `wled:<id>`).
  - `MyHouse.JPG` is the house photo used in the roof preview.
- How the page works:
  - Built-in presets live in `PAGE_PRESETS`, as `pagePreset(key, name, initialGroup, state)` with keys like `page:...`. `initialGroup` only applies when the library is first created, so a new preset also needs an entry in the `assignments` object in `wled-groups.json`.
  - Saved looks are stored in `wled-groups.json` under `looks`.
  - The library is kept both in browser localStorage and on the controller, and whichever has the newer `updatedAt` wins.
  - Applying a preset sends a POST to `/json/state`.
  - The live roof preview uses the WebSocket `ws://<ip>/ws` with `{lv:true}`.
- Groups: Everyday, Halloween, Christmas, Autumn, Valentine, Easter, St. Patrick, Patriotic, Pride. The page opens to the seasonal group, so Christmas in December.

## Where the files are kept
- The master copy is on the box at `/workspace/wled/wled-holiday-presets.html`.
  - `wled-holiday-presets.v1.html` is the version before the 2026-12-09 fixes.
  - `holiday-presets-snippet-2026-12-09.txt` is the preset code Jacob pasted.
- Backups are on Jacob's PC (JENSEN_HOME_PC, Windows, PowerShell 7) in `C:\Users\jjens\wled-backup\`:
  - `*.orig.*` are the originals.
  - `v2\` holds the current page.

## How to upload changes
1. Edit the box copy, then syntax-check the JavaScript (pull out the `<script>` blocks and run `node --check`).
2. Copy the file to Jacob's PC and back up the live files first.
3. Run this on the PC: `curl.exe -s -F "data=@<file>;filename=<name>" http://192.168.68.76/upload`
   - Don't use PowerShell `Invoke-WebRequest -Form`. It cuts the first and last characters off the filename (for example `led-holiday-presets.htm`).
4. Check the upload: `GET /edit?list=/`, and re-read the live file with `?t=<random>` so you don't get a cached copy.
- If the PC is offline, prepare and check the change on the box copy and upload it later.

## Useful WLED effect IDs (from the controller's /json/eff)
- 0: Solid
- 54: Chase 3 (Size is the `ix` slider; block width is `1 + (ix >> 4)`). It still moves at speed 0, so it can't be used as a static pattern.
- 74: Colortwinkles
- 83: Solid Pattern (two colors)
- 84: Solid Pattern Tri (three colors, Size is `ix`). Use this for static tri-color patterns.
- `grp` is grouping: `grp: 3` makes each logical pixel 3 LEDs.

## Change log
- **2026-12-09**:
  - Added four Christmas presets:
    - Static Red Green White (every 3)
    - Slow Chase Red Green White (every 3)
    - Soft Warm White
    - Gentle Red Green Twinkle
  - These use the keys `page:xmas-*` and are assigned to the christmas group.
- **2026-12-09**:
  - The Static preset now uses fx 84 instead of fx 54.
  - The live roof preview now starts **paused** and remembers the choice (localStorage `wledHouse.peek`). Streaming all 719 LEDs over Wi-Fi made the lights flicker while the page was open on Jacob's phone.

- **2026-12-09**: Added "Static Red Green White (3 each)" (`page:xmas-static-rgw-3each`, fx 84, `ix: 0`, `grp: 3`), which gives www ggg rrr. Solid Pattern Tri's block size is `(ix >> 5) + 1` logical pixels, so `ix: 128` gives 5 blocks of 3 bulbs per color. The original "every 3" preset was kept. Backups are in `C:\Users\jjens\wled-backup\v3`, and `wled-holiday-presets.v2.html` on the box is the version before this change.

- **2026-12-09**: Chase 3 block width is `1 + (ix >> 4)` logical pixels, so the original chase at `ix: 110` actually gave 7 blocks. "Slow Chase Red Green White (every 3)" now uses `ix: 64`, which gives 5 blocks per color to match the static one. Added "Slow Chase Red Green White (3 each)" (`page:xmas-chase-rgw-3each`, `ix: 0`), which gives www ggg rrr. Backups are in `wled-backup\v4`, and `v3.html` on the box is the version before this change.

## Future plan
- Jacob wants to eventually move the page off the WLED controller onto a Raspberry Pi, possibly running Home Assistant.
- The page already reads `host()` from its IP input, so it can call the controller from another host. Check that CORS works, and decide where `wled-groups.json` should live (on the controller or on the Pi).
- Moving it would free flash space on the controller and make uploads easier.

- **2026-12-10**: Added a "now playing" highlight.
  - The page already had a faint orange "Showing now" outline, but it only remembered page presets tapped in the current visit, so it was lost on reload.
  - Now the playing card gets a green border, glow and dark-green background, plus a green "▶ Now playing" pill.
  - The top status line adds the name, e.g. "Connected to WLED-House. 23 presets on the controller, 719 LEDs. Now playing: Slow Chase Red Green White (3 each)." It is left off when nothing matches.
  - Detection:
    - If WLED's `ps` (or `pl`) is above 0, that saved preset is playing.
    - Otherwise the live state is compared with the page presets and saved looks. Only the fields a preset sets are compared: fx, sx, ix, pal, grp, spc, of, c1–c3, rev, mi, colors, bri, and on/off.
    - If several presets match, the last one tapped on this page wins (localStorage `wledHouse.lastPreset`).
  - It refreshes on load, about 1.5 s after a tap, from the state messages on the existing WebSocket, and from a `GET /json/state` every 8 s while the tab is visible.
  - The roof preview's paused/lv behavior is unchanged.
  - Backups: `C:\Users\jjens\wled-backup\wled-holiday-presets.before-highlight-20261210-185905.html` (and `pre-upload-highlight-20261210-190446.html`). The previous master is `wled-holiday-presets.v4.html` on the box.
  - Note: during this work the box `/workspace/wled` folder was reset once (around 7:00 PM MT), which lost the first draft of the edit. It was redone.

- **2026-12-10**: Added the built-in page preset "White Twinkle" (`page:xmas-white-twinkle`), adapted from Jacob's Christmas tree preset.
  - It uses fx 80 Twinklefox (confirmed on the house's /json/eff), palette 2 (* Color 1), colors [255,231,213], [255,231,213], [255,255,255], sx/ix/c1/c2 128, c3 16, bri 107, transition 7, and segment bri 255.
  - It covers the full strip (start 0, stop 719), and the trailing `{"stop":0}` filler segments were dropped.
  - It sets `grp: 1, spc: 0, of: 0` explicitly. The chase presets leave grp at 3, and without this the twinkle would inherit that grouping.
  - It is assigned to christmas in `wled-groups.json`, whose `updatedAt` was bumped so the controller copy wins over older browser copies.
  - The house already has a controller preset, slot 4 "White Twinkle", in the Everyday group. It is the same look but at bri 137. It was left as is.
  - The highlight matches the new preset uniquely. Slot 4 differs in brightness, and when slot 4 is playing, `ps` is 4.
  - Backups are in `C:\Users\jjens\wled-backup\before-white-twinkle-20261210-191019\`. The previous master is `wled-holiday-presets.v5.html` on the box.

- **2026-12-10**: Added "Twinkle Red Green White (3 each)" (`page:xmas-twinkle-rgw-3each`), placed right after "Static Red Green White (3 each)" and assigned to christmas in `wled-groups.json` (`updatedAt` bumped).
  - It uses three overlapping segments, each Twinklefox (fx 80) with sx/ix 128, palette 2, c1/c2 128, c3 16, grp 3, spc 6, of 0, bri 107 and transition 7:
    - seg 0: red [220,0,0], start 0
    - seg 1: green [0,170,0], start 3
    - seg 2: white [255,255,255], start 6
  - Each segment's background color (col[1]) is the same as its own color, as in White Twinkle.
  - Why start instead of offset: in v16.0.1, `blendSegment` writes only the grouped pixels, so spacing gaps keep what lower segments drew. But the offset wraps around the end of the strip, so `of: 6` would put white on LED 0. Shifting `start` to 3 or 6 does not wrap.
  - Solid Pattern Tri with grp 3 and ix 0 draws col0, col1, col2 in order, so the blocks run R, G, W.
  - Page presets and looks now send `{id, stop: 0}` for every unused segment id from 1 to 31, so leftover segments from the three-segment preset are switched off.
  - The highlight now also compares `start`, and a preset does not match if the state has extra active segments.
  - Backups are in `C:\Users\jjens\wled-backup\before-rgw-twinkle-20261210-192304\`. The previous master is `wled-holiday-presets.v6.html`, and the previous groups file is `wled-groups.v-before-rgw-twinkle.json`.

- **2026-12-11**: Started moving the page to the Raspberry Pi. **Blocked: `sudo` on the Pi asks for a password**, so nginx is not installed yet.
  - Pi: `pi-homeserver`, 192.168.68.92, user `jacob`, Raspberry Pi OS Lite 64-bit (Trixie), Pi 3. Reach it from JENSEN_HOME_PC with `ssh -o BatchMode=yes jacob@192.168.68.92`.
  - Backups of the controller files are in `C:\Users\jjens\wled-backup\before-pi-move-20261211-160634\`.
    - The live page is unchanged (E19C5E00…).
    - The live `wled-groups.json` has changed since 12-10. Jacob saved a look named "Twinkle Red Green White (3 each)" (`page:look-1796956142922`, bri 197, in christmas) and hid the built-in `page:xmas-twinkle-rgw-3each`. The controller stays the source of truth for groups.
  - CORS: WLED v16.0.1 sends `Access-Control-Allow-Origin: *` on GET `/json/state`, `/json/info`, `/presets.json` and `/wled-groups.json`, and answers OPTIONS preflight for `/json/state` and `/upload` with `Access-Control-Allow-*`. So the page can call the controller directly from the Pi, and **no reverse proxy is needed**.
  - Page change, not deployed anywhere yet:
    - The page already sends every controller request through `host()`, which uses the IP box (default 192.168.68.76). So it already targets the controller when served from the Pi.
    - New: when the page is served from somewhere other than the controller, it no longer checks the controller's copy of the page or offers "Update page". That keeps the fallback copy on the controller from being overwritten.
    - The previous master is `wled-holiday-presets.v7.html`.
  - Headless Chrome test on the box: served from a simulated Pi origin, the page connected to a simulated controller, listed presets, and hid the upload button. The roof preview still starts paused ("Resume").
  - Files staged on the Pi in `~/wled-pi/`: `wled-holiday-presets.html` (54A0BCA6…), `MyHouse.JPG`, `index.html`, and `setup-pi-web.sh`. Copies are on the PC in `C:\Users\jjens\wled-backup\pi-staging\`.
  - Planned layout:
    - `/var/www/sites`, owned by jacob.
    - `/var/www/sites/index.html` lists the sites.
    - `/var/www/sites/lights/` holds the page and `MyHouse.JPG`.
    - nginx config `/etc/nginx/sites-available/sites`: `/lights` redirects to `/lights/`, and `/wled-holiday-presets.html` redirects to `/lights/wled-holiday-presets.html`.
    - Future sites go in their own folder under `/var/www/sites/<name>/`.
  - To finish, Jacob runs this on the Pi: `sudo bash ~/wled-pi/setup-pi-web.sh`. Then copy the files: `cp ~/wled-pi/wled-holiday-presets.html ~/wled-pi/MyHouse.JPG /var/www/sites/lights/`.
  - Future deploys to the Pi need no sudo: `scp` the file from the PC to `/var/www/sites/lights/`.

- **2026-12-11**: The page is now hosted on the Pi. The sudo blocker is resolved: Jacob ran `setup-pi-web.sh`.
  - nginx is **active** and **enabled** to start on boot.
  - Files on the Pi, all owned by jacob:
    - `/var/www/sites/index.html` is the site list.
    - `/var/www/sites/lights/wled-holiday-presets.html` is the page (54A0BCA6…).
    - `/var/www/sites/lights/index.html` is an identical copy of the page, so `/lights/` works. Without it, `/lights/` returned 403 because directory listing is off.
    - `/var/www/sites/lights/MyHouse.JPG`.
  - Checked from the PC:
    - `/` returns 200.
    - `/lights/` returns 200 and serves the page.
    - `/lights` returns 302 to `/lights/`.
    - `/wled-holiday-presets.html` returns 302 to `/lights/wled-holiday-presets.html`.
    - The served page matches the box master.
    - The controller page is untouched (80442 bytes).
  - URLs: http://192.168.68.92/lights/ (or http://pi-homeserver.local/lights/ if the name resolves), and the short http://192.168.68.92/wled-holiday-presets.html.
  - **Deploying a page update to the Pi** (no sudo needed):
    1. Edit and check the box master.
    2. Copy it to the PC with CopyFromBox, into `C:\Users\jjens\wled-backup\pi-staging\`.
    3. On the PC, keep a backup of the current Pi copy: `scp jacob@192.168.68.92:/var/www/sites/lights/wled-holiday-presets.html C:\Users\jjens\wled-backup\<dated name>`.
    4. Upload: `scp C:\Users\jjens\wled-backup\pi-staging\wled-holiday-presets.html jacob@192.168.68.92:/var/www/sites/lights/wled-holiday-presets.html`.
    5. Refresh the `/lights/` copy: `ssh jacob@192.168.68.92 "cp /var/www/sites/lights/wled-holiday-presets.html /var/www/sites/lights/index.html"`.
    6. Check with `curl.exe http://192.168.68.92/lights/` and compare hashes.
  - The controller copy stays as a fallback and is not updated unless Jacob asks.

- **2026-12-11**: Added a home-screen icon for the page on the Pi.
  - The icon is drawn with Pillow by `/workspace/wled/icons/make_icon.py`. It shows a gold star above a curved string of red, green, white, gold and blue bulbs on a dark green-to-navy background.
  - Files in `/workspace/wled/icons/`:
    - `icon-192.png`, `icon-512.png`
    - `icon-maskable-192.png`, `icon-maskable-512.png` (artwork inside the safe zone, full-bleed background)
    - `apple-touch-icon.png` (180)
    - `favicon-32.png`, `favicon.ico`
    - `manifest.json`
  - The manifest is named `manifest.json` instead of `.webmanifest` because Debian's mime.types has no webmanifest type, and changing nginx would need sudo. It is served as application/json.
  - The manifest uses name "Holiday Lights", short_name "Lights", start_url and scope "/lights/", display standalone, and theme/background #0a261e. It lists the any and maskable icons.
  - The page `<head>` links `favicon.ico`, `favicon-32.png`, `apple-touch-icon.png` and `manifest.json` with relative paths, and sets theme-color. The previous master is `wled-holiday-presets.v8.html`. The new master is FB70A6E6….
  - Deployed to `/var/www/sites/lights/`: the page, its `index.html` copy, the icons and the manifest. `/var/www/sites/favicon.ico` is also in place.
  - All files return 200 with the right content types, and the hashes match.
  - Backup of the Pi files from before this change: `C:\Users\jjens\wled-backup\pi-before-icon-20261211-162606\`.
  - The controller fallback page was not changed and has no icons.
  - When deploying page updates, also update `lights/index.html`.
  - Jacob needs to remove the old phone shortcut and add it again, because Android caches the icon when the shortcut is created.

- **2026-12-11**: Icon v2. The star is replaced by the text "WLED" in DejaVu Sans Bold, warm white with a soft glow, with the string of lights moved down below it. The background is unchanged.
  - All sizes were regenerated, including the maskable versions, where the text and lights stay inside the safe zone. The text is still legible in favicon-32 and the .ico.
  - The previous star icons are in `/workspace/wled/icons/v1-star/`.
  - To get past cached icons, the page's icon and manifest links now end in `?v=2`, and so do the icon `src` values in `manifest.json`. The previous master is `wled-holiday-presets.v9.html`. The new master is C8133D74….
  - Deployed to the Pi: the page, its `index.html` copy, all icons, the manifest, and the root `favicon.ico`. Every served file matches the box by hash.
  - Backup of the Pi files from before this change: `C:\Users\jjens\wled-backup\pi-before-icon-v2-20261211-162822\`.
  - Jacob still needs to remove the phone shortcut and add it again to see the new icon.

- **2026-12-11**: Icon v3. Jacob's Samsung shortcut was cutting off "WLED" at the top and the lights at the bottom.
  - Changes, measured at 192 px: "WLED" moved down 10 px and the lights moved up 5 px.
  - The artwork was also shrunk: scale 0.92 → 0.76 for the normal icons and the apple icon, and 0.74 → 0.70 for the maskable icons.
  - Fit check (`icons/check_fit.py`): the farthest content is now at radius 0.365 of the icon size for the normal icons and 0.334 for the maskable ones. Before, it was 0.480 and 0.387. Everything is well inside a circular mask and the maskable safe zone (0.4).
  - Previews: `icons/preview-v3-circle.png` (old and new, plain and circle-cropped, plus maskable) and `icons/icon-192-circle.png`.
  - The previous v2 icons are in `icons/v2-wled/`.
  - The cache-buster is now `?v=3` in the page head and in the manifest. The previous master is `wled-holiday-presets.v10.html`. The new master is 113FCDFD….
  - Deployed to the Pi: the page, its `index.html` copy, all icons, the manifest, and the root `favicon.ico`. All match the box by hash.
  - Backup of the Pi files from before this change: `C:\Users\jjens\wled-backup\pi-before-icon-v3-20261211-163726\`.

- **2026-12-11**: Removed the page from the WLED controller, at Jacob's request. **The Pi is now the only host**: http://192.168.68.92/lights/. The box master is the Pi version (113FCDFD…).
  - Backup before removal: `C:\Users\jjens\wled-backup\before-controller-page-removal-20261211-170732\`. It holds the file list, `wled-holiday-presets.html` (E19C5E00…, 80442 bytes), `presets.json`, `cfg.json`, `wled-groups.json` and the state.
  - Deleted with `GET /edit?func=delete&path=/wled-holiday-presets.html`, which is what the `/edit` file manager's Delete option sends. The controller replied "File deleted".
  - Afterwards, `/edit?list=/` no longer lists the page, and GET `/wled-holiday-presets.html` returns 404.
  - `wled-groups.json`, `presets.json`, `cfg.json` and `MyHouse.JPG` (86040 bytes) are still on the controller. The Pi page reads groups from the controller, and the controller still sends `Access-Control-Allow-Origin: *`.
  - The lights' state is unchanged.
  - The controller copy of the page was older than the Pi version: it dates from before the Pi move and has no icons.
  - To restore it, upload the backup with curl.exe as usual.
  - `/edit` is WLED's built-in file manager. The Pi has no equivalent; its files are managed over SSH/scp.

- **2026-12-11**: Added a controller drop-down. It replaces the IP text box at the top.
  - Options: "WLED House lights (192.168.68.76)", the default on every load, and "WLED Christmas Tree (192.168.68.100)".
  - `?c=tree` opens the page on the tree. The old saved IP (`wledIp`) is no longer used.
  - The heading is now "WLED Lights".
  - Second controller: WLED-Christmas-Tree, 192.168.68.100, v16.0.1, **250 LEDs**. It has no `wled-groups.json` (404). It allows CORS (`Access-Control-Allow-Origin: *`).
  - Switching controllers resets the preset list, library, highlight and preview, then reconnects. A pending groups save is sent to the controller it belongs to before switching.
  - Per-controller browser storage: the house keeps the original keys (`wledHouse.library.v1`, `wledHouse.filter`, `wledHouse.lastPreset`, `wledHouse.peek`, `wledHouse.showHouse`). Other controllers use the same keys with `.<ip>` added.
  - Groups: if a controller has no groups file and the browser has no saved copy, the page builds default groups in the browser only. It no longer uploads a groups file just because the page was opened. The file is written only when groups or looks are saved.
  - LED count: the page reads `info.leds.count`. When a page preset or look is applied, segments that end at 719, or end past the controller's last LED, are changed to end at that controller's count. Starts (0, 3, 6) are kept. So on the tree, the 3-segment RGW twinkle spans 250.
  - On the tree, the house photo and the house show/hide button are hidden, and the preview heading reads "Live on the lights". The LED strip preview uses the controller's LED count.
  - Tested in headless Chrome on the box against simulated house (719 LEDs) and tree (250 LEDs, no groups file) controllers:
    - The default was House.
    - Switching worked, and the status line and highlight followed the selected controller.
    - Presets applied with stop 719 on the house and stop 250 on the tree.
    - Storage was kept separate per controller, and there was no cross-talk.
    - `?c=tree` worked, and a plain reload went back to House.
    - No groups file was created on the tree.
  - Deployed to the Pi (`/lights/` and its `index.html` copy), SHA256 5DE25838…, 85333 bytes.
  - Backup of the Pi files from before this change: `C:\Users\jjens\wled-backup\pi-before-controller-dropdown-20261211-171659\`. The previous master is `wled-holiday-presets.v11.html`.
  - Neither controller's lights or files were changed.

- **2026-12-13**: Dynamic controller drop-down (discovery on the Pi). **Staged on the box, not deployed yet**, because JENSEN_HOME_PC was offline.
  - Why: the tree controller moved from 192.168.68.100 to 192.168.68.98. Jacob wants the drop-down to always list the WLED controllers that are available, by their set names.
  - **Bug found in the deployed drop-down page (v12, 5DE25838…)**: the `CONTROLLERS` array in the script pointed at `127.0.0.1:8765` / `127.0.0.1:8766` (left over from the mock test), so on load the page tried to reach the device viewing it (the phone or PC) instead of the House. The new page removes that array, which fixes it.
  - Discovery: `/workspace/wled/pi/discover-wled.py` goes to `~/wled-pi/discover-wled.py` on the Pi. It probes every address in the Pi's /24 for `/json/info` (64 at a time, 1.5 s timeout) and keeps responses that have `ver`, `mac`, `name` and `leds.count`. It adds `avahi-browse -rtp _wled._tcp` results if that command exists. It writes `/var/www/sites/lights/controllers.json` atomically as `{updatedAt, controllers:[{name, ip, mac, leds, ver, lastSeen, stale}]}`, sorted by name. A controller that misses a scan is kept for 24 h with `stale: true`, and dropped if another live controller now has its IP. SHA256 BC4F7329….
  - Cron (Jacob's user crontab): `*/2 * * * * /usr/bin/python3 $HOME/wled-pi/discover-wled.py >/dev/null 2>&1`.
  - Page: the drop-down is built from `controllers.json` (no-cache), then from the last list cached in localStorage (`wledHouse.controllers`), then from the built-in WLED-House .76. Options show "name (IP)", plus " - offline?" for stale ones. The default is the controller whose name contains "house". A ↻ button, and opening or focusing the drop-down, re-reads the list. If the selected controller's IP changed, the page follows it by MAC. Per-controller settings are keyed by MAC (`base + ".m." + mac`). The old keys (unsuffixed for the House, `.` + IP for others) are copied over once; the tree also checks `.192.168.68.100` and `.192.168.68.98`. `?c=` matches by MAC, name, slug, or part of the name, so `?c=tree` still works. The house photo shows when the selected controller's name contains "house". LED-count scaling is unchanged.
  - New master: SHA256 DC659C93…, 93387 bytes. The previous master is `wled-holiday-presets.v12.html`.
  - Tested on the box with mock controllers in headless Chrome: the default is House, `?c=tree` and `?c=wled-christmas-tree` pick the tree, old filter and last-preset settings carried over, switching works, and with no list and no cache it falls back to House .76.
  - To deploy: copy `wled-holiday-presets.html` and `pi/discover-wled.py` to `C:\Users\jjens\wled-backup\pi-staging\`, then run `pi/deploy-discovery.ps1` on the PC. It backs up to `pi-before-discovery-<timestamp>\`, uploads, installs the cron entry, runs discovery once, and prints the hashes and `controllers.json`.

- **2026-12-13, deployed**: dynamic controller drop-down, "Find controllers" button, no scheduled scans, and the last selected controller is remembered.
  - **Discovery deploy (07:10 MT)**: the page DC659C93… went to the Pi. Backup: `C:\Users\jjens\wled-backup\pi-before-discovery-20261213-071045\`. Discovery found **WLED-Christmas-Tree 192.168.68.98** (mac a4e57c7ed3cc, 250 LEDs) and **WLED-House 192.168.68.76** (mac 7c9ebdfa1320, 719 LEDs), both v16.0.1.
  - The deployed v12 drop-down page had a leftover mock address (`127.0.0.1`) in its script. The new page fixes that.
  - **Jacob then asked for on-demand scanning only**: "I'd prefer to have the button to refresh controllers by calling the job instead of having the job run every 2 minutes." The `*/2` discover-wled.py cron entry was removed.
  - **Scan helper**: `~/wled-pi/scan-api.py` (python3 stdlib, SHA256 F9CEF45F…) listens on 0.0.0.0:8091. GET or POST `/scan` runs `discover-wled.py` and returns `controllers.json`. It sends CORS `*`, answers OPTIONS, runs only one scan at a time, and reuses a result from the last 10 s. It runs one scan when it starts. `~/wled-pi/start-scan-api.sh` starts it if `pgrep -f wled-pi/scan-api.py` finds nothing. Log: `~/wled-pi/scan-api.log`.
  - **Final crontab for jacob**:
    ```
    @reboot /bin/sh /home/jacob/wled-pi/start-scan-api.sh
    */5 * * * * /bin/sh /home/jacob/wled-pi/start-scan-api.sh
    ```
  - **Crontab gotcha**: when a multi-line script is piped to `ssh ... "bash -s"` from PowerShell, the lines arrive with CRLF, and `crontab -` then stores an empty or broken crontab. That happened twice. Install crontab entries with a direct `ssh ... 'printf ... | crontab -'` instead.
  - **Page**:
    - The ↻ button's tooltip and label are "Find controllers". It POSTs to `http://<location.hostname>:8091/scan`, shows "Scanning…", and rebuilds the drop-down from the result. If the helper can't be reached, it re-reads `controllers.json`.
    - Opening or focusing the drop-down only re-reads `controllers.json`; it never scans.
    - On open, the page loads the last `controllers.json`.
    - The last selected controller is remembered in `wledHouse.selectedController` ({key, name, ip, mac}). On load the order is: `?c=`, then the saved controller (by MAC through `controllers.json`, so an IP change is followed, otherwise by its saved IP), then a name containing "house", then built-in .76.
  - **Final page**: SHA256 B90020C4…, 95971 bytes, served as `/lights/`, `wled-holiday-presets.html` and `index.html`. Box copies of earlier versions: v13 = DC659C93 (discovery), v14 = 77111AC2 (scan button, interim), v15 = 77111AC2.
  - Backups: `pi-before-scan-button-20261213-071508\` and `pi-before-remember-controller-20261213-071622\`.
  - **Tests**:
    - From the PC, `curl http://192.168.68.92:8091/scan` returned HTTP 200 with both controllers in 7.3 s. A POST right after returned in 0.004 s (reused). OPTIONS returned 204 with CORS headers.
    - Headless Chrome on the box: the button added a newly found controller and kept House selected. With the helper down, the list stayed intact and there were no errors. Picking the tree and reloading kept the tree. `?c=house` overrode the saved choice. A saved tree was followed to a new IP.

- **2026-12-13 07:43 MT, deployed**: colored separators between presets, because Jacob couldn't tell which preset a group picker belonged to.
  - Each `.card` is now one boxed unit: a thin #2a2a2a outline, a 3px orange (#ff8c00, the page's accent) bottom edge, a slightly lighter #161616 background, 10–12px padding, and a 10px gap between cards. The box holds the preset button and its group picker and icon buttons, side by side on wide screens and stacked on phones (≤560px).
  - There is no separate group-assignment view; the group pickers are always shown on each card.
  - Page SHA256 6822332F…, served as `/lights/`, `wled-holiday-presets.html` and `index.html`. The previous master is `wled-holiday-presets.v16.html` (B90020C4…).
  - Backup: `C:\Users\jjens\wled-backup\pi-before-separators-20261213-074253\`.
  - Checked in headless Chrome at 390px and 760px wide: 12 cards, no errors. Screenshots: `/workspace/wled/separators-390.png` and `separators-760.png`.

- **2026-12-13 08:05 MT, deployed**: copy presets between controllers.
  - **Blank drop-down bug**: in the copy dialog, the "Save into" label (`#look-target-wrap`) was hidden, but `.look-form label { display: flex }` overrode the `hidden` attribute. Fixed globally with `[hidden] { display: none !important; }`. The other hidden elements (upload-page button, page-file input, house frame and diagram, house toggle) don't set `display`, so nothing else changed.
  - **Copy dialog**: copy mode now shows a "Copy to" drop-down listing the discovered controllers as "name (IP)", defaulting to the current controller. Save Preview is unchanged.
  - When another controller is picked, the page reads its `/json/info`, `/presets.json` and `/wled-groups.json`. The Group drop-down gets that controller's groups (its browser copy if newer, otherwise defaults if it has no file). It preselects the group with the same name as the source preset's group, else the first group. The name is made unique against the target's presets, built-in presets and looks.
  - **Saving to another controller**: the copy is stored as a saved look in the target's `wled-groups.json` (uploaded with the filename `wled-groups.json`, which creates the file if missing) and assigned to the chosen group. The target's browser cache (`wledHouse.library.v1.m.<mac>`) is updated too. Nothing is applied to the lights. Status: "Copied <name> to <controller> (<n> LEDs) in <group>." Copying to the same controller works as before.
  - **Scaling**: built-in page presets and page looks are treated as 719-LED designs; controller presets use the source controller's LED count. Segment starts are kept (so starts 0/3/6 stay aligned). A stop at or past the source count becomes exactly the target count; other stops scale proportionally and are clamped. A segment that would end up empty is turned off. grp/spc/of are unchanged.
  - **Limits**: playlists are copied unchanged and not scaled. A controller preset whose segments only partly cover its strip is scaled proportionally. The copy appears on the target as a page look, not a controller slot.
  - Page SHA256 35153044…, 104691 bytes, served as `/lights/`, `wled-holiday-presets.html` and `index.html`. The previous master is `wled-holiday-presets.v17.html` (6822332F…). Backup: `C:\Users\jjens\wled-backup\pi-before-cross-copy-20261213-080453\`.
  - **Tests** (headless Chrome against mock controllers only; nothing was written to the real controllers):
    - The blank "Save into" picker no longer shows in copy mode, and still shows in Save Preview.
    - Same-controller copy works as before.
    - House "Christmas Twinkle" copied to the tree became 0–250, in Christmas.
    - Tree "White Twinkle" (a controller preset, 0–250) copied to the house became 0–719, in Christmas.
    - The built-in "Twinkle Red Green White (3 each)" scaled to 250 keeps starts 0/3/6 with stops 250/247/244.
    - No `/json/state` posts were sent.
  - Afterwards, both real controllers have a `wled-groups.json` (house 4667 bytes, tree 1239 bytes), read-only check.

- **2026-12-13 08:10 MT, deployed**: simpler per-preset save button.
  - The `.save-preset` icon is now a floppy-disk save icon instead of the down-arrow-into-tray. Its title and aria-label are "Update [name] with the current lights".
  - Clicking it opens a new `#update-dialog`: "Replace [name] with what the lights show now?" with Cancel and Update, and no name field or drop-downs. For a controller preset it adds "This overwrites slot N on the controller." (plus the boot-preset note for slot 3). For a built-in page preset it adds that the built-in is replaced by a copy saved on the page.
  - Update does what the old card save did when replacing that preset, keeping its name and group: controller slot via `psave` with the same name, a saved look overwritten in place, or a built-in hidden and replaced by a page look with the same name and group. Save Preview and Copy are unchanged.
  - Page SHA256 3B115334…, 108521 bytes, served as `/lights/`, `wled-holiday-presets.html` and `index.html`. The previous master is `wled-holiday-presets.v18.html` (35153044…). Backup: `C:\Users\jjens\wled-backup\pi-before-save-confirm-20261213-080945\`.
  - **Tests** (headless Chrome, mock house): the dialog showed the right text with 0 inputs and Cancel/Update. Cancel closed it. Updating built-in "Soft Warm White" hid the built-in and saved a page look "Soft Warm White" in Christmas. Updating controller "Christmas 2" sent `{psave:6, n:"Christmas 2"}`. The mock doesn't emulate saving slots, so the final status stayed at "Reading the lights…". Copy still opens "Copy preset".

- **2026-12-13 08:47 MT**: removed the Test button, and Backup now downloads two files.
  - The Test button and its listener (which only called `reload`) are removed. Reload stays.
  - Backup downloads the selected controller's `presets.json` as `<ControllerName>-presets.json` and its `wled-groups.json` as `<ControllerName>-groups.json`, to the device's Downloads folder. The name comes from `/json/info`, or the discovery list, made filename-safe. The two downloads are 800 ms apart. If the groups file is missing (404), only the presets file is downloaded and the status says "This controller has no groups file yet." Otherwise the status reads "Downloaded WLED-House-presets.json and WLED-House-groups.json."
  - Page SHA256 1A84BC8D…, 109786 bytes. The previous master is `wled-holiday-presets.v19.html` (3B115334…).
  - Tests (headless Chrome, mocks): the buttons are ↻, Reload, Backup. House downloaded `WLED-House-presets.json` and `WLED-House-groups.json`. The tree, with no groups file, downloaded only `WLED-Christmas-Tree-presets.json` and showed the "no groups file yet" message.

- **2026-12-13 09:00 MT, deployed; Jacob confirmed it works off Wi-Fi**: Tailscale on the Pi for opening the lights page from outside the house.
  - The Pi's network is **192.168.68.0/22** (`eth0` is 192.168.68.92/22, broadcast 192.168.71.255, route `192.168.68.0/22 dev eth0`). That range covers the house (.76) and the tree (.98). IP forwarding is currently off. Tailscale isn't installed yet.
  - Script: `~/wled-pi/setup-tailscale.sh` on the Pi (SHA256 11CD13AD…, LF, bash syntax OK). Box copy: `/workspace/wled/pi/setup-tailscale.sh`. It uses `set -euo pipefail` and must run as root. It:
    - installs Tailscale with the official `install.sh` (skipped if already installed)
    - writes `/etc/sysctl.d/99-tailscale.conf` (IPv4 and IPv6 forwarding) and runs `sysctl --system`
    - runs `systemctl enable --now tailscaled`
    - runs `tailscale up --advertise-routes=192.168.68.0/22 --hostname=pi-homeserver`, which prints the login URL
    - prints `tailscale status` and the next steps

    It does not enable Tailscale SSH or an exit node, and it's safe to run again.
  - Jacob runs: `ssh -t jacob@192.168.68.92 "sudo bash ~/wled-pi/setup-tailscale.sh"`. He types his Pi password for sudo and opens the login link.
  - Afterwards:
    1. Admin console, Machines page: approve 192.168.68.0/22 for pi-homeserver (Subnets section, or ... menu, Edit route settings).
    2. Same page: ... menu, Disable key expiry.
    3. Install the Android app and sign in. Android accepts subnet routes by default.
    4. Test on mobile data: http://192.168.68.92/lights/
