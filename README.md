# 🕵️‍♂️ Automated Background Check Agent - User Guide

Welcome! This tool is designed to automate your manual work of searching Google for background checks. It behaves like a smart robot assistant that types, searches, and files documents for you.

---

## 🚀 1. Quick Start (Daily Use)
*If you have already installed the tool, here is how to use it:*

1.  **Prepare Excel**: Ensure your names are in `Untitled spreadsheet - Sheet1 (1).csv`. **Close the file**.
2.  **Run Agent**: Double-click on **`run_automation.bat`**.
3.  **Wait**: A black window and a browser will open. The robot will start searching.
4.  **Done**: When finished, it will play a tune 🎵 and open the results folder automatically.

---

## �️ 2. One-Time Setup
*You only need to do this the very first time you use this on a new computer.*

**Step A: Install Python**
1.  Download Python 3.12 from [python.org](https://www.python.org/downloads/).
2.  Run the installer.
3.  **IMPORTANT**: Check the box **"Add Python to PATH"** at the bottom before clicking Install.

**Step B: Install Robot Brains**
1.  Double-click the file **`install_setup.bat`**.
2.  A black window will appear and download necessary files.
3.  Wait until it says "Setup Complete!" and close the window.

---

## 🌟 3. Key Features

### 🧠 Smart Resume (Don't worry about stopping!)
If the power goes out, or you accidentally close the window, **don't worry!**
Just run the tool again. It acts smart:
- It checks which PDFs are ALREADY there.
- It **skips** them (fast-forwarding). ⏭️
- It only searches for the *remaining* people.

### 🔊 Alarm System
The robot knows when Google tries to stop it.
- If a CAPTCHA ("I'm not a robot") appears, the robot **stops**.
- It **Beeps 3 times** loudly to call you. 🔊
- You just need to click the checkbox in the browser, and the robot will auto-detect it and resume.

### ☕ Smart Coffee Breaks
To prevent Google from blocking you, the robot takes a **30-second break** every 50 searches.
It will tell you: *"Taking a smart coffee break..."*. This is normal!

### 📊 Excel Summary Report
At the end of the day, you get more than just PDFs.
Look for **`Summary_Report_YYYY-MM-DD.xlsx`** in the folder.
It lists:
- Every name checked.
- Whether it was "Success" or "Failed".
- The exact PDF filename.

---

## 📂 4. Output Structure
The tool creates a super-organized filing system for you:

**Folder Name:** `Google Search`
Inside, it organizes by **Client** -> **Director** -> **Date**.

**Example:**
```text
Google Search/
 └── #651 Laurent/              (Client Name)
      └── ANTON EMMANUEL/       (Director Name)
           └── 2025-12-19/      (Date of Search)
                ├── ANTON_Fraud.pdf
                ├── ANTON_Scam.pdf
                └── ...
```

---

## ❓ 5. Troubleshooting & FAQ

**Q: The window closes instantly when I double-click it!**
A: This usually means Python is not installed correctly. Try re-installing Python and make sure to check **"Add Python to PATH"**.

**Q: It says "PermissionError" or "Cannot read CSV".**
A: You probably have the CSV file open in Excel. **Save and Close** the Excel file, then try again.

**Q: Google is asking for CAPTCHAs constantly (Blocking me).**
A: This happens if you do too many searches too fast.
**Solution:**
1.  **Switch Internet**: Connect to a Mobile Hotspot (phone internet). This gives you a new digital ID and usually fixes it instantly.
2.  **Wait**: Close the tool and wait 15-20 minutes.
3.  **Restart**: Run it again. It will resume where it left off.

**Q: Can I minimize the browser window?**
A: **Better not.** You can engage in other work and put other windows *on top* of it, but don't minimize it to the taskbar completely, as some browsers stop rendering the page (saves blank PDFs).

---

**Developed for Vakil Automation | Version 1.0 (Final Release)**
