# 晴川优品 - 演示机数据库初始化脚本
# 用法（在项目根目录或任意目录执行）：
#   powershell -ExecutionPolicy Bypass -File .\scripts\init-db.ps1
#   powershell -ExecutionPolicy Bypass -File .\scripts\init-db.ps1 -Force
#
# 脚本会读取 backend\.env 中的 DB_HOST / DB_PORT / DB_USER / DB_PASSWORD / DB_NAME，
# 然后调用本机 mysql.exe 执行 database\init.sql。
# 注意：init.sql 会清空并重建 qingchuan_mall 中的业务表，请先确认！

[CmdletBinding()]
param(
    [switch]$Force
)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$envPath = Join-Path $projectRoot 'backend\.env'
$sqlPath = Join-Path $projectRoot 'database\init.sql'

if (-not (Test-Path -LiteralPath $envPath)) {
    throw "未找到 backend\.env，请先复制 backend\.env.example 为 backend\.env 并填写数据库连接信息。"
}
if (-not (Test-Path -LiteralPath $sqlPath)) {
    throw "未找到 database\init.sql。"
}

$settings = @{}
Get-Content -LiteralPath $envPath -Encoding UTF8 | ForEach-Object {
    $line = $_.Trim()
    if ($line -and -not $line.StartsWith('#') -and $line -match '^([A-Za-z0-9_]+)=(.*)$') {
        $settings[$Matches[1]] = $Matches[2].Trim().Trim('"')
    }
}

$dbHost = if ($settings.ContainsKey('DB_HOST')) { $settings['DB_HOST'] } else { '127.0.0.1' }
$dbPort = if ($settings.ContainsKey('DB_PORT')) { $settings['DB_PORT'] } else { '3306' }
$dbUser = if ($settings.ContainsKey('DB_USER')) { $settings['DB_USER'] } else { 'root' }
$dbPassword = if ($settings.ContainsKey('DB_PASSWORD')) { $settings['DB_PASSWORD'] } else { '' }
$dbName = if ($settings.ContainsKey('DB_NAME')) { $settings['DB_NAME'] } else { 'qingchuan_mall' }

$mysqlCommand = Get-Command mysql.exe -ErrorAction SilentlyContinue
$mysql = if ($mysqlCommand) { $mysqlCommand.Source } else { $null }
if (-not $mysql) {
    $candidates = Get-ChildItem 'C:\Program Files\MySQL' -Directory -ErrorAction SilentlyContinue |
        Sort-Object Name -Descending |
        ForEach-Object { Join-Path $_.FullName 'bin\mysql.exe' } |
        Where-Object { Test-Path -LiteralPath $_ }
    $mysql = $candidates | Select-Object -First 1
}
if (-not $mysql) {
    throw '未找到 mysql.exe，请安装 MySQL 8.x 客户端，或把 MySQL 的 bin 目录加入 PATH。'
}

Write-Host ''
Write-Host '============================================================' -ForegroundColor DarkGreen
Write-Host ' 晴川优品 · 数据库初始化' -ForegroundColor DarkGreen
Write-Host '============================================================' -ForegroundColor DarkGreen
Write-Host "  MySQL  : $mysql"
Write-Host "  地址   : ${dbHost}:${dbPort}"
Write-Host "  账号   : $dbUser"
Write-Host "  目标库 : $dbName  （脚本会清空并重建该库中的业务表）"
Write-Host ''
if (-not $Force) {
    Write-Host '  演示数据中的订单日期会按导入时间动态生成，便于展示近 12 个月图表。' -ForegroundColor Yellow
    $answer = Read-Host '  确认执行请输入 YES（其他输入将取消）'
    if ($answer -ne 'YES') {
        Write-Host '已取消，未修改数据库。'
        return
    }
}

$sqlForMysql = $sqlPath.Replace('\', '/')
$previousPassword = $env:MYSQL_PWD
try {
    $env:MYSQL_PWD = $dbPassword
    & $mysql -h $dbHost -P $dbPort -u $dbUser --default-character-set=utf8mb4 -e "source $sqlForMysql"
    if ($LASTEXITCODE -ne 0) {
        throw "mysql 导入失败，退出码 $LASTEXITCODE"
    }
} finally {
    if ($null -eq $previousPassword) {
        Remove-Item Env:MYSQL_PWD -ErrorAction SilentlyContinue
    } else {
        $env:MYSQL_PWD = $previousPassword
    }
}

Write-Host ''
Write-Host '数据库初始化完成！' -ForegroundColor Green
Write-Host '请使用项目维护者提供的账号登录系统。'
Write-Host ''
