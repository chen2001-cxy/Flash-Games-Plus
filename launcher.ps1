param([switch]$Check, [string]$LaunchGame)
$ErrorActionPreference = 'Stop'
if (!$Check -and !$LaunchGame) {
    Start-Process -FilePath (Join-Path $PSScriptRoot '游戏大厅.exe')
    exit 0
}
$games = Get-Content -LiteralPath "$PSScriptRoot\games.json" -Encoding UTF8 -Raw | ConvertFrom-Json
function Get-LaunchInfo($game) {
    $folder = Join-Path $PSScriptRoot $game.name
    $entry = Join-Path $folder $game.entry.Replace('/','\')
    $player = Join-Path $PSScriptRoot 'FlashPlayer34_SA.exe'
    if (!(Test-Path -LiteralPath $player -PathType Leaf)) {
        $player = Join-Path $folder 'FlashPlayer34_SA.exe'
    }
    $problem = ''
    foreach ($file in (@($game.entry) + $game.files)) {
        if (!(Test-Path -LiteralPath (Join-Path $folder $file) -PathType Leaf)) {
            $problem = "缺少文件  $($game.name)\$file"
            break
        }
    }
    if (!$problem -and !(Test-Path -LiteralPath $player -PathType Leaf)) {
        $problem = '请将可信的 FlashPlayer34_SA.exe 放到与游戏大厅.exe 相同的目录，再点击启动。'
    }
    $work = $folder
    if ($game.work) { $work = Join-Path $folder $game.work }
    if (!$problem -and !(Test-Path -LiteralPath $work -PathType Container)) {
        $problem = "缺少工作目录  $work"
    }
    [pscustomobject]@{Player=$player; Entry=$entry; Work=$work; Problem=$problem}
}
function Start-Title($game) {
    try {
        $info = Get-LaunchInfo $game
        if ($info.Problem) { throw $info.Problem }
        # Windows PowerShell 5.1 Start-Process adds a trailing space to the
        # argument string. Pass the quoted SWF path to the projector verbatim.
        $start = New-Object System.Diagnostics.ProcessStartInfo
        $start.FileName = $info.Player
        $start.WorkingDirectory = $info.Work
        $start.UseShellExecute = $false
        $start.Arguments = '"' + $info.Entry + '"'
        $process = [System.Diagnostics.Process]::Start($start)
        $process.Dispose()
    } catch {
        if ($LaunchGame) { throw }
        [void][Windows.Forms.MessageBox]::Show($_.Exception.Message, $game.name)
    }
}
if ($LaunchGame) {
    $selected = @($games | Where-Object { $_.name -eq $LaunchGame })
    if ($selected.Count -ne 1) { throw "找不到游戏  $LaunchGame" }
    Start-Title $selected[0]
    exit 0
}
foreach ($game in $games) {
    $info = Get-LaunchInfo $game
    if ($info.Problem) { throw $info.Problem }
    Write-Output $info.Entry
}
