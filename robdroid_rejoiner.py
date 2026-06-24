import subprocess
import time
import sys
import json
import urllib.request
from datetime import datetime

# --- Configuration ---
CHECK_INTERVAL_SECONDS = 120  # How often to check if Roblox is open (2 minutes)
ROBLOX_ACTIVITY = "com.roblox.client.ActivityNativeMain"
ROBLOX_PACKAGE = "com.roblox.client"
DEEP_LINK = "roblox://experiences/start?placeId=97598239454123"
DISCORD_WEBHOOK_URL = "Your_Discord_Webhook_URL"

# --- Passive Rejoin Settings (Force-restarts the game) ---
PASSIVE_REJOIN_ENABLED = True          
PASSIVE_REJOIN_INTERVAL_MINUTES = 60   

# --- Standalone Optimization Settings (Cleans RAM while game is running) ---
DEVICE_OPTIMIZATION_ENABLED = True     
DEVICE_OPTIMIZATION_INTERVAL_MINUTES = 30  

def get_battery_level():
    try:
        result = subprocess.run(
            ['adb', 'shell', 'dumpsys', 'battery'],
            capture_output=True, text=True, check=True
        )
        for line in result.stdout.split('\n'):
            if 'level:' in line:
                return line.split(':')[1].strip() + "%"
        return "Unknown"
    except Exception:
        return "Unknown"

def get_ram_info():
    """Fetches and calculates Total, Used, and Free RAM in GB."""
    try:
        result = subprocess.run(
            ['adb', 'shell', 'dumpsys', 'meminfo'],
            capture_output=True, text=True, check=True
        )
        
        total_kb = 0
        free_kb = 0
        
        for line in result.stdout.split('\n'):
            if 'Total RAM:' in line:
                # Extracts the raw number, e.g., "Total RAM: 12,345,678K" -> 12345678
                val = line.split('Total RAM:')[1].split('K')[0].replace(',', '').strip()
                total_kb = int(val)
            elif 'Free RAM:' in line:
                # Extracts the raw number before the parenthesis
                val = line.split('Free RAM:')[1].split('K')[0].split('(')[0].replace(',', '').strip()
                free_kb = int(val)

        if total_kb > 0:
            # Convert Kilobytes to Gigabytes (1 GB = 1048576 KB)
            total_gb = total_kb / 1048576.0
            free_gb = free_kb / 1048576.0
            used_gb = total_gb - free_gb
            
            # Format cleanly (e.g., "5.8gb out of 12gb (6.2gb left)")
            # Uses round(total_gb) to show "12gb" instead of "11.5gb" for a cleaner look
            return f"{round(used_gb, 1):g}gb out of {round(total_gb)}gb ({round(free_gb, 1):g}gb left)"
            
        return "Unknown"
    except Exception:
        return "Unknown"

