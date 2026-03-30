#!/system/bin/sh
# OneShot-Extended Magisk Module - Service Script
# This runs after boot completion

MODDIR=${0%/*}

# Wait for boot to complete
until [ "$(getprop sys.boot_completed)" -eq 1 ]; do
  sleep 5
done

# Ensure permissions are set correctly
if [ -d "/data/adb/oneshot-extended" ]; then
  chmod 755 "/data/adb/oneshot-extended"
  chmod +x "/data/adb/oneshot-extended/ose.py" 2>/dev/null
  chmod +x "/data/adb/oneshot-extended/run-root.sh" 2>/dev/null
  chmod +x "/data/adb/oneshot-extended/run-ose" 2>/dev/null
fi

log -t "OneShot-Extended" "Service started successfully"
