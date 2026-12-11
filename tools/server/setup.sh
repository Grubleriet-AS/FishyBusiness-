#!/usr/bin/env bash
# Sets up the Hetzner server to serve Det Store Blå (docs/lansering.md G, 04.10.2026): Caddy with HTTPS from Let's Encrypt, a deploy
# user that GitHub Actions uploads to over SSH and that can do nothing but rsync into /srv/detstorebla, a firewall with only SSH, 80
# and 443 open, and automatic security updates. Since 05.11.2026 also the real-time relay (tools/server/rt, docs/planer/sanntid-posisjoner.md
# S2): Node, a user of its own, its secret in /etc/dsb-rt.env (made here, printed once as the line for the database's Vault), and the
# systemd service dsb-rt behind Caddy's /rt, restarted when GitHub uploads a new version. Since 08.12.2026 also the VHF talk relay
# (tools/server/vhf, steg 208, docs/planer/vhf-tale.md V2): dsb-vhf behind Caddy's /vhf, its two secrets in /etc/dsb-vhf.env, swapped in by
# the same dsb-rt-roll. For Ubuntu or Debian. Run once as root, on
# the server, straight from GitHub:
#
#   curl -fsSL https://raw.githubusercontent.com/Grubleriet-AS/FishyBusiness-/ccr-5e1ba2f4-pusvyd/tools/server/setup.sh | bash -s detstorebla.no
#
# or from a checkout: bash tools/server/setup.sh detstorebla.no ["ssh-ed25519 AAAA… github-deploy"]
#
# Without a key it makes the deploy key here and prints, at the end, the three values for the repo's Actions secrets (DEPLOY_HOST,
# DEPLOY_KNOWN_HOSTS, DEPLOY_KEY) and the command that deletes the private half afterwards, so the key never passes through a chat.
# It looks before it changes anything: the SSH port(s) stay open in the firewall, it stops if something else holds port 80 or 443,
# it keeps a Caddyfile that is not ours as a .bak, and it leaves the SSH login as it is. Running it again is safe.
set -euo pipefail
DOMAIN=${1:?the domain, e.g. detstorebla.no}; KEY=${2:-}
# The Cold Blue's address (steg 233, docs/planer/the-cold-blue.md): the same game and world on its own domain, English by default
DOMAIN_EN=${DSB_DOMAIN_EN:-thecoldbluegame.com}
REF=${DSB_REF:-ccr-5e1ba2f4-pusvyd}; RAW="https://raw.githubusercontent.com/Grubleriet-AS/FishyBusiness-/$REF/tools/server"
DKEY=/root/dsb-deploy; SITE=/srv/detstorebla
# Through a pipe (curl | bash) the script's own text is not to be had, and the fingerprint at the end is reckoned over it too: the
# script is fetched to a file, and that file is the one that runs (steg 230, 11.12.2026). From a checkout nothing is fetched.
# (So through a pipe it is always the script at $REF that runs, whatever was piped in: DSB_REF=<branch> for another one.)
HERE=${BASH_SOURCE[0]:-}
if [ -z "$HERE" ] || [ ! -f "$HERE" ]; then
  SELF=$(mktemp -d /tmp/dsb-setup.XXXXXX)/setup.sh
  curl -fsSL "$RAW/setup.sh" -o "$SELF"; bash -n "$SELF"
  exec bash "$SELF" "$@" </dev/null
fi
# The fingerprint of what this run installs (steg 230; tools/release/oppsett.py reckons the same over the files in the repository, and
# its selftest runs the lines between the two marks): one line «path sha256» for each file as it was fetched or stands installed, the
# newlines at its end counted as one; the lines sorted, and the first 32 hex digits of their sha256. Written at the end, when all of
# the above has gone through, to the one file the server shows of itself: https://$DOMAIN/oppsett.json (the fingerprint and the time,
# nothing else). The release gate (tools/release/slipp.py) reads it: a release that changes these files goes in the night only when
# the server shows the fingerprint they have in the commit being released.
# >>> avtrykk
FPL=""
fp(){ FPL+="$1 $(printf '%s\n' "$2" | sha256sum | cut -d' ' -f1)"$'\n'; }
fp_sum(){ printf '%s' "$FPL" | LC_ALL=C sort | sha256sum | cut -c1-32; }
# <<< avtrykk
OPPDIR=/var/lib/dsb-oppsett
say(){ printf '\n== %s\n' "$*"; }
[ "$(id -u)" = 0 ] || { echo "Run this as root (or with sudo)."; exit 1; }
. /etc/os-release; case "${ID:-}" in ubuntu|debian) ;; *) echo "This script is for Ubuntu or Debian, not ${ID:-unknown}."; exit 1;; esac
export DEBIAN_FRONTEND=noninteractive
fp setup.sh "$(cat "$HERE")"
# what an earlier run showed is taken away first: a run that stops midway must not leave the server saying it has the setup before
rm -f "$OPPDIR/oppsett.json"

