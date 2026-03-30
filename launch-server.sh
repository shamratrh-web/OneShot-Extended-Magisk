#!/system/bin/sh
# OneShot-Extended WebUI Server Launcher
# This script launches the Python web server with the correct Python path

PYTHON="/data/data/com.termux/files/usr/bin/python3"
SERVER="/data/adb/oneshot-extended/webui-server-core.py"
LOGFILE="/data/local/tmp/oneshot-webui.log"
PIDFILE="/data/local/tmp/oneshot-webui.pid"

# Kill existing server
if [ -f "$PIDFILE" ]; then
  kill $(cat "$PIDFILE") 2>/dev/null
fi

# Start server
cd /data/adb/oneshot-extended
nohup $PYTHON $SERVER > $LOGFILE 2>&1 &
echo $! > $PIDFILE

echo "Server started with PID $(cat $PIDFILE)"
log -t "OneShot-Extended" "WebUI Server started"
