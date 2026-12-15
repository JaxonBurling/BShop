# 晴川优品 - 一键启动脚本
# 用法（在项目根目录或任意目录执行）：
#   powershell -ExecutionPolicy Bypass -File .\scripts\start-all.ps1
#
# 前提：
#   1. MySQL 服务已启动；
#   2. 已按 README 完成数据库初始化；
#   3. backend\.env 存在；
#   4. backend\.venv 与两个前端的 node_modules 已安装（首次使用请先按 README 安装依赖）。
#
# 本脚本会打开三个独立的 PowerShell 窗口分别运行 Flask、顾客商城和管理后台。
# 关闭对应窗口即可停止对应服务。

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$backendDir = Join-Path $projectRoot 'backend'
$webDir = Join-Path $projectRoot 'mall-web'
$adminDir = Join-Path $projectRoot 'mall-admin'
$pythonExe = Join-Path $backendDir '.venv\Scripts\python.exe'
$envPath = Join-Path $backendDir '.env'

if (-not (Test-Path -LiteralPath $envPath)) {
    throw '未找到 backend\.env，请先复制 backend\.env.example 为 backend\.env 并填写数据库连接信息。'
}
if (-not (Test-Path -LiteralPath $pythonExe)) {
    throw '未找到 backend\.venv，请先按 README 创建 Python 虚拟环境并安装 backend\requirements.txt。'
}
if (-not (Test-Path -LiteralPath (Join-Path $webDir 'node_modules'))) {
    throw '未找到 mall-web\node_modules，请先在 mall-web 目录执行 npm install。'
}
if (-not (Test-Path -LiteralPath (Join-Path $adminDir 'node_modules'))) {
    throw '未找到 mall-admin\node_modules，请先在 mall-admin 目录执行 npm install。'
}

function Test-LocalPort {
    param([int]$Port)
    try {
        $connection = Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction Stop
        return [bool]$connection
    } catch {
        return $false
    }
}

$shell = (Get-Process -Id $PID).Path

Write-Host ''
Write-Host '正在启动晴川优品电商系统...' -ForegroundColor DarkGreen

if (Test-LocalPort 5000) {
    Write-Host '  [跳过] 5000 端口已被占用，Flask 可能已在运行。' -ForegroundColor Yellow
} else {
    Start-Process -FilePath $shell -WorkingDirectory $backendDir `
        -ArgumentList @('-NoExit', '-Command', "& '.\\.venv\\Scripts\\python.exe' run.py")
    Write-Host '  [启动] Flask API  -> http://127.0.0.1:5000'
}

if (Test-LocalPort 5173) {
    Write-Host '  [跳过] 5173 端口已被占用，顾客商城可能已在运行。' -ForegroundColor Yellow
} else {
    Start-Process -FilePath $shell -WorkingDirectory $webDir `
        -ArgumentList @('-NoExit', '-Command', 'npm run dev')
    Write-Host '  [启动] 顾客商城    -> http://127.0.0.1:5173'
}

if (Test-LocalPort 5174) {
    Write-Host '  [跳过] 5174 端口已被占用，管理后台可能已在运行。' -ForegroundColor Yellow
} else {
    Start-Process -FilePath $shell -WorkingDirectory $adminDir `
        -ArgumentList @('-NoExit', '-Command', 'npm run dev')
    Write-Host '  [启动] 管理后台    -> http://127.0.0.1:5174'
}

Write-Host ''
Write-Host '三个服务会在独立窗口运行，请稍等几秒后再打开浏览器。' -ForegroundColor Green
Write-Host ''
