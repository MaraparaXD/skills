param(
    [Parameter(Mandatory)]
    [ValidateSet('node', 'pal', 'serena', 'github', 'postgres', 'semgrep')]
    [string] $Integration
)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$local = Join-Path $root '.hub-local'
New-Item -ItemType Directory -Force -Path (Join-Path $local 'tmp') | Out-Null
$previousTemp = $env:TEMP
$previousTmp = $env:TMP
$env:TEMP = Join-Path $local 'tmp'
$env:TMP = $env:TEMP

try {
    switch ($Integration) {
        'node' {
            $prefix = Join-Path $local 'node'
            New-Item -ItemType Directory -Force -Path $prefix | Out-Null
            Copy-Item -LiteralPath (Join-Path $root 'config/local/npm/package.json'), (Join-Path $root 'config/local/npm/package-lock.json') -Destination $prefix
            npm ci --prefix $prefix --cache (Join-Path $local 'npm-cache') --ignore-scripts --no-audit --no-fund
        }
        'github' {
            if ($env:PROCESSOR_ARCHITECTURE -ne 'AMD64') { throw 'The pinned GitHub MCP build requires Windows x64.' }
            $dir = Join-Path $local 'github-mcp'
            New-Item -ItemType Directory -Force -Path $dir | Out-Null
            $zip = Join-Path $dir 'github-mcp-server_Windows_x86_64.zip'
            Invoke-WebRequest -UseBasicParsing -Uri 'https://github.com/github/github-mcp-server/releases/download/v2.3.0/github-mcp-server_Windows_x86_64.zip' -OutFile $zip
            if ((Get-FileHash -LiteralPath $zip).Hash -ne '15B658171F82622975F9D72037C7AD1CE8A5124CD1D516925C19C908A5B646D8') {
                throw 'GitHub MCP release checksum mismatch.'
            }
            Expand-Archive -Force -LiteralPath $zip -DestinationPath $dir
            & (Join-Path $dir 'github-mcp-server.exe') --version
        }
        'semgrep' {
            wsl.exe -d Ubuntu-22.04 --exec /bin/bash -lc 'uv tool install semgrep==1.180.0'
        }
        default {
            if ($root -notmatch '^[A-Za-z]:\\') { throw 'Use a workspace on a mounted Windows drive.' }
            $wslRoot = '/mnt/' + $root.Substring(0, 1).ToLowerInvariant() + $root.Substring(2).Replace('\', '/')
            $wslScript = "$wslRoot/scripts/install-wsl-integrations.sh"
            wsl.exe -d Ubuntu-22.04 --exec /bin/bash $wslScript $Integration
        }
    }
    if ($LASTEXITCODE -ne 0) { throw "Installation failed for $Integration." }
}
finally {
    $env:TEMP = $previousTemp
    $env:TMP = $previousTmp
}
