import tkinter as tk
from tkinter import messagebox, font, Toplevel, Text
import subprocess
import logging
import json
import os
import pystray
from pystray import MenuItem as item
from PIL import Image
from plyer import notification
from PIL import Image, ImageTk
import hashlib
from datetime import datetime
import hmac
import threading

# Configure logging
logging.basicConfig(filename='usb_activity.log', level=logging.INFO,format='%(asctime)s - %(message)s')

# Load settings from JSON file
settings_file = 'settings.json'
if os.path.exists(settings_file):
    with open(settings_file, 'r') as f:
        settings = json.load(f)
else:
    settings = {"password_salt": "hex_value_here","password_hash": "hex_value_here","whitelist": []}
    with open(settings_file, 'w') as f:
        json.dump(settings, f)
        
# Hashing password
def hash_password(password: str, salt: bytes = None):
    if salt is None:
        salt = os.urandom(16)
    pwd_hash = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode(),
        salt,
        200_000
    )
    return salt.hex(), pwd_hash.hex()

def verify_password(stored_salt, stored_hash, entered_password):
    salt = bytes.fromhex(stored_salt)
    pwd_hash = hashlib.pbkdf2_hmac(
        'sha256',
        entered_password.encode(),
        salt,
        200_000
    )
    return hmac.compare_digest(pwd_hash.hex(), stored_hash)

if settings.get("password_hash") == "hex_value_here":
    salt, pwd_hash = hash_password("adhithi")
    settings["password_salt"] = salt
    settings["password_hash"] = pwd_hash
    with open(settings_file, "w") as f:
        json.dump(settings, f, indent=4)
        
# Function to log activity

def log_activity(action):
    log_entry = f"{action} USB Ports"
    logging.info(log_entry)
    log_text.insert(tk.END, log_entry + "\n")
    log_text.see(tk.END)
    # Send notification
    notification.notify(
        title="USB Port Control",
        message=log_entry,
        app_icon=None,
        timeout=5,
    )

# Function to update the USB status indicator
def update_usb_status():
    result = subprocess.run(['reg', 'query', 'HKLM\\SYSTEM\\CurrentControlSet\\Services\\USBSTOR', '/v', 'Start'], capture_output=True, text=True)
    if "0x4" in result.stdout:
        status_label.config(text="USB Disabled", fg="red")
    else:
        status_label.config(text="USB Enabled", fg="green")

# Function to disable USB ports
def disable_usb():
    if is_whitelisted():
        messagebox.showinfo("Info", "Whitelisted USB device connected, not disabling ports.")
        return
    try:
        subprocess.run(['file_path/disable_usb.bat'], check=True)
        messagebox.showinfo("Success", "USB Ports Disabled Successfully")
        log_activity("Disabled")
        update_usb_status()
    except subprocess.CalledProcessError:
        messagebox.showerror("Error", "Failed to disable USB Ports")

# Function to enable USB ports
def enable_usb():
    def ok_button(event=None):
        if verify_password(settings["password_salt"],settings["password_hash"],password_entry.get()):
            try:
                subprocess.run(['file_path/enabling_usb.bat'], check=True)
                messagebox.showinfo("Success", "USB Ports Enabled Successfully")
                log_activity("Enabled")
                update_usb_status()
            except subprocess.CalledProcessError:
                messagebox.showerror("Error", "Failed to enable USB Ports")
            finally:
                password_window.destroy()
        else:
            error_label.config(text="Incorrect password. Please try again.")
            password_entry.delete(0, tk.END)
    password_window = Toplevel(root)
    password_window.title("Enter Password")
    password_window.geometry("350x150")
    password_window.configure(bg='#F08080')
    tk.Label(password_window, text="Enter Password:", font=label_font, bg='#F08080', fg='black').pack(pady=10)
    password_entry = tk.Entry(password_window, show="*", font=entry_font, width=25, bd=2)
    password_entry.pack(pady=5)
    password_entry.focus_set()
    password_entry.bind('<Return>', ok_button)
    ok_button_widget = tk.Button(password_window, text="OK", command=ok_button, font=button_font, bg='#1abc9c', fg='black', bd=0, width=10, height=1)
    ok_button_widget.pack(pady=5)
    error_label = tk.Label(password_window, text="", fg="red", bg='#ec7063', font=label_font)
    error_label.pack()

