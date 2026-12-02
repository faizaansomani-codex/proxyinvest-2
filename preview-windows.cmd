@echo off
setlocal
cd /d "%~dp0"
set "OPENBLAS_NUM_THREADS=2"
set "PROXYINVEST_DATA=%CD%\data"
set "PROXYINVEST_HOST=127.0.0.1"
set "PROXYINVEST_PORT=8000"
set "PROXYINVEST_OPEN_BROWSER=1"
set "PYTHON=.venv\Scripts\python.exe"

if not exist "%PYTHON%" (
    py -m venv .venv || goto failed
)

if exist "data\China.json" goto weekly
echo C: Prepare the China research preview ^(about 1 GB of data^)
echo B: Open the shorter Brazil preview
choice /C CB /M "Choose a preview"
if errorlevel 255 goto failed
if errorlevel 2 goto brazil
if not errorlevel 1 exit /b 1

"%PYTHON%" -m pip install -r requirements.txt duckdb || goto failed
if not exist "data\archive" mkdir "data\archive"
if not exist "data\archive\ashare_pit.duckdb" (
    curl.exe --fail --location --retry 2 --output "data\archive\download.tmp" "https://github.com/noblechang/a-share-data/releases/download/FREE_DATA_v0/ashare_pit.duckdb" || goto failed
    move /y "data\archive\download.tmp" "data\archive\ashare_pit.duckdb" >nul || goto failed
)
"%PYTHON%" china_archive.py "data\archive\ashare_pit.duckdb" "data\archive" --as-of 2026-09-24 --sha256 95601e2f1f5b62595a80e735a52da3a64c7446ebe7f8c984e3394b96f90e4778 || goto failed
"%PYTHON%" feeds.py China --backfill "data\archive\china.csv" --calendar "data\archive\china-sessions.csv" --quality-exclusions "data\archive\china-quality-exclusions.csv" --source "FREE_DATA_v0 BaoStock research archive" --as-of 2026-09-24 --research --universe "Shanghai and Shenzhen A-share listings in the archive" || goto failed
:weekly
"%PYTHON%" -c "import numpy, scipy" >nul 2>&1 || "%PYTHON%" -m pip install -r requirements.txt || goto failed
if not exist "data\China-weekly.json" (
    echo Preparing the weekly currency and equity targets...
    "%PYTHON%" prepare_weekly.py || echo Weekly history could not be downloaded. The daily preview is still available.
)
goto serve

:brazil
"%PYTHON%" -m pip install -r requirements.txt tzdata || goto failed
if not exist "data\Brazil.json" (
    "%PYTHON%" feeds.py Brazil --preview || goto failed
)

:serve
echo Keep this window open while you use ProxyInvest.
"%PYTHON%" server.py
if errorlevel 1 goto failed
exit /b 0

:failed
echo ProxyInvest could not start. See the error above. Python 3.11 or later is recommended.
pause
exit /b 1
