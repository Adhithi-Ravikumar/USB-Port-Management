# USB Physical Security – USB Port Control Application

##  Project Overview

The **USB Physical Security Application** is a Windows-based desktop security solution developed using **Python (Tkinter)**.
It is designed to **control, monitor, and secure USB ports** on a system by allowing authorized users to enable or disable USB access, maintain a whitelist of trusted devices, and log all USB-related activities.

This application helps prevent **unauthorized USB device access**, thereby protecting sensitive systems from malware infections, data theft, and insider threats.

 

##  Objectives

* Prevent unauthorized USB device usage
* Provide password-protected USB port control
* Maintain detailed logs for auditing purposes
* Enable background execution using system tray integration
* Improve system security using open-source technologies

 

##  System Modules

### 1️. User Interface Module

* Developed using **Tkinter**
* Provides an intuitive GUI for:

  * Enabling / disabling USB ports
  * Password entry
  * Viewing logs
  * Accessing settings
* Designed to be user-friendly for both technical and non-technical users

 

### 2️. Logging Module

* Uses Python’s built-in **logging** library
* Logs:

  * USB enable/disable events
  * Device detection events
  * Timestamps for each action
* Logs are saved in `usb_activity.log` and also displayed in the UI

 

### 3️. Notification Module

* Built using the **plyer** library
* Sends real-time desktop notifications for:

  * USB status changes
  * Security-related actions
* Improves user awareness of system state


### 4️. System Tray Integration Module

* Implemented using **pystray**
* Allows the application to:

  * Run in the background
  * Minimize to system tray
  * Be restored or exited easily
* Useful for continuous monitoring without screen clutter

 

### 5️. Password Management Module

* Secures critical actions using password authentication
* Passwords are:

  * Hashed using **PBKDF2 (SHA-256)**
  * Stored securely in a JSON configuration file
* Ensures only authorized users can:

  * Enable USB ports
  * Access settings
  * Change passwords



##  System Testing

The application underwent extensive system testing to ensure reliability and performance:

*  UI responsiveness and accuracy tested
*  USB enable/disable verified by inserting USB devices
*  Logging tested for correctness and timestamp accuracy
*  System tray behavior tested when minimized or closed
*  Password protection tested for invalid and valid credentials



##  Conclusion

The **USB Port Control Application** successfully meets its objective of improving system security by controlling USB access through a secure, user-friendly interface.
Its reliable performance in USB monitoring, password protection, logging, notifications, and whitelist management makes it a **practical solution for environments where USB security is critical**.

The system is highly suitable for **Windows environments**, offering a scalable and dependable approach to protecting sensitive data from unauthorized USB device access.


##  Technologies Used

* Python
* Tkinter
* pystray
* plyer
* PIL (Pillow)
* Windows Registry
* JSON


##  Project Team

* **Adhithi R**
* **Mira Arunkumar**


##  Supervision

* **Upendra** – Senior Security Analyst, Supraja Technologies
* **Krishna** – Junior Security Analyst, Supraja Technologies


##  License

This project is developed for **educational and security research purposes**.

