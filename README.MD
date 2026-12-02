# Advanced Reboot <img src="Images/icon.ico" width="25" alt="Icon">

A utility for rebooting into UEFI, Boot Menu, Safe Mode (CLI), and performing a normal restart.

> ⚠️ **Important:** Please read the [disclaimer](<Inno Setup Files/desc.txt>) before use. <br> The author is not responsible for any damage to your device.

*This project was created by an enthusiast (please don't judge too harshly). I honestly don't care that the Tkinter GUI in the Python code is a bit rough around the edges - the main thing is that it works.* 
*(In a future version, there might be a proper UI with Blackjack and Safe Mode. 😉)*

If you have a PC with an MSI, Biostar, Gigabyte, or any American Megatrends UEFI/BIOS, you may experience issues related to Fast Boot. It sometimes happens that when the PC boots, the keys for entering the Boot Menu and UEFI don't work. This utility solves that problem. It also works in Safe Mode, in case the system is in really bad shape.

**100% open source project.**

Supports Windows 10 21H2 and above. Tests were conducted on the following systems: Windows 10 LTSC 21H2 (virtual machine) and Windows 11 IoT Enterprise LTSC 24H2 (host).

<p>
<img src="Images/winver-win11.png" width="300" alt="Windows 11 Version"> 
<img src="Images/winver-win10.png" width="300" alt="Windows 10 Version">
</p>

---

### 📦 Usage Options

**1. Portable GUI (`portable-ar.exe`)**  
This is a standalone executable. You can drop it on your desktop or anywhere else-just double-click it whenever you need to run the tool.

**2. Installer GUI (`setup-ar.exe`) - *Recommended***  
Simply run the installer and use the app. This is the most stable option; it works fine both in Safe Mode and normal boot. 

> ⚠️ **Known Issue:** During testing, I used a modified Windows 10 LTSC VM with a Russian locale. I encountered some encoding/interface glitches (e.g., UI elements). Since the program itself is in English, this is a Windows-specific locale quirk, not an app bug.

**3. Portable CLI (`ar-cli.bat`)**  
A standalone CLI version. 

> ⚠️ **Limitation:** You may encounter issues trying to launch this in Safe Mode. If that happens, just use the GUI version instead.

**4. PowerShell CLI Installer (`powershell-cli-installer.zip`)**  
Extract and run the installer. This will install the CLI version and automatically add it to your system **PATH**. After that, you can launch it via `Win + R`, type `ar-cli`, and it will request Administrator privileges. 

> ⚠️ **Limitation:** Same as option 3-it may still have issues in Safe Mode, so the GUI version remains the safer bet.

---

### 📸 Screenshots

<p>
<img src="Images/preview.png" width="750" alt="Preview">
</p>

---

### 🔐 How to Correctly Enter Safe Mode

<p>
<img src="Images/Windows 10 DEV-2026-11-21-11-55-17.png" width="500" alt="Safe Mode Issue">
</p>

Due to Windows-specific quirks, you may encounter issues such as the one shown in the screenshot (being unable to access the CLI interface from Safe Mode). The solution is straightforward: simply use the GUI version, which is available in both portable and installer formats.

If you need to exit Safe Mode, first click **Restore normal boot mode (remove Secure Boot flag)**, and then select **Normal reboot**.

## 🛠️ Compilation Guide

### Compiling the Python Code

You will need `pyinstaller` installed. You can install it via pip:

```bash
pip install pyinstaller
```

Then, run the following command to build the executable:

```bash
pyinstaller --noconsole --onefile --windowed ar.py
```

### Compiling the Installer (Inno Setup)

This part is even simpler. 

1. Open the `inno-for-compilate.iss` file in **Inno Setup**.
2. Update the `PATH_TO_YOUR_FILES` placeholders to point to the `.exe` file you just compiled.
3. *(Optional)* Alternatively, you can skip the Python compilation step entirely and just use the pre-compiled portable version.

---

### 📄 License

This project is licensed under the **MIT License**. See the [LICENSE](LICENSE.MD) file for details.