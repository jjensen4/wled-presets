#!/usr/bin/env python3
"""Find WLED controllers on the local /24 and write lights/controllers.json.

Runs from Jacob's user crontab every 2 minutes. No sudo needed.
Controllers missing from one scan are kept for KEEP_SECONDS with "stale": true.
"""
import concurrent.futures
import ipaddress
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

OUT = "/var/www/sites/lights/controllers.json"
TIMEOUT = 1.5
KEEP_SECONDS = 24 * 3600


def local_subnet():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("192.168.68.1", 80))
        ip = s.getsockname()[0]
    except OSError:
        ip = "192.168.68.92"
    finally:
        s.close()
    return ipaddress.ip_network(ip + "/24", strict=False), ip


def probe(ip):
    try:
        req = urllib.request.Request("http://%s/json/info" % ip, headers={"User-Agent": "wled-discovery"})
        with urllib.request.urlopen(req, timeout=TIMEOUT) as res:
            info = json.loads(res.read(65536).decode("utf-8", "replace"))
    except Exception:
        return None
    if not isinstance(info, dict):
        return None
    leds = info.get("leds")
    if "ver" not in info or "mac" not in info or "name" not in info or not isinstance(leds, dict) or "count" not in leds:
        return None
    return {
        "name": str(info.get("name") or "WLED"),
        "ip": ip,
        "mac": str(info.get("mac") or "").lower(),
        "leds": leds.get("count"),
        "ver": str(info.get("ver") or ""),
    }


def mdns_ips():
    if not shutil.which("avahi-browse"):
        return []
    try:
        out = subprocess.run(["avahi-browse", "-rtp", "_wled._tcp"], capture_output=True, text=True, timeout=8).stdout
    except Exception:
        return []
    ips = []
    for line in out.splitlines():
        parts = line.split(";")
        if len(parts) > 7 and parts[0] == "=" and parts[2] == "IPv4":
            ips.append(parts[7])
    return ips


def load_previous():
    try:
        with open(OUT) as f:
            data = json.load(f)
        return data.get("controllers", []) if isinstance(data, dict) else data
    except Exception:
        return []


def main():
    net, me = local_subnet()
    targets = [str(h) for h in net.hosts() if str(h) != me]
    for ip in mdns_ips():
        if ip not in targets:
            targets.append(ip)
    found = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=64) as pool:
        for result in pool.map(probe, targets):
            if result:
                found.append(result)

    now = int(time.time())
    by_mac = {}
    for old in load_previous():
        if isinstance(old, dict) and old.get("mac"):
            by_mac[old["mac"]] = old
    seen = set()
    for c in found:
        c["lastSeen"] = now
        c["stale"] = False
        by_mac[c["mac"]] = c
        seen.add(c["mac"])
    result = []
    for mac, c in by_mac.items():
        if mac in seen:
            result.append(c)
            continue
        if now - int(c.get("lastSeen") or 0) <= KEEP_SECONDS:
            c = dict(c)
            c["stale"] = True
            result.append(c)
    # If the same IP now belongs to a different controller, drop the stale one holding it.
    live_ips = {c["ip"] for c in result if not c.get("stale")}
    result = [c for c in result if not c.get("stale") or c["ip"] not in live_ips]
    result.sort(key=lambda c: (c["name"].lower(), c["ip"]))

    payload = {"updatedAt": now, "controllers": result}
    folder = os.path.dirname(OUT)
    fd, tmp = tempfile.mkstemp(prefix=".controllers-", suffix=".json", dir=folder)
    with os.fdopen(fd, "w") as f:
        json.dump(payload, f, indent=1)
        f.write("\n")
    os.chmod(tmp, 0o644)
    os.replace(tmp, OUT)
    if "-v" in sys.argv:
        print(json.dumps(payload, indent=1))


if __name__ == "__main__":
    main()
