# 🖥️ Transferring Billing Software to Windows Factory PC

## Overview

Your software is a **100% offline, self-contained Python + FastAPI app**.  
Moving it to Windows requires 3 things:

1. Copy the project files
2. Install Python on the Windows PC
3. Install the WeasyPrint PDF library (needs a special Windows step)

---

## STEP 1 — Copy the Project Files to Windows

Copy the **entire `Billing Software` folder** from your Mac to the Windows PC.

**Best methods (choose one):**

| Method | How |
|---|---|
| **USB Flash Drive** | Copy folder → plug into Windows PC → paste |
| **WhatsApp / Email** | Zip the folder → send to yourself → download on Windows |
| **Google Drive / OneDrive** | Upload from Mac → download on Windows |

> ⚠️ **Important:** Copy the **entire folder**, including the `data/` subfolder inside it.  
> The `data/billing.db` file is your database — it contains all your invoices and products.

**Suggested destination path on Windows:**
```
C:\BillingSoftware\
```

---

## STEP 2 — Install Python on the Windows PC

1. Go to 👉 **https://www.python.org/downloads/windows/**
2. Download **Python 3.11** or newer (the latest stable version)
3. Run the installer

> 🚨 **CRITICAL:** On the very first screen of the installer, you **MUST tick** the checkbox:
>
> **☑ Add Python to PATH**
>
> If you miss this, the software will not start.

4. Click **Install Now** and wait for it to finish
5. Open **Command Prompt** (`Win + R` → type `cmd` → Enter) and verify:
   ```
   python --version
   ```
   You should see something like: `Python 3.11.x`

---

## STEP 3 — Install WeasyPrint's Windows Dependencies (GTK3)

WeasyPrint (the PDF generator) needs **GTK3 runtime libraries** on Windows.  
This is a **one-time installation** — you never need to repeat it.

1. Download the GTK3 runtime installer:  
   👉 **https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer/releases**  
   Download the latest `.exe` file (e.g. `gtk3-runtime-3.x.x-...-ts-win64.exe`)

2. Run the installer — use **all default settings**, click Next → Install

3. **Restart the Windows PC** after GTK installation

> 📝 **Note:** This is the only "extra" step compared to Mac.  
> On Mac, Homebrew handled this automatically.  
> On Windows, GTK needs to be installed manually once.

---

## STEP 4 — Install Python Dependencies

1. Open **Command Prompt** (`Win + R` → `cmd` → Enter)
2. Navigate to your project folder:
   ```cmd
   cd C:\BillingSoftware
   ```
3. Install all dependencies:
   ```cmd
   pip install -r requirements.txt
   ```
4. Wait for it to finish *(may take 2–5 minutes the first time)*

---

## STEP 5 — Run the Software

### Option A — Double-click (Easiest ✅)

Simply **double-click `run.bat`** inside the `BillingSoftware` folder.

- A black terminal window will open
- Your default browser will launch automatically at `http://127.0.0.1:8000`

### Option B — From Command Prompt

```cmd
cd C:\BillingSoftware
run.bat
```

> ⚠️ **Keep the black terminal window OPEN** while using the software.  
> Closing it stops the server. When closed, the database is automatically backed up.

---

## STEP 6 — Move Your Existing Data (Optional)

If you already have invoices on your Mac and want to carry them over to Windows:

1. On your **Mac**, go to `Billing Software/data/`
2. Copy `billing.db` *(this is your entire database)*
3. On **Windows**, paste it into `C:\BillingSoftware\data\` — replace the existing file
4. Also copy the `generated_pdfs/` folder to keep your existing PDF copies

---

## Daily Usage on Windows

Every day at the factory, just do this:

```
1. Double-click  run.bat
2. Browser opens automatically — use the software
3. When done — close the black terminal window (auto-backup runs)
```

---

## Quick Troubleshooting

| Problem | Fix |
|---|---|
| `'python' is not recognized` | Reinstall Python and tick **Add to PATH** during setup |
| PDF not generating / WeasyPrint error | Install GTK3 runtime (Step 3) and restart the PC |
| Browser shows "This site can't be reached" | Make sure the black `run.bat` terminal window is still open |
| Port already in use | Restart the PC, then run `run.bat` again |
| Software opens but data is missing | Copy `data/billing.db` from Mac (Step 6) |

---

## Summary Checklist

- [ ] Copied entire `Billing Software` folder to Windows PC
- [ ] Installed Python 3.11+ with **Add to PATH** ticked
- [ ] Installed GTK3 Runtime from GitHub
- [ ] Restarted the Windows PC after GTK installation
- [ ] Ran `pip install -r requirements.txt` in Command Prompt
- [ ] Double-clicked `run.bat` — browser opened at `http://127.0.0.1:8000` ✅
- [ ] (Optional) Copied `data/billing.db` from Mac to bring existing invoices
