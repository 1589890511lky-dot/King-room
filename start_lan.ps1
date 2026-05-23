# 同一 WiFi 下，手机/同事可访问（电脑需保持运行）
$env:HOST = "0.0.0.0"
$env:FLASK_DEBUG = "1"
$env:PORT = "5000"

$ip = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object {
    $_.InterfaceAlias -notmatch "Loopback" -and $_.IPAddress -notmatch "^169"
} | Select-Object -First 1).IPAddress

Write-Host ""
Write-Host "本机访问:  http://127.0.0.1:5000"
if ($ip) { Write-Host "局域网访问: http://${ip}:5000  (同一 WiFi 的人可用)" }
Write-Host "按 Ctrl+C 停止服务"
Write-Host ""

Set-Location $PSScriptRoot
python app.py
