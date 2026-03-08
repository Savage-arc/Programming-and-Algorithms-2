import tkinter as tk
from tkinter import messagebox, Scrollbar, Text, filedialog
import requests
import webbrowser
import threading
import re
import os
import socket


# Function to open location on Google Maps
def open_map(lat, lon):
    url = f"https://www.google.com/maps?q={lat},{lon}"
    webbrowser.open(url)


# Function to validate IP address
def is_valid_ip(ip):
    pattern = re.compile(
        r"^((25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$")
    return pattern.match(ip) is not None


# Function to get geolocation data
def get_geolocation():
    ip_address = entry_ip.get()

    if not is_valid_ip(ip_address):
        messagebox.showerror("Error", "Invalid IP address")
        return

    api_key = '1e87e280a6179e'  # Use the provided API key
    url = f'https://ipinfo.io/{ip_address}/json?token={api_key}'

    try:
        response = requests.get(url)
        response.raise_for_status()  # Ensure we catch HTTP errors
        data = response.json()

        if isinstance(data, dict):  # Check if data is a dictionary
            if 'error' in data:
                messagebox.showerror("Error", data['error'].get('info', 'Unknown error'))
            else:
                location_info = f"""
IP Address: {data.get('ip', 'N/A')}
City: {data.get('city', 'N/A')}
Region: {data.get('region', 'N/A')}
Country: {data.get('country', 'N/A')}
Location: {data.get('loc', 'N/A')}
Timezone: {data.get('timezone', 'N/A')}
"""

                # Save to history
                history_text.insert(tk.END, location_info + "\n" + "-" * 40 + "\n")

                # Show custom information popup
                show_custom_info_popup(location_info)

                # Open map
                loc = data.get('loc', '0,0').split(',')
                if len(loc) == 2:
                    open_map(loc[0], loc[1])
        else:
            messagebox.showerror("Error", "Unexpected response format.")
    except requests.exceptions.RequestException as e:
        messagebox.showerror("Error", f"Request failed: {str(e)}")
    except Exception as e:
        messagebox.showerror("Error", f"An unexpected error occurred: {str(e)}")


# Function to show custom information popup
def show_custom_info_popup(info):
    popup = tk.Toplevel(root)
    popup.title("Geolocation Info")
    popup.configure(bg='black')
    
    # Try to set icon, but don't crash if it doesn't exist
    try:
        popup.iconbitmap('skull.ico')
    except:
        pass

    info_label = tk.Label(popup, text=info, font=("Courier", 12), fg='green', bg='black', justify=tk.LEFT)
    info_label.pack(pady=10, padx=10)

    ok_button = tk.Button(popup, text="OK", command=popup.destroy, font=("Courier", 12), fg='black', bg='green')
    ok_button.pack(pady=10)


# Function to start the geolocation fetch in a separate thread
def start_geolocation_fetch():
    threading.Thread(target=get_geolocation).start()


# Function to scan the IP using basic socket connection (no nmap required)
def scan_ip_simple():
    ip_address = entry_ip.get()

    if not is_valid_ip(ip_address):
        messagebox.showerror("Error", "Invalid IP address")
        return

    scan_info = f"Scanning IP: {ip_address}\n"
    scan_info += "Please wait...\n\n"
    history_text.insert(tk.END, scan_info)
    history_text.update()

    # Common ports to scan
    common_ports = {
        21: 'FTP',
        22: 'SSH',
        23: 'Telnet',
        25: 'SMTP',
        53: 'DNS',
        80: 'HTTP',
        110: 'POP3',
        143: 'IMAP',
        443: 'HTTPS',
        445: 'SMB',
        3306: 'MySQL',
        3389: 'RDP',
        5432: 'PostgreSQL',
        8080: 'HTTP-Alt',
        8443: 'HTTPS-Alt'
    }

    scan_info = f"\n=== Scan Results for {ip_address} ===\n\n"
    open_ports = []

    try:
        # Check if host is reachable
        history_text.insert(tk.END, "Checking host reachability...\n")
        history_text.update()
        
        # Try to resolve hostname
        try:
            hostname = socket.gethostbyaddr(ip_address)[0]
            scan_info += f"Hostname: {hostname}\n\n"
        except:
            scan_info += "Hostname: Unable to resolve\n\n"

        scan_info += "Scanning common ports...\n"
        history_text.insert(tk.END, "Scanning ports...\n")
        history_text.update()

        for port, service in common_ports.items():
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(1)  # 1 second timeout
                result = sock.connect_ex((ip_address, port))
                sock.close()
                
                if result == 0:
                    open_ports.append((port, service))
                    history_text.insert(tk.END, f"  Found open port: {port}/{service}\n")
                    history_text.update()
            except:
                pass

        if open_ports:
            scan_info += "\nOpen Ports Found:\n"
            for port, service in open_ports:
                scan_info += f"  Port {port}: {service} (OPEN)\n"
        else:
            scan_info += "\nNo open ports found in common port range.\n"
            scan_info += "Note: Host may be up but all scanned ports are closed/filtered.\n"
            scan_info += "This is normal for well-secured systems.\n"

        scan_info += f"\nTotal open ports: {len(open_ports)}\n"

    except Exception as e:
        scan_info += f"\nError during scan: {str(e)}\n"

    # Save to history
    history_text.insert(tk.END, scan_info + "\n" + "-" * 40 + "\n")
    history_text.see(tk.END)

    # Show scan information in a custom popup
    show_custom_info_popup(scan_info)


