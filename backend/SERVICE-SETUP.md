# Shadowdark Assistant - Windows Service Setup

This guide will help you set up the Shadowdark Assistant to start automatically when your PC boots.

## Prerequisites

1. **Install NSSM (Non-Sucking Service Manager)**

   **Option A: Via Chocolatey (Recommended)**
   ```powershell
   choco install nssm
   ```

   **Option B: Manual Installation**
   - Download from: https://nssm.cc/download
   - Extract the ZIP file
   - Copy `nssm.exe` from the `win64` folder to `C:\Program Files\nssm\nssm.exe`
   - Create the folder if it doesn't exist

2. **Ensure LM Studio is configured**
   - LM Studio should be installed (default: `C:\Users\<YourUsername>\AppData\Local\Programs\LM Studio\LM Studio.exe`)
   - Make sure you have a model loaded and the server configured to run on port 1234

3. **Configure the startup scripts**
   - Copy `start-shadowdark-service.bat.example` to `start-shadowdark-service.bat`
   - Edit `start-shadowdark-service.bat` and update the paths for your system:
     - LM Studio installation path
     - Backend directory path
     - UV executable path
   - Copy `install-service.ps1.example` to `install-service.ps1`
   - Edit `install-service.ps1` and update paths if needed (uses auto-detection by default)

## Installation Steps

### Step 1: Configure Your Scripts

Copy and customize the template files:

```powershell
# Copy the batch script
Copy-Item start-shadowdark-service.bat.example start-shadowdark-service.bat

# Edit the batch script and update the paths in the CONFIGURATION section
notepad start-shadowdark-service.bat

# Copy the PowerShell installation script
Copy-Item install-service.ps1.example install-service.ps1

# (Optional) Edit if you need to customize NSSM path
notepad install-service.ps1
```

### Step 2: Test the Batch Script

Before installing as a service, test that the batch script works:

```cmd
start-shadowdark-service.bat
```

Verify that:
- LM Studio starts
- Backend starts on port 8001
- Health check works: http://localhost:8001/health

Press Ctrl+C to stop the backend when done testing.

### Step 3: Run the Installation Script

1. **Open PowerShell as Administrator**
   - Press `Win + X`
   - Select "Windows PowerShell (Admin)" or "Terminal (Admin)"

2. **Navigate to the backend directory**
   ```powershell
   cd C:\Users\Matt\GitHub\shadowdark-assistant\backend
   ```

3. **Run the installation script**
   ```powershell
   .\install-service.ps1
   ```

4. **Follow the prompts**
   - The script will install and configure the service
   - Choose 'y' when asked if you want to start the service

### Step 3: Verify Installation

Check the service status:
```powershell
Get-Service ShadowdarkAssistant
```

Or use NSSM:
```powershell
& "C:\Program Files\nssm\nssm.exe" status ShadowdarkAssistant
```

## How It Works

1. **Service starts** → Runs `start-shadowdark-service.bat`
2. **Batch script**:
   - Starts LM Studio
   - Waits for LM Studio server to be ready on port 1234
   - Starts the uvicorn backend on port 8001
3. **Caddy** (already running) proxies port 8000 → port 8001

## Managing the Service

### Start the Service
```powershell
net start ShadowdarkAssistant
```

### Stop the Service
```powershell
net stop ShadowdarkAssistant
```

### Restart the Service
```powershell
net stop ShadowdarkAssistant
net start ShadowdarkAssistant
```

### Check Status
```powershell
& "C:\Program Files\nssm\nssm.exe" status ShadowdarkAssistant
```

### View Logs
Logs are stored in:
- `C:\Users\Matt\GitHub\shadowdark-assistant\backend\logs\service.log`
- `C:\Users\Matt\GitHub\shadowdark-assistant\backend\logs\service-error.log`

### Remove the Service
If you need to uninstall:
```powershell
& "C:\Program Files\nssm\nssm.exe" stop ShadowdarkAssistant
& "C:\Program Files\nssm\nssm.exe" remove ShadowdarkAssistant confirm
```

## Troubleshooting

### Service won't start
1. Check logs in `backend\logs\`
2. Verify LM Studio path is correct
3. Make sure port 1234 is not blocked by firewall
4. Try running the batch script manually to see errors:
   ```cmd
   C:\Users\Matt\GitHub\shadowdark-assistant\backend\start-shadowdark-service.bat
   ```

### LM Studio doesn't start
- Check that the path in `start-shadowdark-service.bat` is correct
- Make sure LM Studio is properly installed
- Try starting LM Studio manually first

### Backend can't connect to LM Studio
- Wait a bit longer - LM Studio may need more time to initialize
- Check that a model is loaded in LM Studio
- Verify LM Studio server is running on port 1234
- Check the health endpoint: http://localhost:8001/health

### Port conflicts
- If port 8001 is already in use, you'll need to:
  1. Change the port in `config.py`
  2. Update the Caddyfile reverse proxy target
  3. Reload Caddy: `caddy reload`

## Auto-Start on Boot

Once installed, the service is configured to start automatically when Windows boots. You don't need to do anything - just turn on your PC and the Shadowdark Assistant will be ready!

## Files in This Directory

**Template Files (commit to Git):**
- `start-shadowdark-service.bat.example` - Startup script template
- `install-service.ps1.example` - Service installation script template
- `SERVICE-SETUP.md` - This documentation

**Your Local Files (gitignored):**
- `start-shadowdark-service.bat` - Your customized startup script
- `install-service.ps1` - Your customized installation script
- `logs/service.log` - Service output log
- `logs/service-error.log` - Service error log
