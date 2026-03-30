#!/data/data/com.termux/files/usr/bin/python3
# OneShot-Extended WebUI Server for Magisk (v8 - Fixed webroot)
# Run with: su -c "/data/adb/oneshot-extended/webui-server.py"

import http.server
import socketserver
import subprocess
import json
import os
import signal
import sys
import re
import threading

PORT = 8080
ONESHOT_DIR = "/data/adb/oneshot-extended"
WEBROOT = "/data/adb/modules/oneshot-extended/webroot"
running_processes = {}

class OneShotHandler(http.server.BaseHTTPRequestHandler):
    
    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.serve_file(f'{WEBROOT}/index.html')
        elif self.path == '/api/status':
            self.send_json(self.get_status())
        elif self.path == '/api/networks':
            self.send_json(self.scan_networks())
        elif self.path == '/api/modules':
            self.send_json(self.check_modules())
        else:
            self.send_error(404)
    
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        
        if self.path == '/api/attack':
            data = json.loads(post_data.decode())
            self.send_json(self.start_attack(data))
        elif self.path == '/api/stop':
            self.send_json(self.stop_attack())
        elif self.path == '/api/scan':
            self.send_json(self.scan_networks())
        elif self.path == '/api/start-server':
            self.send_json(self.start_server_endpoint())
        elif self.path == '/api/stop-server':
            self.send_json(self.stop_server_endpoint())
        else:
            self.send_error(404)
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def send_json(self, data):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    
    def serve_file(self, filepath):
        try:
            with open(filepath, 'rb') as f:
                content = f.read()
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Content-Length', len(content))
            self.end_headers()
            self.wfile.write(content)
        except FileNotFoundError:
            self.send_error(404, f'File not found: {filepath}')
        except Exception as e:
            self.send_error(500, str(e))
    
    def get_status(self):
        try:
            result = subprocess.run(['su', '-c', f'ls {ONESHOT_DIR}'], capture_output=True, text=True, timeout=5)
            return {'success': result.returncode == 0, 'installed': result.returncode == 0, 'message': 'Module installed'}
        except Exception as e:
            return {'success': False, 'message': str(e)}
    
    def check_modules(self):
        try:
            result = subprocess.run(['su', '-c', 'ls -la /data/adb/modules/oneshot-extended/'], capture_output=True, text=True, timeout=5)
            return {'success': result.returncode == 0, 'output': result.stdout if result.returncode == 0 else result.stderr}
        except Exception as e:
            return {'success': False, 'message': str(e)}
    
    def scan_networks(self):
        """Scan using Android's dumpsys wifi - works without aircrack-ng"""
        try:
            # Trigger a scan using settings command
            subprocess.run(['su', '-c', 'settings put global wifi_scan_threshold_scans 1'], capture_output=True, timeout=5)
            
            # Get scan results from dumpsys
            result = subprocess.run(['su', '-c', 'dumpsys wifi'], capture_output=True, text=True, timeout=10)
            
            networks = []
            seen_bssids = set()
            
            if result.returncode == 0 and result.stdout:
                # Parse dumpsys output for unique BSSIDs with their SSIDs
                lines = result.stdout.split('\n')
                
                for i, line in enumerate(lines):
                    # Look for BSSID patterns - match full MAC address
                    bssid_match = re.search(r'([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})', line)
                    if bssid_match:
                        bssid = bssid_match.group(0).replace('-', ':').upper()
                        if bssid == '00:00:00:00:00:00':
                            continue
                        
                        # Look for SSID in nearby lines (within 5 lines)
                        ssid = 'Hidden'
                        freq = 0
                        rssi = '?'
                        
                        for j in range(max(0, i-3), min(len(lines), i+10)):
                            context = lines[j]
                            ssid_match = re.search(r'[Ss][Ss][Ii][Dd][:=\s]+"([^"]+)"', context)
                            if ssid_match and ssid_match.group(1):
                                ssid = ssid_match.group(1)
                            
                            freq_match = re.search(r'[Ff]requency[Mm]hz[:\s]+(\d+)', context)
                            if freq_match:
                                freq = int(freq_match.group(1))
                            
                            rssi_match = re.search(r'[Rr][Ss][Ss][Ii][Ii]?[:\s]+(-?\d+)', context)
                            if rssi_match:
                                rssi = rssi_match.group(1)
                        
                        if bssid not in seen_bssids and ssid:
                            seen_bssids.add(bssid)
                            
                            # Convert frequency to channel
                            channel = '?'
                            if freq > 0:
                                if 2412 <= freq <= 2484:
                                    channel = str((freq - 2412) // 5 + 1)
                                elif 5000 <= freq <= 5900:
                                    channel = str((freq - 5000) // 5)
                            
                            networks.append({
                                'bssid': bssid,
                                'essid': ssid,
                                'channel': channel,
                                'rssi': rssi,
                                'wps_locked': 'Unknown',
                                'wps_version': '?'
                            })
            
            # Sort by RSSI (strongest first) and limit
            networks.sort(key=lambda x: int(x['rssi']) if str(x['rssi']).lstrip('-').isdigit() else -100, reverse=True)
            
            return {
                'success': True,
                'networks': networks[:30],
                'message': f'Found {len(networks)} networks'
            }
        except Exception as e:
            return {'success': False, 'message': str(e), 'networks': []}
    
    def start_attack(self, data):
        attack_type = data.get('type', 'pixie')
        interface = data.get('interface', 'wlan0')
        bssid = data.get('bssid', '')
        
        if not bssid:
            return {'success': False, 'message': 'No BSSID provided'}
        
        cmd = f'{ONESHOT_DIR}/run-root.sh -i {interface} -b {bssid}'
        
        if attack_type == 'pixie':
            cmd += ' -K'
        elif attack_type == 'bruteforce':
            cmd += ' --bruteforce'
        elif attack_type == 'pbc':
            cmd += ' --pbc'
        
        try:
            process = subprocess.Popen(['su', '-c', cmd], stdout=subprocess.PIPE, stderr=subprocess.PIPE, preexec_fn=os.setsid)
            running_processes['attack'] = process
            
            try:
                stdout, stderr = process.communicate(timeout=300)
                return {
                    'success': process.returncode == 0,
                    'output': stdout.decode() if stdout else '',
                    'error': stderr.decode() if stderr else '',
                    'returncode': process.returncode
                }
            except subprocess.TimeoutExpired:
                return {'success': False, 'message': 'Attack timed out (5 min limit)'}
        except Exception as e:
            return {'success': False, 'message': str(e)}
    
    def stop_attack(self):
        if 'attack' in running_processes:
            try:
                os.killpg(os.getpgid(running_processes['attack'].pid), signal.SIGTERM)
                running_processes.pop('attack')
                return {'success': True, 'message': 'Attack stopped'}
            except Exception as e:
                return {'success': False, 'message': str(e)}
        return {'success': False, 'message': 'No attack running'}

    def start_server_endpoint(self):
        """Start a NEW server process using root - this one will keep running"""
        try:
            # Start a completely new server process in background using su
            subprocess.Popen(
                ['su', '-c', 'nohup python3 /data/adb/oneshot-extended/webui-server.py > /data/local/tmp/server.log 2>&1 &'],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True
            )
            return {'success': True, 'message': 'Server starting in background...'}
        except Exception as e:
            return {'success': False, 'message': str(e)}

    def stop_server_endpoint(self):
        """Kill ALL webui-server.py processes using pkill"""
        try:
            # Use pkill via su to kill all server processes
            subprocess.run(
                ['su', '-c', 'pkill -9 -f webui-server.py'],
                capture_output=True,
                timeout=5
            )
            # Schedule this server to exit after sending response
            threading.Thread(target=self.shutdown_self).start()
            return {'success': True, 'message': 'Server stopping...'}
        except Exception as e:
            return {'success': False, 'message': str(e)}

    def shutdown_self(self):
        """Shutdown this server process"""
        import time
        time.sleep(1)  # Let response send
        os._exit(0)

    def log_message(self, format, *args):
        pass

def run_server():
    os.chdir(ONESHOT_DIR)
    socketserver.TCPServer.allow_reuse_address = True
    
    with socketserver.TCPServer(("", PORT), OneShotHandler) as httpd:
        print(f"OneShot-Extended WebUI Server running at http://localhost:{PORT}")
        print(f"Open http://127.0.0.1:{PORT} in your browser")
        print("Press Ctrl+C to stop")
        sys.stdout.flush()
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server...")
            if 'attack' in running_processes:
                os.killpg(os.getpgid(running_processes['attack'].pid), signal.SIGTERM)
            httpd.shutdown()

if __name__ == "__main__":
    run_server()