# ---------- look first ----------
say "Checking the server"
IP4=$(ip -4 route get 1.1.1.1 2>/dev/null | awk '{for (i = 1; i < NF; i++) if ($i == "src") { print $(i + 1); exit }}' || true)
[ -n "$IP4" ] || IP4=$(hostname -I 2>/dev/null | awk '{print $1}' || true)
IP6=$(ip -6 route get 2606:4700:4700::1111 2>/dev/null | awk '{for (i = 1; i < NF; i++) if ($i == "src") { print $(i + 1); exit }}' || true)
echo "Address: ${IP4:-?}${IP6:+ and $IP6}"
# every port sshd listens on stays open, also with socket activation (ssh.socket on Ubuntu 22.10 and later)
SSHP=$( { echo 22; sshd -T 2>/dev/null | awk '$1 == "port" {print $2}';
          systemctl show ssh.socket -p Listen 2>/dev/null | grep -oE ':[0-9]+ ' | tr -d ': ';
          ss -Htlnp 2>/dev/null | awk '/"sshd"/ {sub(/.*:/, "", $4); print $4}'; } | grep -E '^[0-9]+$' | sort -un | tr '\n' ' ' || true)
echo "SSH ports kept open: $SSHP"
BUSY=$(ss -Htlnp '( sport = :80 or sport = :443 )' 2>/dev/null | grep -v '"caddy"' || true)
if [ -n "$BUSY" ]; then
  echo "Something else uses port 80 or 443, so Caddy cannot take over:"; echo "$BUSY"
  echo "Stop it first (for example: systemctl disable --now nginx apache2), then run this again."; exit 1
fi
KNOWN="80|443|$(echo $SSHP | tr ' ' '|')"
OTHER=$(ss -Htln 2>/dev/null | awk '{print $4}' | grep -vE '^(127\.|\[::1\]|\[::ffff:127\.)' | sed 's/.*://' | sort -un | grep -vxE "$KNOWN" | tr '\n' ' ' || true)
[ -n "$OTHER" ] && echo "Other open ports the firewall will close from outside: $OTHER"
DNS4=$(getent ahostsv4 "$DOMAIN" 2>/dev/null | awk '{print $1; exit}' || true)
if [ "$DNS4" = "$IP4" ]; then echo "$DOMAIN points here."
else echo "Note: $DOMAIN points to ${DNS4:-nothing yet}, not $IP4. Caddy gets the HTTPS certificate by itself once the DNS points here."; fi
DNST=$(getent ahostsv4 "test.$DOMAIN" 2>/dev/null | awk '{print $1; exit}' || true)
if [ "$DNST" = "$IP4" ]; then echo "test.$DOMAIN points here."
else echo "Note: test.$DOMAIN (the test edition) points to ${DNST:-nothing yet}, not $IP4. Its certificate comes once the DNS points here."; fi
DNSE=$(getent ahostsv4 "$DOMAIN_EN" 2>/dev/null | awk '{print $1; exit}' || true)
if [ "$DNSE" = "$IP4" ]; then echo "$DOMAIN_EN points here."
else echo "Note: $DOMAIN_EN (The Cold Blue) points to ${DNSE:-nothing yet}, not $IP4. Its certificate comes once the DNS points here."; fi

# ---------- packages, Caddy ----------
say "Installing Caddy, the firewall and automatic updates"
apt-get update -q
apt-get install -yq debian-keyring debian-archive-keyring apt-transport-https curl gnupg ufw unattended-upgrades rsync openssh-client openssl
if ! command -v caddy >/dev/null; then
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | gpg --dearmor --yes -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' > /etc/apt/sources.list.d/caddy-stable.list
  apt-get update -q && apt-get install -yq caddy
fi

