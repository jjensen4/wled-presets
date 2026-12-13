#!/bin/bash
# Run on pi-homeserver as jacob:  sudo bash setup-pi-web.sh
# Installs nginx and lays out /var/www/sites so jacob can update sites without sudo.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y nginx

install -d -o jacob -g jacob -m 755 /var/www/sites /var/www/sites/lights
if [ ! -e /var/www/sites/index.html ]; then
cat > /var/www/sites/index.html <<'HTML'
<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>pi-homeserver</title>
<style>body{font-family:-apple-system,"Segoe UI",Roboto,sans-serif;background:#111;color:#eee;max-width:640px;margin:40px auto;padding:0 16px}a{color:#9ecbff;font-size:1.15rem}li{margin:10px 0}</style>
</head><body>
<h1>pi-homeserver</h1>
<ul>
  <li><a href="/lights/">Holiday lights (WLED presets)</a></li>
</ul>
</body></html>
HTML
fi
chown jacob:jacob /var/www/sites/index.html

cat > /etc/nginx/sites-available/sites <<'NGINX'
server {
    listen 80 default_server;
    listen [::]:80 default_server;
    server_name _;

    root /var/www/sites;
    index index.html;

    location / {
        try_files $uri $uri/ =404;
    }

    # Short address for the holiday lights page.
    location = /lights { return 302 /lights/; }

    # Controller files the lights page reads that sit next to it.
    location = /wled-holiday-presets.html { return 302 /lights/wled-holiday-presets.html; }
}
NGINX
rm -f /etc/nginx/sites-enabled/default
ln -sf /etc/nginx/sites-available/sites /etc/nginx/sites-enabled/sites
nginx -t
systemctl enable --now nginx
systemctl reload nginx
echo "nginx ready: http://$(hostname -I | awk '{print $1}')/"