# Function to scan the IP using Nmap (if installed)
def scan_ip_nmap():
    ip_address = entry_ip.get()

    if not is_valid_ip(ip_address):
        messagebox.showerror("Error", "Invalid IP address")
        return

    try:
        import nmap
    except ImportError:
        messagebox.showerror("Error", "Nmap library not installed.\n\nInstall with: pip install python-nmap")
        return

    # Check if nmap is available
    try:
        scanner = nmap.PortScanner()
        # Test if nmap executable exists
        nmap_version = scanner.nmap_version()
        history_text.insert(tk.END, f"Using Nmap version: {nmap_version}\n")
    except Exception as e:
        error_msg = f"Nmap not found or not installed properly.\n\nError: {str(e)}\n\nPlease install nmap from: https://nmap.org/download.html"
        messagebox.showerror("Nmap Error", error_msg)
        history_text.insert(tk.END, f"ERROR: {error_msg}\n" + "-" * 40 + "\n")
        return

    try:
        scan_info = f"Scanning IP: {ip_address}\n"
        scan_info += "Please wait...\n\n"
        history_text.insert(tk.END, scan_info)
        history_text.update()
        
        # Try basic port scan (doesn't require admin)
        history_text.insert(tk.END, "Running scan...\n")
        history_text.update()
        
        scan_result = scanner.scan(ip_address, '22-443', arguments='-T4')
        
        scan_info = f"\n=== Scan Results for {ip_address} ===\n\n"
        
        # Debug: Show what we got
        history_text.insert(tk.END, f"Scan completed. Processing results...\n")
        
        if ip_address in scan_result['scan']:
            scan_data = scan_result['scan'][ip_address]

            # Check host status
            if 'status' in scan_data:
                scan_info += f"Host Status: {scan_data['status']['state']}\n"
                if scan_data['status']['state'] == 'down':
                    scan_info += "Host appears to be down or blocking ICMP.\n\n"

            # Parsing TCP port information
            if 'tcp' in scan_data and scan_data['tcp']:
                scan_info += "\nOpen Ports:\n"
                for port in sorted(scan_data['tcp'].keys()):
                    port_info = scan_data['tcp'][port]
                    state = port_info.get('state', 'unknown')
                    name = port_info.get('name', 'unknown')
                    product = port_info.get('product', '')
                    version = port_info.get('version', '')
                    
                    scan_info += f"  Port {port}/{name}: {state}\n"
                    if product:
                        scan_info += f"    Service: {product}"
                        if version:
                            scan_info += f" {version}"
                        scan_info += "\n"
            else:
                scan_info += "\nNo open ports found in scanned range (22-443).\n"
                scan_info += "Note: Host may be up but ports are filtered/closed.\n"
        else:
            scan_info += "No results returned from scan.\n"
            scan_info += "Possible reasons:\n"
            scan_info += "  - Host is down or unreachable\n"
            scan_info += "  - Firewall is blocking the scan\n"
            scan_info += "  - Network timeout\n"

        # Save to history
        history_text.insert(tk.END, scan_info + "\n" + "-" * 40 + "\n")
        history_text.see(tk.END)

        # Show scan information in a custom popup
        show_custom_info_popup(scan_info)

    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}\nType: {type(e).__name__}"
        messagebox.showerror("Error", error_msg)
        history_text.insert(tk.END, f"ERROR: {error_msg}\n" + "-" * 40 + "\n")


# Main scan function that tries nmap first, falls back to simple scan
def scan_ip():
    ip_address = entry_ip.get()
    
    if not is_valid_ip(ip_address):
        messagebox.showerror("Error", "Invalid IP address")
        return
    
    # Always use simple scan (nmap not required)
    scan_ip_simple()