# ---------- the deploy user: only rsync into /srv/detstorebla (rrsync), no shell, no forwarding ----------
say "The deploy user"
id deploy >/dev/null 2>&1 || adduser --disabled-password --gecos '' deploy
# current is the production (main), test the test edition on test.$DOMAIN (the working branch, L1a 10.11.2026); rrsync holds the key in $SITE
# From live-drift fase 4 (18.11.2026) current is a pointer to releases/<v>, the release job uploads into neste/, auto/ is the build that
# is about to go out, tried at test.$DOMAIN/auto/, and in/, out/ and status/ carry the questions, the answers and the brake's state
install -d -m 755 -o deploy -g deploy "$SITE" "$SITE/test" "$SITE/releases" "$SITE/auto" "$SITE/in" "$SITE/out" "$SITE/status"
[ -e "$SITE/current" ] || install -d -m 755 -o deploy -g deploy "$SITE/current"
install -d -m 700 -o deploy -g deploy /home/deploy/.ssh
NEWKEY=0
if [ -z "$KEY" ]; then
  if [ -f "$DKEY.pub" ]; then KEY=$(cat "$DKEY.pub")
  elif [ -s /home/deploy/.ssh/authorized_keys ] && [ "${DSB_NEWKEY:-0}" != 1 ]; then
    echo "The deploy user already has a key (the one in GitHub's DEPLOY_KEY), so it is kept. DSB_NEWKEY=1 makes a new one."
  else ssh-keygen -q -t ed25519 -N '' -C "github-deploy@$DOMAIN" -f "$DKEY"; KEY=$(cat "$DKEY.pub"); NEWKEY=1; fi
fi
if [ -n "$KEY" ]; then
  RR=$(command -v rrsync || ls /usr/share/doc/rsync/scripts/rrsync* 2>/dev/null | head -1 || true)
  # without rrsync the deploy key would get a shell on the server (restrict alone does not stop commands): stop instead (Ø6 funn 15)
  if [ -z "$RR" ]; then echo "rrsync was not found (it comes with rsync; on older Ubuntu: /usr/share/doc/rsync/scripts/rrsync). Install it and run this again." >&2; exit 1; fi
  echo "command=\"$RR $SITE\",restrict $KEY" > /home/deploy/.ssh/authorized_keys
  chown deploy:deploy /home/deploy/.ssh/authorized_keys; chmod 600 /home/deploy/.ssh/authorized_keys
fi
# a page to show until the first upload from GitHub replaces it
for d in current test; do
  if [ -z "$(ls -A "$SITE/$d")" ]; then
    printf '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Det Store Blå</title><body style="margin:0;min-height:100vh;display:grid;place-items:center;background:#07111d;color:#e8f0f8;font:18px system-ui,sans-serif"><p>Det Store Blå kommer snart.</p></body>\n' > "$SITE/$d/index.html"
    chown deploy:deploy "$SITE/$d/index.html"
  fi
done

# ---------- the real-time relay: Node, its user, its secret and the service (tools/server/rt/server.mjs) ----------
say "The real-time relay"
# Node 20 or newer; Ubuntu 24.04's own is 18, which has run out, so Node 22 (supported to April 2027) comes from NodeSource, signed,
# as Caddy comes from its own source. apt upgrade keeps it up to date (unattended-upgrades takes only Ubuntu's own security updates).
NODEV=$(node -v 2>/dev/null | sed -E 's/^v([0-9]+).*/\1/' || true)
if [ -z "$NODEV" ] || [ "$NODEV" -lt 20 ]; then
  curl -1sLf https://deb.nodesource.com/gpgkey/nodesource-repo.gpg.key | gpg --dearmor --yes -o /usr/share/keyrings/nodesource.gpg
  echo "deb [signed-by=/usr/share/keyrings/nodesource.gpg] https://deb.nodesource.com/node_22.x nodistro main" > /etc/apt/sources.list.d/nodesource.list
  apt-get update -q && apt-get install -yq nodejs
