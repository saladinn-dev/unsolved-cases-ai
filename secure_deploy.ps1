# PowerShell script to automate minification, add HTTPS security headers, and run Bandit security scan

# -------------------------------------------------
# 1. Install required Python packages (beautifulsoup4)
# -------------------------------------------------
Write-Host "Installing required Python packages..."
python -m pip install --quiet beautifulsoup4 > $null 2>&1

# Verify that the packages are importable
# Verify that the packages are importable using a temporary Python script
$verifyScript = @'
import sys
try:
    import bs4  # beautifulsoup4
    print('Packages imported successfully')
except Exception as e:
    print('Import error:', e)
    sys.exit(1)
'@
$verifyFile = "verify_tmp.py"
Set-Content -Path $verifyFile -Value $verifyScript -Encoding UTF8
Write-Host "Running package verification..."
$verify = python $verifyFile
$exitCode = $LASTEXITCODE
Remove-Item $verifyFile -Force
if ($exitCode -ne 0) {
    Write-Error "Failed to import required Python packages. Aborting."
    exit 1
}
Write-Host $verify

# -------------------------------------------------
# 2. Backup current index.html
# -------------------------------------------------
$timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
$backupPath = "backups\\index-backup-minify-$timestamp.html"
Copy-Item -Path "index.html" -Destination $backupPath -Force
Write-Host "Backup of index.html created at $backupPath"

# -------------------------------------------------
# 3. Minify index.html using a temporary Python script
# -------------------------------------------------
# Minify HTML using BeautifulSoup and regex
$minifyScript = @'
import sys, re
from bs4 import BeautifulSoup

# Read original HTML
with open('index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Parse with BeautifulSoup
soup = BeautifulSoup(html, 'html.parser')

# Collapse whitespace between tags
minified = re.sub(r'>\s+<', '><', str(soup))

# Overwrite the original file
with open('index.html', 'w', encoding='utf-8') as f:
    f.write(minified)

print('Minification complete.')
'@
$minifyFile = "minify_tmp.py"
Set-Content -Path $minifyFile -Value $minifyScript -Encoding UTF8
Write-Host "Running HTML minification..."
python $minifyFile
if ($LASTEXITCODE -ne 0) {
    Write-Error "HTML minification failed."
    exit 1
}
Remove-Item $minifyFile -Force

# -------------------------------------------------
# 4. Create web.config with HTTPS and security headers (for IIS)
# -------------------------------------------------
$webConfig = @'
<?xml version="1.0" encoding="UTF-8"?>
<configuration>
  <system.webServer>
    <httpProtocol>
      <customHeaders>
        <add name="Strict-Transport-Security" value="max-age=31536000; includeSubDomains; preload" />
        <add name="X-Content-Type-Options" value="nosniff" />
        <add name="X-Frame-Options" value="SAMEORIGIN" />
        <add name="Referrer-Policy" value="no-referrer" />
        <add name="Content-Security-Policy" value="default-src 'self'; script-src 'self' https://cdn.tailwindcss.com https://unpkg.com; style-src 'self' 'unsafe-inline' https://unpkg.com; img-src 'self' data:; connect-src 'self'; font-src 'self' data:" />
      </customHeaders>
    </httpProtocol>
  </system.webServer>
</configuration>
'@
Set-Content -Path "web.config" -Value $webConfig -Encoding UTF8
Write-Host "web.config created with security headers."

# -------------------------------------------------
# 5. (Skipped) Bandit security scanner – not required per user request
# -------------------------------------------------
Write-Host "Bandit scan skipped as per user instruction."


Write-Host "Automation steps completed successfully."