# Function to check if any whitelisted USB device is connected
def get_connected_usb_devices():
    devices = []
    try:
        result = subprocess.check_output(
            ["wmic", "path", "Win32_PnPEntity", "where", "PNPClass='USB'", "get",
             "DeviceID,PNPClass,Name"],
            stderr=subprocess.DEVNULL,
            text=True
        )
        for line in result.splitlines():
            if "VID_" in line and "PID_" in line:
                devices.append(line.strip())
    except Exception as e:
        logging.error(f"USB enumeration failed: {e}")
    return devices

def log_usb_event(usb_info):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"{timestamp} | USB={usb_info}"
    logging.info(log_entry)
    log_text.insert(tk.END, log_entry + "\n")
    log_text.see(tk.END)


def is_whitelisted():
    devices = get_connected_usb_devices()
    for device in devices:
        for w in settings.get("whitelist", []):
            if (
                f"VID_{w['vid']}" in device and
                f"PID_{w['pid']}" in device
            ):
                log_usb_event(f"VID_{w['vid']}&PID_{w['pid']}")
                return True
    log_usb_event("Unknown USB")
    return False


# Function to display the settings window after verifying the current password
def open_settings():
    def verify_current_password(event=None):
        if verify_password(settings["password_salt"],settings["password_hash"],current_password_entry.get()):
            current_password_window.destroy()
            open_settings_window()
        else:
            error_label.config(text="Incorrect password. Please try again.")
            current_password_entry.delete(0, tk.END)
    current_password_window = Toplevel(root)
    current_password_window.title("Enter Current Password")
    current_password_window.geometry("350x150")
    current_password_window.configure(bg='#2e2e2e')
    tk.Label(current_password_window, text="Enter Current Password:", font=label_font, bg='#2e2e2e', fg='#ffffff').pack(pady=10)
    current_password_entry = tk.Entry(current_password_window, show="*", font=entry_font, width=25, bd=2)
    current_password_entry.pack(pady=5)
    current_password_entry.focus_set()
    current_password_entry.bind('<Return>', verify_current_password)
    ok_button_widget = tk.Button(current_password_window, text="OK", command=verify_current_password, font=button_font, bg='#4CAF50', fg='#ffffff', bd=0, width=10, height=1)
    ok_button_widget.pack(pady=5)
    error_label = tk.Label(current_password_window, text="", fg="red", bg='#2e2e2e', font=label_font)
    error_label.pack()


# Function to open the settings window after successful password verification
def open_settings_window():
    def save_settings():
        new_password = new_password_entry.get()
        confirm_password = confirm_password_entry.get()
        if new_password == confirm_password:
            salt, pwd_hash = hash_password(new_password)
            settings["password_salt"] = salt
            settings["password_hash"] = pwd_hash
            with open(settings_file, 'w') as f:
                json.dump(settings, f)
            messagebox.showinfo("Change Password", "New password saved successfully")
            settings_window.destroy()
        else:
            messagebox.showerror("Error", "Passwords do not match. Please try again.")
    settings_window = Toplevel(root)
    settings_window.title("Change password")
    settings_window.geometry("350x250") 
    settings_window.configure(bg='#2e2e2e')
    tk.Label(settings_window, text="Change Password:", font=label_font, bg='#2e2e2e', fg='#ffffff').pack(pady=10)
    tk.Label(settings_window, text="New Password:", font=label_font, bg='#2e2e2e', fg='#ffffff').pack(pady=5)
    new_password_entry = tk.Entry(settings_window, show="*", font=entry_font, width=25, bd=2)
    new_password_entry.pack(pady=5)
    tk.Label(settings_window, text="Confirm Password:", font=label_font, bg='#2e2e2e', fg='#ffffff').pack(pady=5)
    confirm_password_entry = tk.Entry(settings_window, show="*", font=entry_font, width=25, bd=2)
    confirm_password_entry.pack(pady=5)
    save_button = tk.Button(settings_window, text="Save", command=save_settings, font=button_font, bg='#4CAF50', fg='#ffffff', bd=0, width=10, height=1)
    save_button.pack(pady=10)
    
