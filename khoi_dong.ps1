# Khoi dong he thong ISO 9001 (Odoo) tren Windows. Chay trong PowerShell, tai thu muc odoo-qms:
#   powershell -ExecutionPolicy Bypass -File .\khoi_dong.ps1
# Chay lai nhieu lan van an toan: buoc nao da xong thi bo qua.
$ErrorActionPreference = 'Continue'
Set-Location -Path $PSScriptRoot

function Buoc($text) { Write-Host ""; Write-Host "==> $text" -ForegroundColor Cyan }
function Dung($text) { Write-Host ""; Write-Host "LOI: $text" -ForegroundColor Red; Read-Host "Nhan Enter de dong"; exit 1 }

# 1. Docker Desktop
Buoc "Kiem tra Docker Desktop"
docker info *> $null
if ($LASTEXITCODE -ne 0) {
    $exe = Join-Path $env:ProgramFiles 'Docker\Docker\Docker Desktop.exe'
    if (-not (Test-Path $exe)) { Dung "Chua cai Docker Desktop. Tai tai https://www.docker.com/products/docker-desktop/ roi chay lai script." }
    Write-Host "Dang mo Docker Desktop, cho toi da 3 phut..."
    Start-Process $exe
    $ok = $false
    for ($i = 0; $i -lt 90; $i++) {
        Start-Sleep -Seconds 2
        docker info *> $null
        if ($LASTEXITCODE -eq 0) { $ok = $true; break }
    }
    if (-not $ok) { Dung "Docker Desktop chua san sang. Mo Docker Desktop, cho chu 'Engine running' roi chay lai script." }
}
Write-Host "Docker da chay."

# 2. Tai module OCA dung commit da ghim (addons.lock)
Buoc "Tai module OCA"
New-Item -ItemType Directory -Force -Path 'addons\_src' | Out-Null
foreach ($line in Get-Content 'addons.lock') {
    $parts = $line.Trim() -split '\s+'
    if ($parts.Count -lt 2) { continue }
    $repo = $parts[0]; $sha = $parts[1]
    $dir = "addons\_src\$repo"
    if (-not (Test-Path "$dir\.git")) {
        git init -q $dir
        git -C $dir remote add origin "https://github.com/OCA/$repo.git"
    }
    git -C $dir fetch -q --depth 1 origin $sha
    if ($LASTEXITCODE -ne 0) { Dung "Khong tai duoc OCA/$repo. Kiem tra mang Internet." }
    git -C $dir checkout -q --force FETCH_HEAD
    Write-Host "OCA/$repo @ $($sha.Substring(0,10))"
}

# 3. Chep ban dich tieng Viet vao module OCA
Buoc "Chep ban dich tieng Viet"
$n = 0
foreach ($po in Get-ChildItem 'i18n_vi\*.po') {
    $m = $po.BaseName
    $dst = Get-ChildItem -Directory -Path 'addons\_src\*\*' | Where-Object { $_.Name -eq $m } | Select-Object -First 1
    if ($dst) {
        New-Item -ItemType Directory -Force -Path (Join-Path $dst.FullName 'i18n') | Out-Null
        Copy-Item $po.FullName (Join-Path $dst.FullName 'i18n\vi.po') -Force
        $n++
    }
}
Write-Host "Da chep ban dich cho $n module."

# 4. Co so du lieu va cai module
Buoc "Khoi dong co so du lieu"
docker compose up -d db
for ($i = 0; $i -lt 60; $i++) {
    docker compose exec -T db pg_isready -U odoo *> $null
    if ($LASTEXITCODE -eq 0) { break }
    Start-Sleep -Seconds 1
}

Buoc "Cai module va tieng Viet (lan dau mat vai phut)"
docker compose run --rm -T --entrypoint odoo odoo -c /etc/odoo/odoo.conf -d qms -i qms_nha_may --load-language=vi_VN --stop-after-init
if ($LASTEXITCODE -ne 0) { Dung "Cai module that bai. Chup man hinh phan loi phia tren gui Claude." }

# 5. May chu Odoo
Buoc "Khoi dong Odoo"
# Chon cong: giu cong cu neu Odoo ISO da chay, neu khong lay cong trong dau tien tu 8069
# (tranh trung voi Odoo khac dang chay tren may).
function CongDangDung($p) {
    $c = New-Object System.Net.Sockets.TcpClient
    try { $c.Connect('127.0.0.1', $p); $c.Close(); return $true } catch { return $false }
}
$port = $null
$cur = docker compose port odoo 8069 2>$null | Select-Object -First 1
if ($LASTEXITCODE -eq 0 -and $cur -match ':(\d+)\s*$') { $port = [int]$Matches[1] }
if (-not $port) {
    foreach ($p in 8069..8079) { if (-not (CongDangDung $p)) { $port = $p; break } }
}
if (-not $port) { Dung "Cac cong 8069-8079 deu dang bi dung." }
if ($port -ne 8069) { Write-Host "Cong 8069 dang co chuong trinh khac (vi du mot Odoo khac). He thong ISO dung cong $port." -ForegroundColor Yellow }
Set-Content -Path '.env' -Value "ODOO_PORT=$port" -Encoding Ascii
$env:ODOO_PORT = "$port"
docker compose up -d odoo
$url = "http://localhost:$port"
$ok = $false
for ($i = 0; $i -lt 90; $i++) {
    $mine = docker compose port odoo 8069 2>$null | Select-Object -First 1
    if ($LASTEXITCODE -eq 0 -and $mine -match ":$port\s*$") {
        try {
            $r = Invoke-WebRequest -Uri "$url/web/login" -UseBasicParsing -TimeoutSec 3
            if ($r.StatusCode -eq 200) { $ok = $true; break }
        } catch { }
    }
    Start-Sleep -Seconds 2
}
if (-not $ok) { Dung "Odoo chua len. Chay 'docker compose logs odoo' va gui Claude phan cuoi." }

# 6. Du lieu mau (chi nap mot lan)
Buoc "Nap du lieu nha may gia lap"
$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { $py = Get-Command py -ErrorAction SilentlyContinue }
if ($py) {
    # 127.0.0.1 thay vi localhost: tren Windows, localhost thu IPv6 truoc, moi ket noi cham them ~2 giay
    & $py.Source scripts\seed.py --url "http://127.0.0.1:$port"
} else {
    Write-Host "Khong thay Python, bo qua du lieu mau. He thong van dung duoc." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "XONG. Mo trinh duyet: $url" -ForegroundColor Green
Write-Host "Dang nhap: iso / demo  (quan tri: admin / admin)"
Start-Process "$url/odoo"
