#!/usr/bin/env bash
# Navoi Zentrum boti — Linux serverga (Google Cloud / Oracle / har qanday Debian/Ubuntu) o'rnatish.
# Ishlatish (serverning SSH oynasida):
#   curl -fsSL https://raw.githubusercontent.com/Dona7s/navoiy-bot/main/deploy/install.sh | sudo bash
# Qayta ishga tushirsangiz — sozlamalarni yangilaydi, ma'lumotlar o'chmaydi.
set -euo pipefail

REPO="${REPO:-Dona7s/navoiy-bot}"
DIR="${INSTALL_DIR:-/opt/navoiy-bot}"
SERVICE=navoiy-bot
RUN_USER="${SUDO_USER:-$(logname 2>/dev/null || echo root)}"
HOME_DIR=$(getent passwd "$RUN_USER" | cut -d: -f6)

say() { printf '\n\033[1;32m==> %s\033[0m\n' "$*"; }
ask() {  # ask "Savol" VAR [default]
  local prompt=$1 var=$2 def=${3:-} val
  if [ -n "$def" ]; then prompt="$prompt [$def]"; fi
  read -r -p "$prompt: " val </dev/tty || true
  printf -v "$var" '%s' "${val:-$def}"
}

[ "$(id -u)" -eq 0 ] || { echo "Iltimos, sudo bilan ishga tushiring."; exit 1; }

say "1/6 Kerakli dasturlar o'rnatilmoqda (2-3 daqiqa)..."
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq git python3 python3-venv python3-pip ca-certificates >/dev/null
# Kichik serverlarda (1 GB RAM) xotira yetishi uchun swap
if [ -z "$(swapon --show)" ] && [ ! -f /swapfile ]; then
  { fallocate -l 1G /swapfile && chmod 600 /swapfile && mkswap /swapfile >/dev/null && swapon /swapfile \
    && echo '/swapfile none swap sw 0 0' >> /etc/fstab; } || echo "(swap yaratilmadi — muhim emas)"
fi

say "2/6 Bot kodi GitHub'dan yuklanmoqda..."
URL="https://github.com/$REPO.git"
SRC=$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")/.." 2>/dev/null && pwd || true)
if [ ! -d "$DIR/.git" ] && [ -n "$SRC" ] && [ -d "$SRC/.git" ] && [ -d "$SRC/bot" ] && [ "$SRC" != "$DIR" ]; then
  # Skript yuklab olingan nusxa ichidan ishga tushirilgan (yopiq repo, token bilan)
  cp -a "$SRC" "$DIR"
fi
grep -qx "$DIR" <<< "$(git config --global --get-all safe.directory || true)" || git config --global --add safe.directory "$DIR"
if [ -d "$DIR/.git" ]; then
  git -C "$DIR" pull -q
else
  if ! git clone -q "$URL" "$DIR" 2>/dev/null; then
    echo "Repo yopiq (private). GitHub token kerak (faqat o'qish huquqi bilan)."
    ask "GitHub token" GH_TOKEN
    git clone -q "https://x-access-token:${GH_TOKEN}@github.com/$REPO.git" "$DIR"
  fi
fi

say "3/6 Python kutubxonalari o'rnatilmoqda..."
python3 -m venv "$DIR/.venv"
"$DIR/.venv/bin/pip" install -q --upgrade pip
"$DIR/.venv/bin/pip" install -q -r "$DIR/requirements.txt"

say "4/6 Sozlamalar (.env)"
ENV="$DIR/.env"
get_env() { [ -f "$ENV" ] && grep -E "^$1=" "$ENV" | head -1 | cut -d= -f2- || true; }
ask "BotFather bergan BOT_TOKEN" BOT_TOKEN "$(get_env BOT_TOKEN)"
ask "Admin guruh ID (ADMIN_CHAT_ID, hozircha bilmasangiz Enter bosing)" ADMIN_CHAT_ID "$(get_env ADMIN_CHAT_ID)"
ask "Google jadval ID (GOOGLE_SHEET_ID, bo'lmasa Enter)" GOOGLE_SHEET_ID "$(get_env GOOGLE_SHEET_ID)"
ask "Anthropic API kaliti (AI uchun, bo'lmasa Enter)" ANTHROPIC_API_KEY "$(get_env ANTHROPIC_API_KEY)"

