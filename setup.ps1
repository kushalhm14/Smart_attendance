# Smart Attendance System - Setup Script for Windows
# Run this script to set up the project

Write-Host "================================" -ForegroundColor Cyan
Write-Host "Smart Attendance System - Setup" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Check Python version
Write-Host "Checking Python version..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Python not found. Please install Python 3.10 or higher." -ForegroundColor Red
    exit 1
}
Write-Host "✓ $pythonVersion" -ForegroundColor Green
Write-Host ""

# Create virtual environment if it doesn't exist
if (-not (Test-Path "venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Failed to create virtual environment" -ForegroundColor Red
        exit 1
    }
    Write-Host "✓ Virtual environment created" -ForegroundColor Green
} else {
    Write-Host "✓ Virtual environment already exists" -ForegroundColor Green
}
Write-Host ""

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"
Write-Host "✓ Virtual environment activated" -ForegroundColor Green
Write-Host ""

# Install dependencies
Write-Host "Installing dependencies..." -ForegroundColor Yellow
Write-Host "(This may take a few minutes...)" -ForegroundColor Gray
pip install --upgrade pip
pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to install dependencies" -ForegroundColor Red
    exit 1
}
Write-Host "✓ Dependencies installed" -ForegroundColor Green
Write-Host ""

# Create .env file if it doesn't exist
if (-not (Test-Path ".env")) {
    Write-Host "Creating .env file..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    
    # Generate secure keys
    $secretKey = -join ((48..57) + (65..90) + (97..122) | Get-Random -Count 64 | ForEach-Object {[char]$_})
    $encryptionKey = -join ((48..57) + (97..102) | Get-Random -Count 64 | ForEach-Object {[char]$_})
    $salt = -join ((48..57) + (65..90) + (97..122) | Get-Random -Count 32 | ForEach-Object {[char]$_})
    
    # Update .env with generated keys
    (Get-Content ".env") -replace 'SECRET_KEY=.*', "SECRET_KEY=$secretKey" | Set-Content ".env"
    (Get-Content ".env") -replace 'ENCRYPTION_KEY=.*', "ENCRYPTION_KEY=$encryptionKey" | Set-Content ".env"
    (Get-Content ".env") -replace 'SALT=.*', "SALT=$salt" | Set-Content ".env"
    
    Write-Host "✓ .env file created with secure keys" -ForegroundColor Green
} else {
    Write-Host "✓ .env file already exists" -ForegroundColor Green
}
Write-Host ""

# Initialize database
Write-Host "Initializing database..." -ForegroundColor Yellow
python scripts/init_db.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "WARNING: Database initialization had issues" -ForegroundColor Yellow
} else {
    Write-Host "✓ Database initialized" -ForegroundColor Green
}
Write-Host ""

# Success message
Write-Host "================================" -ForegroundColor Green
Write-Host "✓ Setup completed successfully!" -ForegroundColor Green
Write-Host "================================" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. Review and update .env file if needed" -ForegroundColor White
Write-Host "2. Run the application: python main.py" -ForegroundColor White
Write-Host "3. Default login - Username: admin, Password: Admin@123" -ForegroundColor White
Write-Host "4. Change the default password immediately!" -ForegroundColor Yellow
Write-Host ""
Write-Host "For help, see README.md" -ForegroundColor Gray
Write-Host ""
