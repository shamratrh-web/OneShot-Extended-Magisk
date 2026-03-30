#!/system/bin/sh
# OneShot-Extended WebUI Server - Auto-start service
# This runs the Python web server continuously

MODDIR="/data/adb/modules/oneshot-extended"
ONESHOT_DIR="/data/adb/oneshot-extended"
LOGFILE="/data/local/tmp/oneshot-webui.log"
PIDFILE="/data/local/tmp/oneshot-webui.pid"

# Wait for boot to complete
until [ "$(getprop sys.boot_completed)" -eq 1 ]; do
  sleep 5
done

# Wait for network/wifi to be ready
sleep 30

# Kill any existing server
if [ -f "$PIDFILE" ]; then
  kill $(cat "$PIDFILE") 2>/dev/null
  rm -f "$PIDFILE"
fi

# Start the web server in background
cd "$ONESHOT_DIR"
nohup python3 "$ONESHOT_DIR/webui-server.py" > "$LOGFILE" 2>&1 &
SERVER_PID=$!

# Save PID
echo $SERVER_PID > "$PIDFILE"

# Log it
log -t "OneShot-Extended" "WebUI Server started with PID $SERVER_PID"
echo "[$(date)] WebUI Server started with PID $SERVER_PID" >> "$LOGFILE"

# Keep running (for Magisk service.sh)
exit 0
