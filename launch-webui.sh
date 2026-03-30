#!/system/bin/sh
# OneShot-Extended WebUI - Standalone Launcher
# This launches a local web server that works WITHOUT KSU WebUI

PYTHON="/data/data/com.termux/files/usr/bin/python3"
SERVER="/data/adb/oneshot-extended/webui-server.py"
PIDFILE="/data/local/tmp/oneshot-webui.pid"

echo "OneShot-Extended WebUI Server"
echo "=============================="
echo ""

# Check if already running
if [ -f "$PIDFILE" ]; then
  PID=$(cat $PIDFILE)
  if ps | grep -q "$PID"; then
    echo "Server already running (PID: $PID)"
    echo ""
    echo "Open in browser: http://127.0.0.1:8080"
    echo ""
    echo "To stop: kill $PID"
    exit 0
  fi
fi

# Start server
echo "Starting server..."
cd /data/adb/oneshot-extended
nohup $PYTHON $SERVER > /data/local/tmp/webui.log 2>&1 &
echo $! > $PIDFILE

sleep 2

if ps | grep -q $(cat $PIDFILE); then
  echo "✅ Server started!"
  echo ""
  echo "📱 Open in browser:"
  echo "   http://127.0.0.1:8080"
  echo ""
  echo "📝 Log file: /data/local/tmp/webui.log"
  echo ""
  echo "To stop: kill $(cat $PIDFILE)"
else
  echo "❌ Failed to start server"
  echo "Check log: /data/local/tmp/webui.log"
fi
