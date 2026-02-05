@echo off
REM Development setup script for Windows

echo Setting up AI Storybook development environment...

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Create .env file if it doesn't exist
if not exist .env (
    echo Creating .env file from template...
    copy .env.example .env
    echo WARNING: Please edit .env and add your GEMINI_API_KEY
)

REM Create necessary directories
echo Creating directories...
if not exist storage\pdfs mkdir storage\pdfs
if not exist storage\temp mkdir storage\temp
if not exist logs mkdir logs

echo.
echo Setup complete!
echo.
echo Next steps:
echo 1. Edit .env and add your GEMINI_API_KEY
echo 2. Run: venv\Scripts\activate
echo 3. Run: python -m uvicorn app.main:app --reload
echo 4. Visit: http://localhost:8000/docs

pause