fi
NODE=$(command -v node); echo "Node $($NODE -v) at $NODE"
# a user of its own with no shell and no home; the code is the deploy user's (uploaded by GitHub to $SITE/rt), read-only to the service
id dsbrt >/dev/null 2>&1 || adduser --system --group --no-create-home --home /nonexistent --shell /usr/sbin/nologin dsbrt
install -d -m 755 -o deploy -g deploy "$SITE/rt"
# the secret the relay checks the database's tickets with (rt_ticket): made here once, 64 hex characters, readable only by root; systemd
# hands it to the service. The same value goes into the database's Vault (printed at the end), and nowhere else.
RTENV=/etc/dsb-rt.env; NEWRT=0
if ! grep -qE '^RT_SECRET=[0-9a-f]{64}' "$RTENV" 2>/dev/null; then (umask 077; printf 'RT_SECRET=%s\n' "$(openssl rand -hex 32)" > "$RTENV"); NEWRT=1; fi
chown root:root "$RTENV"; chmod 600 "$RTENV"
# The swap with a health check (18.11.2026, publisering.md «Utrullingen sjekker seg selv»): $SITE/rt is only the inbox GitHub
# uploads to; the service runs from /opt/dsb-rt/live, and dsb-rt-roll (tools/server/rt-roll.sh) copies a new version there, restarts,
# asks /stats, and puts the one before back by itself when the new one does not hold. Its answer is $SITE/rt-status/STATUS (root's folder; the
# deploy user can only read it), which the roll-out reads. A server set up before this keeps running the same files: they are copied to live below.
HERE=${BASH_SOURCE[0]:-}
if [ -n "$HERE" ] && [ -f "$(dirname "$HERE")/rt-roll.sh" ]; then RR_SRC=$(cat "$(dirname "$HERE")/rt-roll.sh"); else RR_SRC=$(curl -fsSL "$RAW/rt-roll.sh" || true); fi
# fetched before any unit is written: without it the old units stay as they were, and the relay with them
printf '%s' "$RR_SRC" | grep -q 'dsb-rt-roll' || { echo "tools/server/rt-roll.sh could not be fetched from $RAW, so the relay's units are left as they were. Try again (DSB_REF=<branch> if it is not on $REF yet)." >&2; exit 1; }
printf '%s\n' "$RR_SRC" > /usr/local/sbin/dsb-rt-roll.new && chmod 755 /usr/local/sbin/dsb-rt-roll.new && mv /usr/local/sbin/dsb-rt-roll.new /usr/local/sbin/dsb-rt-roll
fp rt-roll.sh "$(cat /usr/local/sbin/dsb-rt-roll)"
install -d -m 755 -o root -g root /opt/dsb-rt
install -d -m 755 -o root -g root "$SITE/rt-status"
cat > /etc/systemd/system/dsb-rt.service <<EOF
[Unit]
Description=Det Store Blå: the real-time relay (tools/server/rt)
After=network.target
ConditionPathExists=/opt/dsb-rt/live/server.mjs

[Service]
User=dsbrt
Group=dsbrt
EnvironmentFile=$RTENV
Environment=RT_HOST=127.0.0.1 RT_PORT=8787 RT_ORIGINS=https://$DOMAIN,https://www.$DOMAIN,https://$DOMAIN_EN,https://www.$DOMAIN_EN NODE_ENV=production
ExecStart=$NODE /opt/dsb-rt/live/server.mjs
Restart=always
RestartSec=2
RestartPreventExitStatus=78
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
PrivateDevices=yes
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectKernelLogs=yes
ProtectControlGroups=yes
ProtectClock=yes
ProtectHostname=yes
RestrictAddressFamilies=AF_INET AF_INET6 AF_UNIX
RestrictNamespaces=yes
RestrictRealtime=yes
RestrictSUIDSGID=yes
LockPersonality=yes
CapabilityBoundingSet=
SystemCallArchitectures=native
MemoryMax=1G
LimitNOFILE=65536

[Install]
WantedBy=multi-user.target
EOF
# GitHub uploads VERSION (the hash of the relay's files) last, and only when the files changed: then dsb-rt-roll swaps it in
cat > /etc/systemd/system/dsb-rt-reload.path <<EOF
[Unit]
Description=Det Store Blå: restart the real-time relay when GitHub has uploaded a new version

[Path]
PathChanged=$SITE/rt/VERSION
Unit=dsb-rt-reload.service

[Install]
WantedBy=multi-user.target
EOF
cat > /etc/systemd/system/dsb-rt-reload.service <<EOF
[Unit]
Description=Det Store Blå: swap in a new version of the real-time relay from GitHub, rolled back if it does not come up

[Service]
Type=oneshot
TimeoutStartSec=180
ExecStart=/usr/local/sbin/dsb-rt-roll
EOF
systemctl daemon-reload
systemctl enable dsb-rt.service dsb-rt-reload.path >/dev/null 2>&1
systemctl restart dsb-rt-reload.path
# the files the service ran before this (from the inbox) become the live version; dsb-rt-roll then restarts on them and checks them
if [ -f "$SITE/rt/server.mjs" ] && [ ! -f /opt/dsb-rt/live/server.mjs ]; then
  install -d -m 755 /opt/dsb-rt/live; cp -a "$SITE/rt/." /opt/dsb-rt/live/; chown -R root:root /opt/dsb-rt/live
  systemctl restart dsb-rt.service
