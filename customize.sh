#!/system/bin/sh
# OneShot-Extended Magisk Module - Installation Script

MODDIR=${0%/*}

# Set permissions for webroot (KernelSU WebUI)
if [ -d "$MODDIR/webroot" ]; then
  chmod 755 "$MODDIR/webroot"
  chmod 644 "$MODDIR/webroot"/*
fi

# Create symlink directory if it doesn't exist
if [ ! -d "/data/adb/oneshot-extended" ]; then
  mkdir -p "/data/adb/oneshot-extended"
  chmod 755 "/data/adb/oneshot-extended"
fi

# Copy OneShot-Extended to persistent storage
if [ -d "/data/data/com.termux/files/home/OneShot-Extended" ]; then
  cp -rf /data/data/com.termux/files/home/OneShot-Extended/* /data/adb/oneshot-extended/ 2>/dev/null
  chmod +x /data/adb/oneshot-extended/ose.py
  chmod +x /data/adb/oneshot-extended/run-root.sh
  chmod +x /data/adb/oneshot-extended/run-ose
fi

echo "[*] OneShot-Extended module installed successfully!"
echo "[*] Use 'ose' command or access via KernelSU WebUI"
