# 上传到 GitHub 后，在 Render 部署公网网站
# 用法示例：
#   .\upload_github.ps1 -RepoUrl "https://github.com/你的用户名/douyin-copywriter.git"

param(
    [Parameter(Mandatory = $true)]
    [string]$RepoUrl
)

$env:Path = [System.Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path", "User")
Set-Location $PSScriptRoot

if (-not (Test-Path ".git")) {
    Write-Host "错误：当前目录不是 Git 仓库" -ForegroundColor Red
    exit 1
}

git branch -M main 2>$null
git remote remove origin 2>$null
git remote add origin $RepoUrl

Write-Host ""
Write-Host "正在推送到 GitHub..." -ForegroundColor Cyan
git push -u origin main

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "上传成功！" -ForegroundColor Green
    Write-Host "下一步：打开 https://render.com → New → Blueprint → 连接该仓库 → 部署"
    Write-Host "部署完成后会得到公网链接（可发微信给任何人）"
} else {
    Write-Host ""
    Write-Host "推送失败。请检查：" -ForegroundColor Yellow
    Write-Host "  1. GitHub 上是否已创建空仓库（不要勾选 README）"
    Write-Host "  2. 仓库地址是否正确"
    Write-Host "  3. 是否已登录 GitHub（浏览器或 Git 凭据）"
}