# Function to start the IP scan in a separate thread
def start_ip_scan():
    ip_address = entry_ip.get()
    if not ip_address.strip():
        messagebox.showerror("Error", "Please enter an IP address")
        return
    
    # Show scanning message
    history_text.insert(tk.END, f"Scanning {ip_address}...\n")
    threading.Thread(target=scan_ip, daemon=True).start()


# Function to save history to a file
def save_history():
    file_path = filedialog.asksaveasfilename(defaultextension=".txt",
                                             filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
    if file_path:
        with open(file_path, 'w') as file:
            file.write(history_text.get(1.0, tk.END))


# Function to clear the history
def clear_history():
    history_text.delete(1.0, tk.END)


# Function to toggle dark/light mode
def toggle_mode():
    global dark_mode
    if dark_mode:
        root.configure(bg='white')
        history_text.configure(bg='white', fg='black')
        dark_mode = False
    else:
        root.configure(bg='black')
        history_text.configure(bg='black', fg='green')
        dark_mode = True


# Function to show the main application
def show_main_application():
    splash.destroy()

    # Set up the main GUI with a hacking theme
    global root, dark_mode
    root = tk.Tk()
    root.title("IP Geolocation Finder")
    root.configure(bg='black')
    
    # Try to set icon, but don't crash if it doesn't exist
    try:
        root.iconbitmap('skull.ico')
    except:
        pass

    dark_mode = True  # Start in dark mode

    # Title Label
    tk.Label(root, text="IP Geolocation Finder", font=("Courier", 16), fg='green', bg='black').pack(pady=10)

    # Input Field
    tk.Label(root, text="Enter IP Address:", font=("Courier", 12), fg='green', bg='black').pack(pady=5)
    global entry_ip
    entry_ip = tk.Entry(root, font=("Courier", 12))
    entry_ip.pack(pady=5)

    # Scan Button
    tk.Button(root, text="Scan IP", command=start_ip_scan, font=("Courier", 12), fg='black', bg='green').pack(pady=10)

    # Fetch Button
    tk.Button(root, text="Get Location", command=start_geolocation_fetch, font=("Courier", 12), fg='black',
              bg='green').pack(pady=10)

    # Save History Button
    tk.Button(root, text="Save History", command=save_history, font=("Courier", 12), fg='black', bg='green').pack(
        pady=10)

    # Clear History Button
    tk.Button(root, text="Clear History", command=clear_history, font=("Courier", 12), fg='black', bg='green').pack(
        pady=10)

    # Toggle Mode Button
    tk.Button(root, text="Toggle Dark/Light Mode", command=toggle_mode, font=("Courier", 12), fg='black',
              bg='green').pack(pady=10)

    # History Section
    tk.Label(root, text="History:", font=("Courier", 12), fg='green', bg='black').pack(pady=5)
    history_frame = tk.Frame(root, bg='black')
    history_frame.pack(pady=5)
    history_scroll = Scrollbar(history_frame)
    history_scroll.pack(side=tk.RIGHT, fill=tk.Y)
    global history_text
    history_text = Text(history_frame, width=60, height=10, font=("Courier", 10), bg='black', fg='green',
                        yscrollcommand=history_scroll.set)
    history_text.pack(side=tk.LEFT, fill=tk.BOTH)
    history_scroll.config(command=history_text.yview)

    root.mainloop()

# Set up the splash screen
root = tk.Tk()
root.withdraw()  # Hide the main window

splash = tk.Toplevel(root)
splash.title("Splash Screen")
splash.configure(bg='black')

# Try to set icon, but don't crash if it doesn't exist
try:
    if os.path.exists('meme_dog.ico'):
        splash.iconbitmap('meme_dog.ico')
except:
    pass

# Load splash image using tkinter.PhotoImage
splash_image_path = "hacker.png"  # Specify the path to your splash image
try:
    if os.path.exists(splash_image_path):
        splash_image = tk.PhotoImage(file=splash_image_path)
        splash_label = tk.Label(splash, image=splash_image, bg='black')
        splash_label.pack()
    else:
        # Show text if image doesn't exist
        splash_label = tk.Label(splash, text="IP Geolocation Finder\nLoading...", 
                               font=("Courier", 20), fg='green', bg='black')
        splash_label.pack(padx=50, pady=50)
except:
    splash_label = tk.Label(splash, text="IP Geolocation Finder\nLoading...", 
                           font=("Courier", 20), fg='green', bg='black')
    splash_label.pack(padx=50, pady=50)

# Set a timer to destroy the splash screen and open the main application
root.after(2000, show_main_application)  # 2000 milliseconds = 2 seconds

root.mainloop()