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
set "STAMP="
for /f "delims=" %%T in ('powershell -NoProfile -Command "Get-Date -Format yyyy-MM-dd_HH-mm-ss"') do set "STAMP=%%T"
if not defined STAMP (
    echo ERROR: Could not determine the current date and time.
    goto :failed
)
set "REPORT=reports\run-%STAMP%"
if exist "%REPORT%" (
    echo ERROR: Report directory already exists. Nothing was overwritten.
    goto :failed
)
call allure generate "allure-results" --single-file -o "%REPORT%"
if errorlevel 1 goto :failed
if not exist "%REPORT%\index.html" (
    echo ERROR: Report index.html was not generated.
    goto :failed
)
echo Report saved: "%CD%\%REPORT%\index.html"
start "" "%CD%\%REPORT%\index.html"
popd
exit /b 0

:failed
echo Report generation failed.
popd
pause
exit /b 1
