@echo off
REM =========================================
REM AI Travel Agent - Startup Script (Windows)
REM Launches both frontend and backend
REM =========================================

title AI Travel Agent

echo.
echo ================================================================
echo           AI Travel Agent - Starting Services
echo ================================================================
echo   Backend:  http://localhost:8000
echo   Frontend: http://localhost:8080
echo   API Docs: http://localhost:8000/docs
echo ================================================================
echo.

REM Check if backend venv exists
if not exist "backend\venv" (
    echo [WARNING] Backend virtual environment not found. Creating...
    cd backend
    python -m venv venv
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
    cd ..
)

REM Check if frontend node_modules exists
if not exist "frontend\node_modules" (
    echo [WARNING] Frontend dependencies not found. Installing...
    cd frontend
    call npm install
    cd ..
)

echo [INFO] Starting Backend Server...
start "Backend Server" cmd /k "cd backend && venv\Scripts\activate && uvicorn api.app:app --host 0.0.0.0 --port 8000 --reload"

REM Wait for backend to start
timeout /t 5 /nobreak > nul

echo [INFO] Starting Frontend Server...
start "Frontend Server" cmd /k "cd frontend && npm run dev"

echo.
echo ================================================================
echo                   All Services Starting!
echo ================================================================
echo.
echo   Frontend:  http://localhost:8080
echo   Backend:   http://localhost:8000
echo   API Docs:  http://localhost:8000/docs
echo.
echo   Close the terminal windows to stop the services.
echo ================================================================
echo.

pause