fi
if [ -f "$SITE/rt/server.mjs" ]; then /usr/local/sbin/dsb-rt-roll; echo "The relay: $(systemctl is-active dsb-rt.service || true); $(cat "$SITE/rt-status/STATUS" 2>/dev/null)"
else echo "The relay's code comes with the next upload from GitHub; the service starts by itself then."; fi

# ---------- the VHF talk relay: its user, its secrets and the service (tools/server/vhf/server.mjs, steg 208, docs/planer/vhf-tale.md V2) ----------
say "The VHF talk relay"
# as the real-time relay: Node from above, a user of its own with no shell and no home, the code uploaded by GitHub to $SITE/vhf and
# swapped in with a health check by dsb-rt-roll (the same script, pointed at the vhf folders), listening only on 127.0.0.1:8788
id dsbvhf >/dev/null 2>&1 || adduser --system --group --no-create-home --home /nonexistent --shell /usr/sbin/nologin dsbvhf
install -d -m 755 -o deploy -g deploy "$SITE/vhf"
# two secrets, made here once, readable only by root: VHF_SECRET for the production's database (Vault vhf_secret), VHF_TEST_SECRET for
# the test project's (the test edition's players talk among themselves). Printed at the end as the lines for the two Vaults.
VHFENV=/etc/dsb-vhf.env; NEWVHF=0; NEWVHFT=0
(umask 077; touch "$VHFENV")
if ! grep -qE '^VHF_SECRET=[0-9a-f]{64}' "$VHFENV"; then (umask 077; printf 'VHF_SECRET=%s\n' "$(openssl rand -hex 32)" >> "$VHFENV"); NEWVHF=1; fi
if ! grep -qE '^VHF_TEST_SECRET=[0-9a-f]{64}' "$VHFENV"; then (umask 077; printf 'VHF_TEST_SECRET=%s\n' "$(openssl rand -hex 32)" >> "$VHFENV"); NEWVHFT=1; fi
# (steg 210, V4) where the relay sends the hour's counts for the admin (vhf_stats_put): the two databases' URLs and the game's
# publishable keys, from src/data/cloud.json (nothing secret: the same as in every player's page), written once
if ! grep -qE '^VHF_DB_URL=' "$VHFENV"; then
  if [ -n "$HERE" ] && [ -f "$(dirname "$HERE")/../../src/data/cloud.json" ]; then CJ=$(cat "$(dirname "$HERE")/../../src/data/cloud.json"); else CJ=$(curl -fsSL "${RAW%/tools/server}/src/data/cloud.json" || true); fi
  VDB=$(printf '%s' "$CJ" | $NODE -e 'let s="";process.stdin.on("data",d=>s+=d).on("end",()=>{try{const c=JSON.parse(s),t=c.test||{};console.log([c.supabaseUrl,c.supabaseAnon,t.supabaseUrl,t.supabaseAnon].map(x=>x||"").join(" "))}catch(e){}})')
  read -r VU VK VTU VTK <<<"$VDB"
  if [ -n "${VU:-}" ] && [ -n "${VK:-}" ]; then (umask 077; printf 'VHF_DB_URL=%s\nVHF_DB_KEY=%s\n' "$VU" "$VK" >> "$VHFENV"); fi
  if [ -n "${VTU:-}" ] && [ -n "${VTK:-}" ]; then (umask 077; printf 'VHF_TEST_DB_URL=%s\nVHF_TEST_DB_KEY=%s\n' "$VTU" "$VTK" >> "$VHFENV"); fi
fi
chown root:root "$VHFENV"; chmod 600 "$VHFENV"
install -d -m 755 -o root -g root /opt/dsb-vhf
install -d -m 755 -o root -g root "$SITE/vhf-status"
cat > /etc/systemd/system/dsb-vhf.service <<EOF
[Unit]
Description=Det Store Blå: the VHF talk relay (tools/server/vhf)
After=network.target
ConditionPathExists=/opt/dsb-vhf/live/server.mjs

[Service]
User=dsbvhf
Group=dsbvhf
EnvironmentFile=$VHFENV
Environment=VHF_HOST=127.0.0.1 VHF_PORT=8788 VHF_ORIGINS=https://$DOMAIN,https://www.$DOMAIN,https://$DOMAIN_EN,https://www.$DOMAIN_EN VHF_TEST_ORIGINS=https://test.$DOMAIN NODE_ENV=production
ExecStart=$NODE /opt/dsb-vhf/live/server.mjs
Restart=always
RestartSec=2
RestartPreventExitStatus=78
# the boats' positions (dsb-rt, weight 100) go first when the machine is busy; the talk waits
CPUWeight=50
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
PrivateDevices=yes
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectKernelLogs=yes
ProtectControlGroups=yes
ProtectClock=yes
ProtectHostname=yes
RestrictAddressFamilies=AF_INET AF_INET6 AF_UNIX
RestrictNamespaces=yes
RestrictRealtime=yes
RestrictSUIDSGID=yes
LockPersonality=yes
CapabilityBoundingSet=
SystemCallArchitectures=native
MemoryMax=512M
LimitNOFILE=65536

