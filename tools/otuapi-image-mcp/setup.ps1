param([switch]$SkipInstall)
$ErrorActionPreference = 'Stop'
$taskPreviousKey = $env:OTUAPI_SETUP_API_KEY
try {
    if (-not (Get-Command node -ErrorAction SilentlyContinue)) { throw 'Install Node.js 20+ first: https://nodejs.org/' }
    $taskNodeVersion = [int](& node -p 'parseInt(process.versions.node)')
    if ($taskNodeVersion -lt 20) { throw 'Node.js 20 or newer is required.' }
    if (-not $SkipInstall) {
        Push-Location $PSScriptRoot
        try {
            & npm.cmd ci --ignore-scripts --no-audit --no-fund
            if ($LASTEXITCODE -ne 0) { throw 'npm ci failed; MCP configuration was not changed.' }
        } finally { Pop-Location }
    }
    # Secrets go through process memory, never a command-line argument or Git.
    $taskSecret = Read-Host 'API Key (hidden; press Enter to reuse an existing local key)' -AsSecureString
    $taskSecretPointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($taskSecret)
    try { $env:OTUAPI_SETUP_API_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($taskSecretPointer) }
    finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($taskSecretPointer) }
    & node (Join-Path $PSScriptRoot 'setup.mjs')
    if ($LASTEXITCODE -ne 0) { throw 'Setup failed; see the message above.' }
    & node (Join-Path $PSScriptRoot 'check-connection.mjs')
    if ($LASTEXITCODE -ne 0) { throw 'MCP installed, but the read-only connection check failed. Check key/network, then run npm run check in the tool folder.' }
} finally {
    $env:OTUAPI_SETUP_API_KEY = $taskPreviousKey
}
