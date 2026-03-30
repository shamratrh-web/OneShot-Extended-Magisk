#!/system/bin/sh
# OneShot-Extended Magisk Module - Auto-start Service
# Automatically starts the WebUI server on boot

MODDIR=${0%/*}
ONESHOT_DIR="/data/adb/oneshot-extended"
PYTHON="/data/data/com.termux/files/usr/bin/python3"

# Wait for boot to complete
until [ "$(getprop sys.boot_completed)" -eq 1 ]; do
  sleep 5
done

# Wait for storage to be mounted
sleep 10

# Ensure permissions
chmod 755 "$ONESHOT_DIR" 2>/dev/null
chmod +x "$ONESHOT_DIR"/*.py 2>/dev/null
chmod +x "$ONESHOT_DIR"/*.sh 2>/dev/null

# Kill any existing server
pkill -9 -f webui-server 2>/dev/null
sleep 1

# Start the WebUI server (runs in background forever)
cd "$ONESHOT_DIR"
nohup $PYTHON "$ONESHOT_DIR/webui-server.py" > /data/local/tmp/oneshot-webui.log 2>&1 &

# Save PID for management
echo $! > /data/local/tmp/oneshot-webui.pid

log -t "OneShot-Extended" "WebUI Server started (PID: $(cat /data/local/tmp/oneshot-webui.pid))"
echo "[$(date)] Server started" >> /data/local/tmp/oneshot-webui.log

exit 0
