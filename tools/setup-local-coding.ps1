# Windows only, see docs/windows-pc.md. Run from an ordinary PowerShell session:
# powershell.exe -NoProfile -ExecutionPolicy Bypass -File tools\setup-local-coding.ps1
$ErrorActionPreference = 'Stop'
$model = 'qwen3.5:9b'
$api = 'http://127.0.0.1:11434'

function Assert-Exit([string]$step) {
    if ($LASTEXITCODE -ne 0) { throw "$step failed with exit code $LASTEXITCODE" }
}

if (-not (Get-Command winget.exe -ErrorAction SilentlyContinue)) {
    throw 'WinGet is required. Install App Installer from Microsoft, then rerun this script.'
}

if (-not (Get-Command ollama.exe -ErrorAction SilentlyContinue)) {
    winget.exe install --id Ollama.Ollama --exact --scope user --silent --accept-package-agreements --accept-source-agreements
    Assert-Exit 'Ollama installation'
}

$ollama = (Get-Command ollama.exe -ErrorAction SilentlyContinue).Source
if (-not $ollama) {
    $candidate = Join-Path $env:LOCALAPPDATA 'Programs\Ollama\ollama.exe'
    if (Test-Path $candidate) { $ollama = $candidate }
}
if (-not $ollama) { throw 'Ollama installed, but ollama.exe was not found. Open a new PowerShell session and rerun.' }

# These settings apply to a newly started Ollama server. A running server must be restarted.
$settings = @{
    OLLAMA_FLASH_ATTENTION = '1'
    OLLAMA_KV_CACHE_TYPE = 'q8_0'
    OLLAMA_NUM_PARALLEL = '1'
    OLLAMA_MAX_LOADED_MODELS = '1'
    OLLAMA_KEEP_ALIVE = '-1'
    OLLAMA_CONTEXT_LENGTH = '32768'
}
foreach ($item in $settings.GetEnumerator()) {
    [Environment]::SetEnvironmentVariable($item.Key, $item.Value, 'User')
    [Environment]::SetEnvironmentVariable($item.Key, $item.Value, 'Process')
}

if (-not (Get-Command npm.cmd -ErrorAction SilentlyContinue)) {
    throw 'Node.js/npm is required for the OpenCode CLI.'
}
npm.cmd install -g --allow-scripts=@opencode/cli @opencode/cli
Assert-Exit 'OpenCode installation'

$configDir = Join-Path $env:USERPROFILE '.config\opencode'
$configFile = Join-Path $configDir 'opencode.json'
if (-not (Test-Path $configFile)) {
    New-Item -ItemType Directory -Path $configDir -Force | Out-Null
    @{
        '$schema' = 'https://opencode.ai/config.json'
        model = "ollama/$model"
        providers = @{
            ollama = @{
                models = @{
                    "$model" = @{
                        limit = @{
                            context = 32768
                            output = 8192
                        }
                    }
                    'gemma4:12b' = @{ limit = @{ context = 32768; output = 12288 } }
                }
            }
        }
    } | ConvertTo-Json -Depth 10 | Set-Content -Path $configFile -Encoding utf8
}

try { Invoke-RestMethod "$api/api/version" -TimeoutSec 3 | Out-Null }
catch {
    Start-Process -FilePath $ollama -ArgumentList 'serve' -WindowStyle Hidden
    $ready = $false
    for ($i = 0; $i -lt 30; $i++) {
        Start-Sleep -Seconds 1
        try { Invoke-RestMethod "$api/api/version" -TimeoutSec 2 | Out-Null; $ready = $true; break } catch { }
    }
    if (-not $ready) { throw 'Ollama server did not start.' }
}

& $ollama pull $model
Assert-Exit 'Model download'

foreach ($context in @(16384, 32768)) {
    $request = @{
        model = $model
        messages = @(@{ role = 'user'; content = 'Reply OK.' })
        stream = $false
        keep_alive = -1
        options = @{ num_ctx = $context; num_predict = 8 }
    } | ConvertTo-Json -Depth 10
    try {
        Invoke-RestMethod "$api/api/chat" -Method Post -ContentType 'application/json' -Body $request -TimeoutSec 300 | Out-Null
        $status = (& $ollama ps) -join "`n"
        Write-Host $status
        if ($status -match '100% GPU' -and $status -match [string]$context) {
            Write-Host "Context ${context}: 100% GPU"
        } else {
            Write-Warning "Context ${context}: GPU residency or allocated context did not match. Check ollama ps before using this context."
        }
    } catch {
        Write-Warning "Context $context failed to load: $($_.Exception.Message)"
    }
}

$toolRequest = @{
    model = $model
    stream = $false
    think = $false
    options = @{ num_ctx = 32768; num_predict = 256 }
    messages = @(@{ role = 'user'; content = 'Call read_file for src/main.py. Do not answer in prose.' })
    tools = @(@{
        type = 'function'
        function = @{
            name = 'read_file'
            description = 'Read a file by its path'
            parameters = @{
                type = 'object'
                properties = @{ path = @{ type = 'string' } }
                required = @('path')
            }
        }
    })
} | ConvertTo-Json -Depth 12
$result = Invoke-RestMethod "$api/api/chat" -Method Post -ContentType 'application/json' -Body $toolRequest -TimeoutSec 300
$call = @($result.message.tool_calls)[0]
if (-not $call -or -not $call.function.arguments.path) {
    Write-Warning 'Direct Ollama tool-call arguments were empty. Test a required-argument tool call in the configured coding CLI before autonomous edits.'
} else {
    Write-Host "Tool-call test passed: read_file path = $($call.function.arguments.path)"
}

Write-Host "OpenCode is installed and defaults to $model. Open a new PowerShell session in a repo and run:"
Write-Host '  opencode'
Write-Host 'If Ollama was running before this script, restart it to apply the saved cache and attention settings.'
