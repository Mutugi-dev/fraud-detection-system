@echo off
echo 🛑 STOPPING ALL PYTHON SYSTEMS...

:: The /F flag forces the close
:: The /IM flag targets the "Image Name" (python.exe)
taskkill /IM python.exe /F

echo.
echo ✅ All Python processes have been terminated.
pause