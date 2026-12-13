#!/bin/bash
# Set up Tailscale on pi-homeserver as a subnet router for the home network,
# so the lights page can be opened from outside the house.
# Run as root:  sudo bash ~/wled-pi/setup-tailscale.sh
# Safe to run again. Does not enable Tailscale SSH or an exit node.
set -euo pipefail

SUBNET="192.168.68.0/22"
HOST="pi-homeserver"

if [ "$(id -u)" -ne 0 ]; then
  echo "Please run with sudo: sudo bash ~/wled-pi/setup-tailscale.sh" >&2
  exit 1
fi

echo "== Installing Tailscale (official installer) =="
if command -v tailscale >/dev/null 2>&1 && command -v tailscaled >/dev/null 2>&1; then
  echo "Tailscale is already installed: $(tailscale version | head -1)"
else
  curl -fsSL https://tailscale.com/install.sh | sh
fi

echo "== Enabling IP forwarding =="
cat > /etc/sysctl.d/99-tailscale.conf <<'SYSCTL'
# Tailscale subnet router: forward traffic between the tailnet and the home network
net.ipv4.ip_forward = 1
net.ipv6.conf.all.forwarding = 1
SYSCTL
sysctl --system >/dev/null
echo "net.ipv4.ip_forward = $(cat /proc/sys/net/ipv4/ip_forward)"

echo "== Starting tailscaled =="
systemctl enable --now tailscaled

echo "== Connecting to Tailscale =="
echo "If a login link is printed below, open it in a browser and sign in to your Tailscale account."
tailscale up --advertise-routes="$SUBNET" --hostname="$HOST"

echo
echo "== Tailscale status =="
tailscale status || true

cat <<NEXT

Next steps:
  1. In the Tailscale admin console (https://login.tailscale.com/admin/machines), open pi-homeserver.
     In the Subnets section, approve $SUBNET and select Save.
     Or use the ... menu on the pi-homeserver row -> Edit route settings, tick $SUBNET, Save.
  2. On the same Machines page, open the ... menu on the pi-homeserver row and choose Disable key expiry.
  3. Install the Tailscale app on your phone, sign in with the same account, and turn it on.
  4. Away from home (for example on mobile data), open http://192.168.68.92/lights/
NEXT