# Function to handle system tray integration
def setup_tray():
    def quit_app(icon, item):
        icon.stop()
        root.quit()
    def show_app(icon, item):
        icon.stop()
        root.after(0, root.deiconify)
    icon_image = Image.open("file_path/new.jpg") 
    menu = (item('Show', show_app), item('Quit', quit_app))
    icon = pystray.Icon("usb_control", icon_image, "USB Port Control", menu)
    root.withdraw()
    threading.Thread(target=icon.run, daemon=True).start()

# Function to display the creator's information
def show_about():
    about_window = Toplevel(root)
    about_window.title("Creator's Corner")
    about_window.geometry("600x200")
    about_window.configure(bg='darkorange')
    tk.Label(about_window, text="Created by: Adhithi.R and Mira 🥷", font=label_font, bg='darkorange', fg='black').pack(pady=15)
    tk.Label(about_window, text="Employee ID: ST#IS#6612, ST#IS#6618", font=entry_font, bg='darkorange', fg='white').pack(pady=10)
    tk.Label(about_window, text="Info: WEB ASSESMENT AND VULNERABILITY Intern @ Supraja Technology 💻🔒", font=entry_font, bg='darkorange', fg='#ffffff').pack(pady=10)
    ok_button = tk.Button(about_window, text="Close", command=about_window.destroy, font=button_font, bg='#4CAF50', fg='#ffffff', bd=0, width=10, height=1)
    ok_button.pack(pady=10)

# Function to animate buttons on hover
def animate_button(button, normal_bg, hover_bg):
    button.bind("<Enter>", lambda e: button.config(bg=hover_bg))
    button.bind("<Leave>", lambda e: button.config(bg=normal_bg))

# Buttons Display
root = tk.Tk()
root.title("USB Physical Security")
root.geometry("600x500")
root.configure(bg='#7695FF')
label_font = font.Font(family="Helvetica", size=12, weight="bold")
button_font = font.Font(family="Helvetica", size=10, weight="bold")
entry_font = font.Font(family="Helvetica", size=10)
status_label = tk.Label(root, text="", font=label_font, bg='#7695FF')
status_label.pack(pady=10)
update_usb_status()
disable_button = tk.Button(root, text="Disable USB", command=disable_usb, font=button_font, bg='#e53935', fg='#ffffff', bd=0, width=15, height=2)
disable_button.pack(pady=20)
animate_button(disable_button, '#e53935', 'salmon')
enable_button = tk.Button(root, text="Enable USB", command=enable_usb, font=button_font, bg='greenyellow', fg='#ffffff', bd=0, width=15, height=2)
enable_button.pack(pady=20)
animate_button(enable_button, '#4CAF50', 'palegreen')
log_text = Text(root, height=8, width=40, font=entry_font, bg='plum', fg='black')
log_text.pack(pady=20)
log_text.insert(tk.END, "\n        USB Activity Log:\n")
settings_button = tk.Button(root, text="Settings", command=open_settings, font=button_font, bg='#1e88e5', fg='#ffffff', bd=0, width=15, height=2)
settings_button.pack(pady=10)
animate_button(settings_button, 'dodgerblue', 'darkturquoise')
icon_image = Image.open("C:/Users/Admin/Downloads/adhithi/logo.jpg")
icon_image = icon_image.resize((70, 70), Image.Resampling.LANCZOS)
about_icon = ImageTk.PhotoImage(icon_image)
about_button = tk.Button(root, image=about_icon, command=show_about, bd=0, activebackground='#FF8A8A')
about_button.place(relx=1.0, rely=0.0, anchor='ne', x=-10, y=10)

# System Tray Integration
root.protocol('WM_DELETE_WINDOW', setup_tray)
root.mainloop()
