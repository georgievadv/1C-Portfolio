@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

set "ROOT=%~dp0"
set "ONEC=C:\1C\8.3.27.2342\bin\1cv8c.exe"
set "BASE=%USERPROFILE%\Documents\1C\DemoQA"
set "VA=C:\VANESSA\vanessa-automation\vanessa-automation.epf"
set "PARAMS=%ROOT%settings\VAParams.json"

if not exist "%ONEC%" goto error
if not exist "%BASE%\1Cv8.1CD" goto error
if not exist "%VA%" goto error
if not exist "%PARAMS%" goto error
if not exist "%ROOT%Generate-Allure.cmd" goto error
rem Clean previous test results
echo Cleaning previous Allure results...

if exist "%ROOT%allure-results" (
    rmdir /s /q "%ROOT%allure-results"
    if errorlevel 1 goto error
)

mkdir "%ROOT%allure-results"
if errorlevel 1 goto error
echo [1/2] Running Vanessa Automation...

start "" /wait "%ONEC%" ENTERPRISE ^
 /F "%BASE%" ^
 /N "Администратор" ^
 /TestManager ^
 /Execute "%VA%" ^
/C"StartFeaturePlayer;ShowMainForm;DisableFeatureLoadOnOpenForm;VAParams=%PARAMS%;КаталогФич=%ROOT%features\ui\Counterparties;ЗавершитьРаботуСистемы"
set "TEST_EXIT=%ERRORLEVEL%"

echo [2/2] Generating Allure report...

call "%ROOT%Generate-Allure.cmd"

echo Vanessa exit code: %TEST_EXIT%
pause
exit /b %TEST_EXIT%

:error
echo ERROR: Check configuration paths.
pause
exit /b 1