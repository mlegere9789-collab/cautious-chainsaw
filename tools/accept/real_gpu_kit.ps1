# tools/accept/real_gpu_kit.ps1 - the real-GPU check of the Gettysburg Battle Theatre, for Windows PowerShell (5.1 or 7).
# Run it from anywhere, on the computer that has the real graphics card, with Google Chrome installed and the repository (the whole folder, not a zip of one page) unpacked:
#     powershell -ExecutionPolicy Bypass -File .\tools\accept\real_gpu_kit.ps1
# Extra options are passed on (for example  -File .\tools\accept\real_gpu_kit.ps1 --quick). It prints PASS or FAIL for every check and ends with OVERALL: PASS or OVERALL: FAIL;
# the report is docs\accept\REAL-GPU-RUN-<date>.json (and .md). Exit code 0 = PASS, 1 = FAIL, 2 = could not start.
# Needs: Node.js 18 or newer on the PATH (https://nodejs.org), Google Chrome, and the repository's node_modules (run `npm install` once in the repository folder).
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$repo = (Resolve-Path (Join-Path $here '..\..')).Path
$node = Get-Command node -ErrorAction SilentlyContinue
if (-not $node) { Write-Host 'FAIL: Node.js is not installed or not on the PATH. Install the LTS version from https://nodejs.org and open a new PowerShell window.'; exit 2 }
if (-not (Test-Path (Join-Path $repo 'node_modules\playwright-core\index.mjs'))) {
  Write-Host 'node_modules\playwright-core is missing. Running "npm install" once in the repository folder (downloads packages from the npm registry only).'
  Push-Location $repo; try { & npm install --no-audit --no-fund } finally { Pop-Location }
  if (-not (Test-Path (Join-Path $repo 'node_modules\playwright-core\index.mjs'))) { Write-Host 'FAIL: npm install did not provide playwright-core.'; exit 2 }
}
Set-Location $repo
& $node.Source (Join-Path $here 'real_gpu_kit.mjs') @args
exit $LASTEXITCODE