def send_discord_webhook(status, time_str, duration_str, battery_level, ram_info):
    if not DISCORD_WEBHOOK_URL or "YOUR_DISCORD" in DISCORD_WEBHOOK_URL:
        return

    # Dynamic colors, titles, and descriptions based on the event
    if status == "Started":
        embed_color = 65280       # Green
        title = "# Roblox Script Started"
        description = "Initial boot sequence completed."
    elif status == "Ended":
        embed_color = 7506394     # Grey
        title = "# Roblox Script Stopped"
        description = "The monitoring script has been terminated."
    elif "Optimization" in status:
        embed_color = 3447003     # Blue
        title = f"# Standalone Device {status}"
        description = "Clearing RAM and optimizing device."
    elif "Passive Rejoin" in status:
        embed_color = 16753920    # Orange
        title = f"# Scheduled {status}"
        description = "Performing scheduled memory clearance."
    else:
        embed_color = 16711680    # Red
        title = f"# Roblox {status} Detected"
        description = "Game lost focus or forcefully closed."

    description += "\n\n[Robdroid Rejoiner by jcgaming-official](https://github.com/jcgaming-official/robdroid-rejoiner)"

    # Generate a timestamp for the footer
    current_time_footer = datetime.now().strftime("%a %b %d %H:%M:%S %Y")

    data = {
        "username": "Robdroid Monitor APP",
        "avatar_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/3a/Roblox_player_icon_black.svg/1200px-Roblox_player_icon_black.svg.png",
        "embeds": [
            {
                "title": title,
                "description": description,
                "color": embed_color,
                "thumbnail": {
                    "url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/3a/Roblox_player_icon_black.svg/1200px-Roblox_player_icon_black.svg.png"
                },
                "fields": [
                    {"name": "Status / ID", "value": status, "inline": True},
                    {"name": "Session Duration", "value": duration_str, "inline": True},
                    {"name": "RAM Usage", "value": ram_info, "inline": True},
                    
                    {"name": "Time Logged", "value": time_str, "inline": True},
                    {"name": "Device Battery", "value": battery_level, "inline": True}
                ],
                "footer": {
                    "text": f"Robdroid Rejoiner | {current_time_footer}"
                }
            }
        ]
    }

    try:
        req = urllib.request.Request(
            DISCORD_WEBHOOK_URL, 
            data=json.dumps(data).encode('utf-8'), 
            headers={'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}
        )
        urllib.request.urlopen(req)
        print("[+] Discord webhook alert sent.")
    except Exception as e:
        print(f"[!] Failed to send webhook: {e}")

def get_current_activity():
    try:
        result = subprocess.run(
            ['adb', 'shell', 'dumpsys', 'window'],
            capture_output=True, text=True, check=True
        )
        focus_lines = []
        for line in result.stdout.split('\n'):
            if 'mCurrentFocus' in line or 'mFocusedApp' in line:
                focus_lines.append(line)
                
        if not focus_lines:
            return None
            
        return "\n".join(focus_lines)
    except subprocess.CalledProcessError:
        print("[!] ADB command failed. Ensure ADB is connected and authorized.")
        return None
    except Exception as e:
        print(f"[!] Error checking activity: {e}")
        return None

def optimize_device():
    print("\n[*] Optimizing device: Cleaning RAM and force-closing background apps...")
    try:
        subprocess.run(['adb', 'shell', 'am', 'kill-all'], capture_output=True)
    except Exception:
        pass

    try:
        result = subprocess.run(['adb', 'shell', 'pm', 'list', 'packages', '-3'], capture_output=True, text=True)
        exempt_apps = ['com.termux', ROBLOX_PACKAGE]
        
        packages_to_kill = []
        for line in result.stdout.split('\n'):
            if line.startswith('package:'):
                pkg = line.replace('package:', '').strip()
                if pkg not in exempt_apps:
                    packages_to_kill.append(pkg)
                    
        for pkg in packages_to_kill:
            subprocess.run(['adb', 'shell', 'am', 'force-stop', pkg], capture_output=True)
            
        print(f"[+] Device optimized! Force-closed {len(packages_to_kill)} third-party apps.")
    except Exception as e:
        print(f"[!] Failed to optimize device: {e}")

def force_close_roblox():
    print("[*] Force closing Roblox process...")
    try:
        subprocess.run(
            ['adb', 'shell', 'am', 'force-stop', ROBLOX_PACKAGE],
            capture_output=True, check=True
        )
        time.sleep(2)
    except Exception as e:
        print(f"[!] Failed to force close Roblox: {e}")

def launch_roblox():
    print(f"[*] Launching via deep link...")
    try:
        subprocess.run([
            'adb', 'shell', 'am', 'start', 
            '-a', 'android.intent.action.VIEW', 
            '-d', DEEP_LINK
        ], capture_output=True, check=True)
        print("[+] Launch command sent successfully.")
    except Exception as e:
        print(f"[!] Failed to launch Roblox: {e}")

def format_duration(seconds):
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    
    parts = []
    if hours > 0:
        parts.append(f"{int(hours)}hrs")
    if minutes > 0:
        parts.append(f"{int(minutes)}mins")
    parts.append(f"{int(seconds)}secs")
    
    return " ".join(parts) if parts else "0secs"

def main():
    print("=========================================")
    print("           Robdroid Rejoiner             ")
    print("  Created by: https://github.com/jcgaming-official")
    print("  Repo: https://github.com/jcgaming-official/robdroid-rejoiner")
    print("=========================================")
    print(f"[*] Polling interval: {CHECK_INTERVAL_SECONDS / 60:.1f} minutes.")
    print(f"[*] Passive Rejoin: {'EVERY ' + str(PASSIVE_REJOIN_INTERVAL_MINUTES) + ' MINS' if PASSIVE_REJOIN_ENABLED else 'DISABLED'}")
    print(f"[*] Standalone Optimization: {'EVERY ' + str(DEVICE_OPTIMIZATION_INTERVAL_MINUTES) + ' MINS' if DEVICE_OPTIMIZATION_ENABLED else 'DISABLED'}")
    print("=========================================\n")

    print("[*] Waiting 10 seconds before initial launch...")
    time.sleep(10)

    # Initial boot sequence applies full cleaning if Passive Rejoin is ON
    if PASSIVE_REJOIN_ENABLED:
        optimize_device()
        force_close_roblox()
    
    launch_roblox()

    now = datetime.now()
    time_str = now.strftime("%I:%M%p").lower()
    battery_str = get_battery_level()
    ram_str = get_ram_info()

    print(f"\n[!] --- Script Started ---")
    print(f"[*] Roblox started at {time_str}")
    print(f"[*] Battery: {battery_str} | RAM: {ram_str}")
    
    send_discord_webhook("Started", time_str, "0secs", battery_str, ram_str)

    # --- Tracking Variables ---
    crash_count = 0
    passive_rejoin_count = 0
    optimization_count = 0
    
    session_start_time = datetime.now()
    last_passive_rejoin_time = datetime.now()
    last_optimization_time = datetime.now()
    is_running = True

    print("\n[*] Monitoring activity...")

    try:
        while True:
            time.sleep(CHECK_INTERVAL_SECONDS)
            now = datetime.now()
            
            # --- 1. Check for Scheduled Passive Rejoin (Full Refresh) ---
            minutes_since_last_rejoin = (now - last_passive_rejoin_time).total_seconds() / 60
            if PASSIVE_REJOIN_ENABLED and minutes_since_last_rejoin >= PASSIVE_REJOIN_INTERVAL_MINUTES:
                passive_rejoin_count += 1
                duration_seconds = (now - session_start_time).total_seconds()
                time_str = now.strftime("%I:%M%p").lower()
                duration_str = format_duration(duration_seconds)
                battery_str = get_battery_level()
                
                print(f"\n[🔄] --- Passive Rejoin #{passive_rejoin_count} Triggered ---")
                
                optimize_device()
                force_close_roblox()
                
                ram_str = get_ram_info()
                print(f"[*] Battery: {battery_str} | RAM: {ram_str}")
                
                send_discord_webhook(f"Passive Rejoin #{passive_rejoin_count}", time_str, duration_str, battery_str, ram_str)
                launch_roblox()
                
                session_start_time = datetime.now()
                last_passive_rejoin_time = datetime.now()
                last_optimization_time = datetime.now() 
                is_running = True
                continue

            # --- 2. Check for Standalone Device Optimization ---
            minutes_since_last_opt = (now - last_optimization_time).total_seconds() / 60
            if DEVICE_OPTIMIZATION_ENABLED and minutes_since_last_opt >= DEVICE_OPTIMIZATION_INTERVAL_MINUTES:
                optimization_count += 1
                duration_seconds = (now - session_start_time).total_seconds()
                time_str = now.strftime("%I:%M%p").lower()
                duration_str = format_duration(duration_seconds)
                battery_str = get_battery_level()

                print(f"\n[🧹] --- Standalone Optimization #{optimization_count} Triggered ---")
                
                optimize_device() 
                
                ram_str = get_ram_info()
                send_discord_webhook(f"Optimization #{optimization_count}", time_str, duration_str, battery_str, ram_str)
                
                last_optimization_time = datetime.now()

            # --- 3. Check for App Crashes / Focus Loss ---
            current_focus = get_current_activity()
            
            if current_focus is None:
                pass 
                
            elif ROBLOX_ACTIVITY not in current_focus:
                crash_count += 1
                duration_seconds = (now - session_start_time).total_seconds()
                
                time_str = now.strftime("%I:%M%p").lower()
                duration_str = format_duration(duration_seconds)
                battery_str = get_battery_level()
                
                print(f"\n[!] --- Crash #{crash_count} Detected ---")
                print(f"[*] Roblox crashed at {time_str} ({duration_str} lasted running)")
                
                if PASSIVE_REJOIN_ENABLED:
                    optimize_device()
                    force_close_roblox()
                
                ram_str = get_ram_info()
                print(f"[*] Battery: {battery_str} | RAM: {ram_str}")
                
                send_discord_webhook(f"Crash #{crash_count}", time_str, duration_str, battery_str, ram_str)
                launch_roblox()
                
                session_start_time = datetime.now()
                if PASSIVE_REJOIN_ENABLED:
                    last_optimization_time = datetime.now() 
                is_running = False
                
            else:
                if not is_running:
                    print("\n[+] Roblox successfully reopened and is now in focus.")
                    session_start_time = datetime.now()
                    is_running = True

    except KeyboardInterrupt:
        # --- Triggered when script is forcefully stopped (Ctrl+C) ---
        print("\n[!] Stopping Robdroid Rejoiner. Goodbye!")
        print("[*] Created by: https://github.com/jcgaming-official")
        print("[*] Repo: https://github.com/jcgaming-official/robdroid-rejoiner")
        
        now = datetime.now()
        duration_seconds = (now - session_start_time).total_seconds()
        time_str = now.strftime("%I:%M%p").lower()
        duration_str = format_duration(duration_seconds)
        battery_str = get_battery_level()
        ram_str = get_ram_info()
        
        send_discord_webhook("Ended", time_str, duration_str, battery_str, ram_str)
        sys.exit(0)

if __name__ == "__main__":
    main()