# Complete System Startup Script
# Starts: Backend API, React Professor Dashboard, Student Tracker

Write-Host "Starting Complete Attendance System..." -ForegroundColor Cyan
Write-Host ""

# Kill any existing processes on our ports
Write-Host "Cleaning up existing processes..." -ForegroundColor Yellow
Get-Process -Name python -ErrorAction SilentlyContinue | Where-Object {
    $_.Id -in (Get-NetTCPConnection -LocalPort 8000,3000 -ErrorAction SilentlyContinue).OwningProcess
} | Stop-Process -Force -ErrorAction SilentlyContinue

Get-Process -Name node -ErrorAction SilentlyContinue | Where-Object {
    $_.Id -in (Get-NetTCPConnection -LocalPort 8081 -ErrorAction SilentlyContinue).OwningProcess
} | Stop-Process -Force -ErrorAction SilentlyContinue

Start-Sleep -Seconds 2

# Start Backend API (Port 8000)
Write-Host "Starting Backend API on http://localhost:8000..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot'; python -m uvicorn api.main:app --reload --port 8000"

Start-Sleep -Seconds 5

# Start Student Tracker (Port 3000)
Write-Host "Starting Student Attendance Tracker on http://localhost:3000..." -ForegroundColor Blue
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot'; python run_tracker.py"

Start-Sleep -Seconds 2

# Start React Professor Dashboard (Port 8081)
Write-Host "Starting Professor Dashboard on http://localhost:8081..." -ForegroundColor Magenta
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\smart-attend-main'; npm run dev"

Start-Sleep -Seconds 3

Write-Host ""
Write-Host "All services started successfully!" -ForegroundColor Green
Write-Host ""
Write-Host "Service URLs:" -ForegroundColor Cyan
Write-Host "   Backend API:          http://localhost:8000" -ForegroundColor White
Write-Host "   API Documentation:    http://localhost:8000/api/docs" -ForegroundColor White
Write-Host "   Student Tracker:      http://localhost:3000/student-tracker.html" -ForegroundColor Yellow
Write-Host "   Professor Dashboard:  http://localhost:8081" -ForegroundColor Yellow
Write-Host ""
Write-Host "Login Credentials:" -ForegroundColor Cyan
Write-Host "   Admin:      admin@attendance.system / Admin123" -ForegroundColor White
Write-Host "   Professor:  professor@university.edu / Prof123" -ForegroundColor White
Write-Host ""
Write-Host "Usage Flow:" -ForegroundColor Cyan
Write-Host "   1. Login to Professor Dashboard (http://localhost:8081)" -ForegroundColor White
Write-Host "   2. Add students with photos" -ForegroundColor White
Write-Host "   3. Create a class session" -ForegroundColor White
Write-Host "   4. Students use tracker (http://localhost:3000/student-tracker.html)" -ForegroundColor White
Write-Host "   5. View attendance in Dashboard" -ForegroundColor White
Write-Host ""
Write-Host "Press any key to close this window (services will keep running)..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
