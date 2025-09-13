@echo off
echo ====================================
echo SAI Sports Talent Assessment MVP
echo ====================================
echo.

echo Installing Python dependencies...
cd backend
pip install -r requirements.txt
echo.

echo Starting Backend Server...
start cmd /k "cd backend && python app.py"
timeout /t 3 >nul

echo Opening Admin Dashboard...
start "" "admin-dashboard\index.html"

echo Opening Mobile App (Web Version)...
start "" "mobile-app\index.html"

echo.
echo ====================================
echo MVP is now running!
echo ====================================
echo.
echo Backend API: http://localhost:5000
echo Admin Dashboard: Open in browser
echo Mobile App: Open in browser (best viewed in mobile view)
echo.
echo Press any key to stop all services...
pause >nul

echo Stopping services...
taskkill /f /im python.exe >nul 2>&1
echo Done!