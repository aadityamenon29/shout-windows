#!/bin/bash
# Automated Windows 11 ARM VM setup for testing Shout on macOS via UTM
# Usage: ./test-vm-setup.sh
set -e

echo "=== Shout Windows Test VM Setup ==="
echo ""

# Check UTM is installed
if [ ! -d "/Applications/UTM.app" ]; then
    echo "ERROR: UTM is not installed. Run: brew install --cask utm"
    exit 1
fi
echo "[OK] UTM is installed"

# Check CrystalFetch is installed
if [ ! -d "/Applications/CrystalFetch.app" ]; then
    echo "ERROR: CrystalFetch is not installed. Run: brew install --cask crystalfetch"
    exit 1
fi
echo "[OK] CrystalFetch is installed"

ISO_DIR="$HOME/Downloads"

# Check if a Windows ARM ISO already exists
EXISTING_ISO=$(find "$ISO_DIR" -maxdepth 1 -name "*.iso" -newer /Applications/UTM.app | head -1)

if [ -n "$EXISTING_ISO" ]; then
    echo "[OK] Found ISO: $EXISTING_ISO"
    echo ""
    echo "Skipping CrystalFetch — using existing ISO."
else
    echo ""
    echo "Step 1: Download Windows 11 ARM ISO"
    echo "--------------------------------------"
    echo "Opening CrystalFetch. In the app:"
    echo "  1. Select 'Windows 11' and 'ARM64'"
    echo "  2. Pick English, click Download"
    echo "  3. Save the ISO to ~/Downloads"
    echo ""
    open -a CrystalFetch
    echo "Press ENTER here once the ISO download is complete..."
    read -r
    EXISTING_ISO=$(find "$ISO_DIR" -maxdepth 1 -name "*.iso" -newer /Applications/UTM.app | head -1)
    if [ -z "$EXISTING_ISO" ]; then
        echo "ERROR: No ISO found in ~/Downloads. Please try again."
        exit 1
    fi
    echo "[OK] Found ISO: $EXISTING_ISO"
fi

echo ""
echo "Step 2: Create UTM Virtual Machine"
echo "--------------------------------------"
echo "Opening UTM. In the app:"
echo "  1. Click '+' (Create a New Virtual Machine)"
echo "  2. Choose 'Virtualize'"
echo "  3. Choose 'Windows'"
echo "  4. Check 'Install Windows 10 or higher'"
echo "  5. Browse to: $EXISTING_ISO"
echo "  6. Set RAM to 4096 MB (or more)"
echo "  7. Set CPU cores to 4 (or more)"
echo "  8. Set disk size to 64 GB"
echo "  9. Click 'Save', then start the VM"
echo ""
open -a UTM
echo "Press ENTER once Windows is installed and booted..."
read -r

echo ""
echo "Step 3: Inside the Windows VM, run these commands"
echo "--------------------------------------"
echo ""
echo "  1. Open PowerShell (search 'PowerShell' in Start menu)"
echo "  2. Install Python:"
echo "     winget install Python.Python.3.12"
echo "  3. Install uv:"
echo "     irm https://astral.sh/uv/install.ps1 | iex"
echo "  4. Install Git:"
echo "     winget install Git.Git"
echo "  5. Close and reopen PowerShell, then:"
echo "     cd ~\Desktop"
echo "     git clone https://github.com/aadityamenon29/shout-windows.git"
echo "     cd shout-windows"
echo "     powershell -ExecutionPolicy Bypass -File setup.ps1"
echo "     .\run.bat"
echo ""
echo "Done! Shout should now be running in the Windows system tray."