[Install]
WantedBy=multi-user.target
EOF
VHFROLL="DSB_RT_IN=$SITE/vhf DSB_RT_STATUS_DIR=$SITE/vhf-status DSB_RT_BASE=/opt/dsb-vhf DSB_RT_SVC=dsb-vhf.service DSB_RT_URL=http://127.0.0.1:8788/stats DSB_RT_LOCK=/run/dsb-vhf-roll.lock"
cat > /etc/systemd/system/dsb-vhf-reload.path <<EOF
[Unit]
Description=Det Store Blå: restart the VHF talk relay when GitHub has uploaded a new version

[Path]
PathChanged=$SITE/vhf/VERSION
Unit=dsb-vhf-reload.service

[Install]
WantedBy=multi-user.target
EOF
cat > /etc/systemd/system/dsb-vhf-reload.service <<EOF
[Unit]
Description=Det Store Blå: swap in a new version of the VHF talk relay from GitHub, rolled back if it does not come up

[Service]
Type=oneshot
TimeoutStartSec=180
Environment=$VHFROLL
ExecStart=/usr/local/sbin/dsb-rt-roll
EOF
systemctl daemon-reload
systemctl enable dsb-vhf.service dsb-vhf-reload.path >/dev/null 2>&1
systemctl restart dsb-vhf-reload.path
if [ -f "$SITE/vhf/server.mjs" ]; then env $VHFROLL /usr/local/sbin/dsb-rt-roll; echo "The VHF relay: $(systemctl is-active dsb-vhf.service || true); $(cat "$SITE/vhf-status/STATUS" 2>/dev/null)"
else echo "The VHF relay's code comes with the next upload from GitHub (from main); the service starts by itself then."; fi