GOOGLE_CREDENTIALS_JSON="$(get_env GOOGLE_CREDENTIALS_JSON)"
JSON_FILE=$(grep -l '"type": *"service_account"' "$HOME_DIR"/*.json 2>/dev/null | head -1 || true)
if [ -n "$JSON_FILE" ]; then
  echo "Google kalit fayli topildi: $JSON_FILE"
  # base64 — .env faylida maxsus belgilar muammo qilmasligi uchun
  GOOGLE_CREDENTIALS_JSON=$(python3 -c 'import base64,json,sys; print(base64.b64encode(json.dumps(json.load(open(sys.argv[1]))).encode()).decode())' "$JSON_FILE")
  mkdir -p "$DIR/secrets" && mv "$JSON_FILE" "$DIR/secrets/" && chmod 600 "$DIR/secrets/"*
elif [ -z "$GOOGLE_CREDENTIALS_JSON" ]; then
  echo "Google kalit (.json) fayli topilmadi — Google Sheets'siz ishga tushadi (keyin qo'shish mumkin)."
fi

umask 077
cat > "$ENV" <<ENVEOF
BOT_TOKEN=$BOT_TOKEN
ADMIN_CHAT_ID=$ADMIN_CHAT_ID
GOOGLE_SHEET_ID=$GOOGLE_SHEET_ID
GOOGLE_CREDENTIALS_JSON=$GOOGLE_CREDENTIALS_JSON
ANTHROPIC_API_KEY=$ANTHROPIC_API_KEY
AI_DAILY_LIMIT=30
ENVEOF
umask 022
mkdir -p "$DIR/data"

say "5/6 Bot doimiy ishlaydigan qilib sozlanmoqda..."
cat > /etc/systemd/system/$SERVICE.service <<EOF2
[Unit]
Description=Navoi Zentrum Telegram bot
After=network-online.target
Wants=network-online.target

[Service]
WorkingDirectory=$DIR
ExecStart=$DIR/.venv/bin/python -m bot.main
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF2

# GitHub'da o'zgarish bo'lsa (masalan content.yaml) — har 5 daqiqada avtomatik yangilash
cat > /usr/local/bin/$SERVICE-update <<'EOF3'
#!/usr/bin/env bash
set -e
cd /opt/navoiy-bot
git config --global --get-all safe.directory | grep -qx /opt/navoiy-bot || git config --global --add safe.directory /opt/navoiy-bot
old=$(git rev-parse HEAD)
git pull -q || exit 0
new=$(git rev-parse HEAD)
if [ "$old" != "$new" ]; then
  .venv/bin/pip install -q -r requirements.txt
  systemctl restart navoiy-bot
  echo "Yangilandi: $new"
fi
EOF3
chmod +x /usr/local/bin/$SERVICE-update
cat > /etc/systemd/system/$SERVICE-update.service <<EOF4
[Unit]
Description=Navoi bot: GitHub'dan yangilash
[Service]
Type=oneshot
ExecStart=/usr/local/bin/$SERVICE-update
EOF4
cat > /etc/systemd/system/$SERVICE-update.timer <<EOF5
[Unit]
Description=Navoi bot: har 5 daqiqada yangilanishni tekshirish
[Timer]
OnBootSec=2min
OnUnitActiveSec=5min
[Install]
WantedBy=timers.target
EOF5

systemctl daemon-reload
systemctl enable --now $SERVICE-update.timer >/dev/null
systemctl enable $SERVICE >/dev/null
systemctl restart $SERVICE

say "6/6 Tekshirilmoqda..."
sleep 8
if systemctl is-active --quiet $SERVICE; then
  echo "✅ Bot ishlayapti! Telegram'da botingizga /start yozib ko'ring."
else
  echo "❌ Bot ishga tushmadi. Oxirgi xabarlar:"
fi
journalctl -u $SERVICE -n 15 --no-pager

cat <<'HELP'

Foydali buyruqlar:
  sudo journalctl -u navoiy-bot -f      # bot jurnalini jonli ko'rish (chiqish: Ctrl+C)
  sudo systemctl restart navoiy-bot     # botni qayta ishga tushirish
  Sozlamalarni o'zgartirish: shu o'rnatish buyrug'ini qayta ishga tushiring.
HELP
