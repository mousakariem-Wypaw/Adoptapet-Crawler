@echo off
echo Starting AdoptAPet Crawler...

:: Backend
echo Starting Backend...
cd backend
if not exist venv (
    python -m venv venv
)
call venv\Scripts\activate
pip install -r requirements.txt -q
start "Backend" uvicorn main:app --reload --port 8000
cd ..

timeout /t 3

:: Frontend
echo Starting Frontend...
cd frontend
call npm install -q
start "Frontend" npm run dev
cd ..

echo.
echo All services started!
echo    Frontend: http://localhost:3000
echo    Backend:  http://localhost:8000
echo    API Docs: http://localhost:8000/docs
pause