# ---------- the site ----------
say "The site"
# next to the script in a checkout, or from the same branch on GitHub when the script came through curl | bash
HERE=${BASH_SOURCE[0]:-}
if [ -n "$HERE" ] && [ -f "$(dirname "$HERE")/Caddyfile" ]; then CF=$(cat "$(dirname "$HERE")/Caddyfile"); else CF=$(curl -fsSL "$RAW/Caddyfile"); fi
if [ -f /etc/caddy/Caddyfile ] && ! grep -q 'Det Store Blå' /etc/caddy/Caddyfile; then cp /etc/caddy/Caddyfile "/etc/caddy/Caddyfile.bak-$(date +%Y%m%d-%H%M%S)"; fi
# the new one is checked before it takes the old one's place (06.11.2026): an invalid file in /etc/caddy would leave the running Caddy
# as it is, but take the site down at Caddy's next restart (an update, a reboot). The one before is kept as Caddyfile.prev.
CFN=$(mktemp /etc/caddy/Caddyfile.new.XXXXXX)
# (the domains go into a copy: CF itself stays the file as it is in the repository, for its fingerprint below)
CFD=${CF//@DOMAIN_EN@/$DOMAIN_EN}
printf '%s\n' "${CFD//@DOMAIN@/$DOMAIN}" > "$CFN"
if ! caddy validate --config "$CFN" --adapter caddyfile >/dev/null; then
  echo "The new Caddyfile does not validate, so the running one is left as it is (the new one is in $CFN to look at)." >&2; exit 1
fi
if [ -f /etc/caddy/Caddyfile ]; then cp /etc/caddy/Caddyfile /etc/caddy/Caddyfile.prev; fi
mv "$CFN" /etc/caddy/Caddyfile; chmod 644 /etc/caddy/Caddyfile
fp Caddyfile "$CF"
# the folder of the one file the server shows of its own setup (Caddy's /oppsett.json): root's, outside the site's folders, so the
# upload user cannot write it. The file itself is written last, below
install -d -m 755 -o root -g root "$OPPDIR"
systemctl enable --now caddy >/dev/null 2>&1 || true
systemctl reload caddy || systemctl restart caddy

# ---------- the firewall and the updates ----------
say "The firewall and automatic updates"
for p in $SSHP; do ufw allow "$p/tcp" >/dev/null; done
ufw allow 80/tcp >/dev/null; ufw allow 443/tcp >/dev/null; ufw --force enable >/dev/null
ufw status | sed -n '1,20p'
dpkg-reconfigure -f noninteractive unattended-upgrades

# ---------- the watch on the database (tools/server/vakt, steg 138): a push through ntfy.sh when Supabase does not answer ----------
say "The watch on the database"
# (fetched into a variable first, so what runs is what the fingerprint is reckoned over)
if [ -n "$HERE" ] && [ -f "$(dirname "$HERE")/vakt/setup.sh" ]; then VS=$(cat "$(dirname "$HERE")/vakt/setup.sh"); bash "$(dirname "$HERE")/vakt/setup.sh"
else VS=$(curl -fsSL "$RAW/vakt/setup.sh"); printf '%s\n' "$VS" | DSB_REF=$REF bash; fi
fp vakt/setup.sh "$VS"
fp vakt/vakt.sh "$(cat /opt/dsb-vakt/vakt.sh)"

# ---------- what goes into GitHub ----------
# ---------- the editions and the emergency brake (live-drift fase 4, 18.11.2026): tools/server/utgave.py and tools/server/vakt/brems.py ----------
say "The editions and the emergency brake"
UDIR=/opt/dsb-utgave; install -d -m 755 -o root -g root "$UDIR"
for f in utgave.py vakt/brems.py; do
  if [ -n "$HERE" ] && [ -f "$(dirname "$HERE")/$f" ]; then cp "$(dirname "$HERE")/$f" "$UDIR/$(basename "$f").new"; else curl -fsSL "$RAW/$f" -o "$UDIR/$(basename "$f").new"; fi
  python3 -m py_compile "$UDIR/$(basename "$f").new" && mv "$UDIR/$(basename "$f").new" "$UDIR/$(basename "$f")"
done
chown root:root "$UDIR"/*.py; chmod 644 "$UDIR"/*.py; rm -rf "$UDIR/__pycache__"
# (the installed copies: one that did not compile was left as it was, and the fingerprint then says so)
fp utgave.py "$(cat "$UDIR/utgave.py")"
fp vakt/brems.py "$(cat "$UDIR/brems.py")"
# current/ as a folder (before fase 4) becomes releases/<v> and the pointer, once; the site is served from the same files all the while
runuser -u deploy -- python3 "$UDIR/utgave.py" omgjor
cat > /etc/systemd/system/dsb-utgave.service <<EOF
[Unit]
Description=Det Store Blå: a new edition of the production (the pointer swapped in one step)

[Service]
Type=oneshot
User=deploy
Group=deploy
ExecStart=/usr/bin/python3 $UDIR/utgave.py bytt
TimeoutStartSec=600
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
ReadWritePaths=$SITE
EOF
cat > /etc/systemd/system/dsb-utgave.path <<EOF
[Unit]
Description=Det Store Blå: swap the production's edition when the release job has asked

[Path]
PathChanged=$SITE/in/utgave
Unit=dsb-utgave.service

[Install]
WantedBy=multi-user.target
EOF
cat > /etc/systemd/system/dsb-brems.service <<EOF
[Unit]
Description=Det Store Blå: the emergency brake, two hours after each release (tools/server/vakt/brems.py)
After=network-online.target
Wants=network-online.target

[Service]
Type=oneshot
User=deploy
Group=deploy
EnvironmentFile=-/etc/dsb-vakt.env
ExecStart=/usr/bin/python3 $UDIR/brems.py
TimeoutStartSec=50
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
ReadWritePaths=$SITE
EOF
cat > /etc/systemd/system/dsb-brems.timer <<EOF
[Unit]
Description=Det Store Blå: the emergency brake, once a minute

[Timer]
OnBootSec=2min
OnUnitActiveSec=1min
AccuracySec=10s

[Install]
WantedBy=timers.target
EOF
systemctl daemon-reload
systemctl enable dsb-utgave.path dsb-brems.timer >/dev/null 2>&1
systemctl restart dsb-utgave.path dsb-brems.timer
echo "The production: $(runuser -u deploy -- python3 "$UDIR/utgave.py" status | head -1)"
echo "The brake: $(systemctl is-active dsb-brems.timer), the editions: $(systemctl is-active dsb-utgave.path)"
# the canary (steg 222, G4 of docs/planer/grunnmuren.md): nothing more to install. Caddy's lines came with the Caddyfile above, and
# utgave.py and brems.py just installed know the rest; the folders (kanari, kanarier) are made by utgave.py as the upload user when a
# canary starts. It stays unused until the repository variable KANARI is set to on. The trial of the routing: docs/spill-dette/222.md
echo "The canary: $(runuser -u deploy -- python3 "$UDIR/utgave.py" kanari | tr '\n' ' ')"

# ---------- what this run installed, shown to the release gate (steg 230; the fingerprint is explained at the top) ----------
OPP=$(fp_sum)
printf '{"avtrykk":"%s","tid":"%s"}\n' "$OPP" "$(date -u +%Y-%m-%dT%H:%MZ)" > "$OPPDIR/.oppsett.json"
chown root:root "$OPPDIR/.oppsett.json"; chmod 644 "$OPPDIR/.oppsett.json"; mv -f "$OPPDIR/.oppsett.json" "$OPPDIR/oppsett.json"
echo "The setup's fingerprint: $OPP, shown at https://$DOMAIN/oppsett.json (in the repository, python3 tools/release/oppsett.py says whether it is the one the next release needs)"

say "Done"
echo "Caddy serves $SITE/current at https://$DOMAIN and $SITE/test at https://test.$DOMAIN (a placeholder page until the first upload)."
echo "If the server has a firewall in Hetzner's console (Firewalls), it must let in TCP 80 and 443 too."
echo "The real-time relay listens on 127.0.0.1:8787 behind Caddy's /rt: systemctl status dsb-rt, journalctl -u dsb-rt, curl -s 127.0.0.1:8787/stats"
echo "The VHF talk relay listens on 127.0.0.1:8788 behind Caddy's /vhf (also on test.$DOMAIN): systemctl status dsb-vhf, journalctl -u dsb-vhf, curl -s 127.0.0.1:8788/stats"
if [ "$NEWRT" = 1 ]; then
  cat <<EOF

The real-time relay's secret was made now ($RTENV). Put the same secret in the database once: Supabase -> SQL Editor, after the
migration supabase/migrations/20261105160000_rt_ticket.sql, run this one line (do not paste it into a chat, a file or the repo):

  select vault.create_secret('$(sed -n 's/^RT_SECRET=//p' "$RTENV")', 'rt_secret', 'Sanntidsreléet (rt_ticket)');

EOF
else echo "The relay's secret is kept from before ($RTENV); the database has the same in Vault as rt_secret."; fi
if [ "$NEWVHF" = 1 ] || [ "$NEWVHFT" = 1 ]; then
  cat <<EOF

The VHF talk relay's secrets were made now ($VHFENV). Put each in its own database once: Supabase -> SQL Editor, after the migration
supabase/migrations/20261208090000_vhf_ticket.sql, run the one line for each project (do not paste them into a chat, a file or the repo).
EOF
  if [ "$NEWVHF" = 1 ]; then
    echo; echo "The production (detstorebla.no):"; echo
    echo "  select vault.create_secret('$(sed -n 's/^VHF_SECRET=//p' "$VHFENV")', 'vhf_secret', 'VHF-talereléet (vhf_ticket)');"
  fi
  if [ "$NEWVHFT" = 1 ]; then
    echo; echo "The test project (test.detstorebla.no):"; echo
    echo "  select vault.create_secret('$(sed -n 's/^VHF_TEST_SECRET=//p' "$VHFENV")', 'vhf_secret', 'VHF-talereléet, testutgaven (vhf_ticket)');"
  fi
  echo
else echo "The VHF relay's secrets are kept from before ($VHFENV); the two databases have them in Vault as vhf_secret."; fi
if [ -f "$DKEY" ]; then
  [ "$NEWKEY" = 1 ] || echo "(The key was made on an earlier run; if GitHub already has it, nothing needs to change there.)"
  cat <<EOF

Put these three in GitHub: the repository → Settings → Secrets and variables → Actions → New repository secret.

---- Name: DEPLOY_HOST ----
$IP4

---- Name: DEPLOY_KNOWN_HOSTS ----
$(for f in /etc/ssh/ssh_host_ed25519_key.pub /etc/ssh/ssh_host_ecdsa_key.pub /etc/ssh/ssh_host_rsa_key.pub; do [ -f "$f" ] && awk -v h="$IP4,$DOMAIN" '{print h, $1, $2}' "$f"; done)

---- Name: DEPLOY_KEY (all the lines, BEGIN and END too) ----
$(cat "$DKEY")

When all three are saved in GitHub, delete the private key from this server:
  shred -u $DKEY
EOF
fi
