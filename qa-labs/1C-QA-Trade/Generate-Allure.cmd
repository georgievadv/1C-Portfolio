@echo off
setlocal
pushd "%~dp0" || exit /b 1
where allure >nul 2>&1
if errorlevel 1 (
    echo ERROR: Allure CLI was not found in PATH.
    goto :failed
)
dir /b /a-d "allure-results\*-result.json" >nul 2>&1
if errorlevel 1 (
    echo ERROR: No test results found. Run a test in Vanessa Automation first.
    goto :failed
)
rem Preserve environment metadata written by the test runner.
if not exist "allure-results\environment.properties" (
    if exist "settings\environment.local.properties" (
        copy /y "settings\environment.local.properties" "allure-results\environment.properties" >nul
        if errorlevel 1 goto :failed
    ) else (
        echo NOTE: No local environment metadata configured.
    )
)
if not exist ".allure-history\" mkdir ".allure-history"
if not exist ".allure-history\" goto :failed
powershell -NoProfile -Command "$ErrorActionPreference='Stop'; $files=Get-ChildItem -LiteralPath 'allure-results' -Filter '*-result.json' -File; foreach ($f in ($files | Sort-Object Name)) { $f.Name + ' ' + (Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash }" > ".allure-history\current-fingerprint.txt"
if errorlevel 1 goto :failed
set "PREVIOUS="
if exist ".allure-history\last-report.txt" set /p "PREVIOUS="<".allure-history\last-report.txt"
if not defined PREVIOUS goto :generate
if not exist "%PREVIOUS%\run-fingerprint.txt" goto :missinghistory
if not exist "%PREVIOUS%\history\history.json" goto :missinghistory
if not exist "%PREVIOUS%\index.html" goto :missinghistory
fc /b ".allure-history\current-fingerprint.txt" "%PREVIOUS%\run-fingerprint.txt" >nul
if not errorlevel 1 goto :already
xcopy "%PREVIOUS%\history\*" "allure-results\history\" /E /I /Y /Q >nul
if errorlevel 1 goto :failed

:generate
set "STAMP="
for /f "delims=" %%T in ('powershell -NoProfile -Command "Get-Date -Format yyyy-MM-dd_HH-mm-ss"') do set "STAMP=%%T"
if not defined STAMP goto :failed
set "REPORT=reports\run-%STAMP%"
if exist "%REPORT%" (
    echo ERROR: Report directory already exists. Nothing was overwritten.
    goto :failed
)
if not exist "allure-results\executor.json" (
    powershell -NoProfile -Command "$ErrorActionPreference='Stop'; @{name='Local Vanessa Automation'; buildOrder=[DateTimeOffset]::UtcNow.ToUnixTimeSeconds(); reportName='Local run %STAMP%'} | ConvertTo-Json | Set-Content -LiteralPath 'allure-results\executor.json' -Encoding ASCII"
    if errorlevel 1 goto :failed
)
call allure generate "allure-results" --single-file -o "%REPORT%"
if errorlevel 1 goto :failed
if not exist "%REPORT%\index.html" goto :failed
if not exist "%REPORT%\history\history.json" (
    echo ERROR: Report history was not generated.
    goto :failed
)
copy /y ".allure-history\current-fingerprint.txt" "%REPORT%\run-fingerprint.txt" >nul
if errorlevel 1 goto :failed
> ".allure-history\last-report.txt" echo %REPORT%
if errorlevel 1 goto :failed
echo Report saved: "%CD%\%REPORT%\index.html"
start "" "%CD%\%REPORT%\index.html"
popd
exit /b 0

:already
echo This test run is already archived: "%PREVIOUS%"
start "" "%CD%\%PREVIOUS%\index.html"
popd
exit /b 0

:missinghistory
echo ERROR: Previous local report or history is missing.
echo Restore it, or move .allure-history\last-report.txt aside to start a new history.
goto :failed

:failed
echo Report generation failed.
popd
pause
exit /b 1
