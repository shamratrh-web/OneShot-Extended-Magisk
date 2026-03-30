#!/system/bin/sh
# OneShot-Extended Magisk Module - Service Script
# Auto-starts the WebUI server on boot

MODDIR=${0%/*}
ONESHOT_DIR="/data/adb/oneshot-extended"

# Wait for boot to complete
until [ "$(getprop sys.boot_completed)" -eq 1 ]; do
  sleep 5
done

# Ensure permissions
chmod 755 "$ONESHOT_DIR" 2>/dev/null
chmod +x "$ONESHOT_DIR"/*.py 2>/dev/null
chmod +x "$ONESHOT_DIR"/*.sh 2>/dev/null

# Start the WebUI server
if [ -f "$ONESHOT_DIR/start-webui.sh" ]; then
  sh "$ONESHOT_DIR/start-webui.sh" &
fi

log -t "OneShot-Extended" "Service started - WebUI server launching..."
exit 0
