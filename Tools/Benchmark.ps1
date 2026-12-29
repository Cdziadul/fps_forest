[CmdletBinding()]
param(
    [ValidateSet('Low', 'Medium', 'High', 'Epic', 'All')][string]$Quality = 'High',
    [ValidateRange(5,600)][int]$Seconds = 24,
    [string]$Executable = '',
    [string]$Results = '',
    [int]$GpuIndex = -1,
    [switch]$UseDummyAudio
)

# A real Windows viewport is required. The application writes unscaled frame
# intervals, while Windows counters measure only the application's process.
$ErrorActionPreference = 'Stop'
if (-not $Executable) {
    $Executable = Join-Path $PSScriptRoot 'Brackenwood.exe'
    if (-not (Test-Path -LiteralPath $Executable)) {
        $Executable = Join-Path $PSScriptRoot '..\Distribution\Brackenwood\Brackenwood.exe'
    }
}
$Executable = (Resolve-Path -LiteralPath $Executable).Path
if (-not $Results) {
    $Results = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Brackenwood Benchmarks'
}
$stamp = [DateTime]::UtcNow.ToString('yyyyMMdd-HHmmss-fff')
$folder = Join-Path $Results $stamp
$null = New-Item -ItemType Directory -Path $folder -Force
$folder = (Resolve-Path -LiteralPath $folder).Path
$presets = @($Quality)
if ($Quality -eq 'All') { $presets = @('Low','Medium','High','Epic') }
$digest = (Get-FileHash -LiteralPath $Executable -Algorithm SHA256).Hash.ToLowerInvariant()
$summary = @()

function Get-BrackenwoodEngineSample {
    param([int]$GameId)
    $paths = @("\GPU Engine(pid_$($GameId)_*)\Utilization Percentage",
               "\GPU Process Memory(pid_$($GameId)_*)\Dedicated Usage",
               "\GPU Process Memory(pid_$($GameId)_*)\Shared Usage")
    $samples = (Get-Counter -Counter $paths -SampleInterval 1 -MaxSamples 1 -ErrorAction Stop).CounterSamples
    $threeD = @($samples | Where-Object { $_.InstanceName -match '_engtype_3d$' -and $_.Status -in @(0,1) })
    $dedicated = @($samples | Where-Object { $_.Path -like '*\dedicated usage' -and $_.Status -in @(0,1) })
    $shared = @($samples | Where-Object { $_.Path -like '*\shared usage' -and $_.Status -in @(0,1) })
    if ($threeD.Count -lt 1) { throw 'No readable process 3D counter.' }
    $record = [ordered]@{
        Utc = [DateTime]::UtcNow.ToString('o')
        Process3DPercent = [Math]::Round(($threeD | Measure-Object -Property CookedValue -Maximum).Maximum, 3)
        DedicatedMiB = $null
        SharedMiB = $null
        WorkingSetMiB = [Math]::Round((Get-Process -Id $GameId).WorkingSet64 / 1MB, 2)
    }
    if ($dedicated.Count -gt 0) {
        $record.DedicatedMiB = [Math]::Round(($dedicated | Measure-Object -Property CookedValue -Sum).Sum / 1MB, 2)
    }
    if ($shared.Count -gt 0) {
        $record.SharedMiB = [Math]::Round(($shared | Measure-Object -Property CookedValue -Sum).Sum / 1MB, 2)
    }
    [PSCustomObject]$record
}

