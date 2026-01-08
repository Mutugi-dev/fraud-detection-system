@echo off
echo ==================================================
echo 🛡️ STARTING FRAUD DETECTION SYSTEM 🛡️
echo ==================================================

:: 1. Launch the Producer (The Fake Data)
:: "start" opens a new window. "cmd /k" keeps it open so you can see errors.
echo [1/3] Launching Transaction Producer...
start "1. PRODUCER (Generating Data)" cmd /k python producer.py

:: 2. Launch the Detector (The Brain)
echo [2/3] Launching Fraud Detector...
start "2. DETECTOR (Finding Fraud)" cmd /k python detector.py

:: 3. Launch the Dashboard (The UI)
echo [3/3] Launching Dashboard...
:: We wait 2 seconds to let the others start first
timeout /t 2 >nul
start "3. DASHBOARD (Visuals)" cmd /k streamlit run dashboard.py

echo ==================================================
echo ✅ SYSTEM IS LIVE. DO NOT CLOSE THE POP-UP WINDOWS.
echo ==================================================
pause