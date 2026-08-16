#!/bin/bash
# =============================================================================
# PITAIL SETUP — instalacja kokpitu + fix WiFi
# Uruchom jako root: sudo bash install.sh
# =============================================================================

set -e
echo "=== PiTail Cockpit Setup ==="

# --- 1. Fix WiFi: brcmfmac HT Avail timeout ---
echo "[1/5] Fix modprobe brcmfmac..."
cat > /etc/modprobe.d/brcmfmac.conf << 'EOF'
# Wyłącza agresywny roaming który powoduje crash firmware
options brcmfmac roamoff=1
# Wyłącza power management który powoduje HT Avail timeout
options brcmfmac feature_disable=0x82000
EOF
echo "      OK → /etc/modprobe.d/brcmfmac.conf"

# --- 2. Zależności Python ---
echo "[2/5] Instalacja zależności..."
apt-get install -y python3-pygame python3-psutil \
    libsdl2-dev libsdl2-ttf-dev --quiet
echo "      OK"

# --- 3. Instalacja skryptu ---
echo "[3/5] Kopiowanie plików..."
mkdir -p /opt/pitail-cockpit
cp pitail-cockpit.py /opt/pitail-cockpit/
chmod 755 /opt/pitail-cockpit/pitail-cockpit.py
echo "      OK → /opt/pitail-cockpit/pitail-cockpit.py"

# --- 4. Systemd service ---
echo "[4/5] Rejestracja usługi systemd..."
cp pitail-cockpit.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable pitail-cockpit.service
echo "      OK → systemctl enable pitail-cockpit"

# --- 5. Uprawnienia fb1 ---
echo "[5/5] Uprawnienia /dev/fb1..."
# Dodaj kali do grupy video jeśli nie jest
usermod -aG video kali 2>/dev/null || true
# Utrwal uprawnienia przez udev
cat > /etc/udev/rules.d/99-fb1.rules << 'EOF'
KERNEL=="fb1", GROUP="video", MODE="0660"
KERNEL=="touchscreen", GROUP="input", MODE="0660"
EOF
udevadm control --reload-rules
echo "      OK"

echo ""
echo "=== GOTOWE ==="
echo ""
echo "Uruchom kokpit:"
echo "  sudo systemctl start pitail-cockpit"
echo ""
echo "Sprawdź status:"
echo "  sudo systemctl status pitail-cockpit"
echo "  sudo journalctl -u pitail-cockpit -f"
echo ""
echo "WiFi fix zadziała po rebootcie:"
echo "  sudo reboot"