foreach ($name in $presets) {
    $resultPath = Join-Path $folder $name
    $null = New-Item -ItemType Directory -Path $resultPath
    $flag = Join-Path $resultPath 'timing.txt'
    $parameters = @('--windowed','--resolution','1920x1080','--position','0,0','--disable-vsync',
                    '--log-file',('"'+(Join-Path $resultPath 'runtime.log')+'"'))
    if ($GpuIndex -ge 0) { $parameters += @('--gpu-index', [string]$GpuIndex) }
    if ($UseDummyAudio) { $parameters += @('--audio-driver','Dummy') }
    $parameters += @('--', ('"--benchmark='+$resultPath+'"'), '--size=1920x1080', "--quality=$name", "--seconds=$Seconds")
    Write-Host "Measuring $name for $Seconds seconds after warmup."
    $game = Start-Process -FilePath $Executable -WorkingDirectory (Split-Path -Parent $Executable) -WindowStyle Hidden -ArgumentList $parameters -PassThru
    $data = @()
    $started = [DateTime]::UtcNow
    while (-not $game.HasExited -and -not (Test-Path -LiteralPath $flag)) {
        if (([DateTime]::UtcNow - $started).TotalSeconds -gt 180) {
            throw "No timed section after 180 seconds. Check $resultPath\runtime.log."
        }
        Start-Sleep -Milliseconds 100
    }
    if (Test-Path -LiteralPath $flag) {
        # timing.txt appears when the application enters its timed section.
        # Use the launched PID rather than racing a file write on startup.
        $gameId = $game.Id
        while ((Test-Path -LiteralPath $flag) -and (-not $game.HasExited)) {
            if (([DateTime]::UtcNow - $started).TotalSeconds -gt $Seconds + 180) {
                throw "Timed section did not finish. Inspect $resultPath."
            }
            try {
                $next = Get-BrackenwoodEngineSample -GameId $gameId
                if (Test-Path -LiteralPath $flag) { $data += $next }
            } catch {
                if (Test-Path -LiteralPath $flag) {
                    Write-Warning "GPU counters unavailable. Frame data is still recorded. $($_.Exception.Message)"
                }
                break
            }
        }
    }
    if (-not $game.WaitForExit(($Seconds + 120)*1000)) { throw "Benchmark failed to exit. Inspect $resultPath." }
    $stats = Join-Path $resultPath 'benchmark.json'
    if ($game.ExitCode -ne 0 -or -not (Test-Path -LiteralPath $stats)) {
        throw "Run failed or interrupted. Inspect $resultPath."
    }
    if ($data.Count -gt 0) {
        $data | Export-Csv -Path (Join-Path $resultPath 'windows-gpu.csv') -NoTypeInformation -Encoding UTF8
    }
    $report = Get-Content -LiteralPath $stats -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($report.resolution[0] -ne 1920 -or $report.resolution[1] -ne 1080 -or $report.preset -ne $name -or
        $report.overall.duration_s -lt $Seconds -or $report.fixed_view -ne -1 -or $report.excluded -or
        $report.vsync -ne 0 -or -not $report.packaged -or $report.debug_build) {
        throw 'Unexpected preset, size, duration, route or executable type. Check benchmark.json.'
    }
    $valid3D = @($data | Where-Object {
        $_.Process3DPercent -ge 0 -and $_.Process3DPercent -le 100
    })
    $mean3D = $null
    if ($valid3D.Count) {
        $mean3D = [math]::Round(($valid3D | Measure-Object -Property Process3DPercent -Average).Average, 2)
    }
    $summary += [pscustomobject][ordered]@{
        Preset = $report.preset
        Device = $report.device
        Output = $report.resolution -join 'x'
        Scale = [math]::Round($report.scale, 4)
        Frames = $report.overall.frames
        Seconds = [math]::Round($report.overall.duration_s, 4)
        MeanFPS = [math]::Round($report.overall.fps, 2)
        Slowest1PercentFPS = [math]::Round($report.overall.slowest_1pct_fps, 2)
        MedianMs = $report.overall.median_ms
        P95Ms = $report.overall.p95_ms
        P99Ms = $report.overall.p99_ms
        Over60HzBudget = $report.overall.over_60hz_budget
        ProcessSamples = $data.Count
        Process3DSamples = $valid3D.Count
        Rejected3DSamples = $data.Count - $valid3D.Count
        Mean3DPercent = $mean3D
        PeakDedicatedMiB = ($data | Measure-Object DedicatedMiB -Maximum).Maximum
        PeakSharedMiB = ($data | Measure-Object SharedMiB -Maximum).Maximum
        PeakWorkingSetMiB = ($data | Measure-Object WorkingSetMiB -Maximum).Maximum
        ExecutableSHA256 = $digest
    }
    $summary | Export-Csv -LiteralPath (Join-Path $folder 'summary.csv') -NoTypeInformation -Encoding UTF8
    Write-Host ('{0} on {1} averaged {2:N2} FPS with {3} Windows counter samples.' -f $name, $report.device, $report.overall.fps, $data.Count)
}
Write-Host "Reports are in $folder"
