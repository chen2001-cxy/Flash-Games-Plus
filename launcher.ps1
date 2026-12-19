param([switch]$Check)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
[Windows.Forms.Application]::EnableVisualStyles()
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
        $problem = '请将可信的 FlashPlayer34_SA.exe 放到与游戏大厅.bat 相同的目录，再点击启动。'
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
        Start-Process -FilePath $info.Player -WorkingDirectory $info.Work -ArgumentList ('"' + $info.Entry + '"')
    } catch {
        [void][Windows.Forms.MessageBox]::Show($_.Exception.Message, $game.name)
    }
}
function New-Text($parent,$caption,$x,$y,$w,$h,$size,$color,$bold=$false) {
    $label = New-Object Windows.Forms.Label
    $label.SetBounds($x,$y,$w,$h)
    $style = if ($bold) { 'Bold' } else { 'Regular' }
    $label.Font = New-Object Drawing.Font('Microsoft YaHei UI',$size,[Drawing.FontStyle]$style,[Drawing.GraphicsUnit]::Pixel)
    $label.ForeColor = [Drawing.ColorTranslator]::FromHtml($color)
    $label.TextAlign = 'MiddleLeft'
    $label.Text = $caption
    $label.UseMnemonic = $false
    $parent.Controls.Add($label)
}
$form = New-Object Windows.Forms.Form
$form.Text = '经典 Flash 游戏厅'
$form.BackColor = [Drawing.ColorTranslator]::FromHtml('#101421')
$form.StartPosition = 'CenterScreen'
$form.FormBorderStyle = 'FixedSingle'
$form.MaximizeBox = $false
$form.AutoScroll = $true
$height = 166 + 148 * $games.Count
$form.ClientSize = New-Object Drawing.Size(786,[Math]::Min($height,([Windows.Forms.Screen]::PrimaryScreen.WorkingArea.Height - 56)))
New-Text $form 'FLASH   /   本地合集' 32 16 400 24 14 '#7DE3CC' $true
New-Text $form '经典游戏厅' 30 42 420 48 32 '#F6F7FF' $true
New-Text $form ("共 {0:D2} 款    ·    修复与增强版" -f $games.Count) 555 51 195 32 15 '#B4BBD2'
$i = 0
foreach ($game in $games) {
    $info = Get-LaunchInfo $game
    if ($Check) {
        if ($info.Problem) { throw $info.Problem }
        Write-Output $info.Entry
    }
    $card = New-Object Windows.Forms.Panel
    $card.SetBounds(32,(106 + 148 * $i),710,132)
    $card.BackColor = [Drawing.ColorTranslator]::FromHtml('#1E2539')
    $form.Controls.Add($card)
    $i++
    New-Text $card ("{0:D2}" -f $i) 20 16 68 52 34 $game.color $true
    New-Text $card $game.tag 18 72 74 26 14 $game.color
    New-Text $card $game.name 106 14 445 36 22 '#FFFFFF' $true
    New-Text $card $game.desc 106 51 450 34 14 '#CDD4E9'
    New-Text $card $game.tip 106 88 455 26 14 $game.color
    $button = New-Object Windows.Forms.Button
    $button.SetBounds(568,43,120,46)
    $button.FlatStyle = 'Flat'
    $button.FlatAppearance.BorderSize = 0
    $button.BackColor = [Drawing.ColorTranslator]::FromHtml($game.color)
    $button.ForeColor = $form.BackColor
    $button.Font = New-Object Drawing.Font('Microsoft YaHei UI',11,[Drawing.FontStyle]::Bold)
    $button.Cursor = [Windows.Forms.Cursors]::Hand
    $button.Text = if ($info.Problem) { '查看缺项' } else { '开始游戏' }
    $button.Tag = $game
    $button.Add_Click({ param($sender,$eventArgs) Start-Title $sender.Tag })
    $card.Controls.Add($button)
}
New-Text $form '存档保存在本机。更换目录前请先备份。' 32 ($height - 52) 700 32 14 '#B4BBD2'
if (!$Check) { [void]$form.ShowDialog() }
$form.Dispose()

