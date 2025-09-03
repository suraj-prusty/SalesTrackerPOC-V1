# run.ps1
param(
    [string]$VenvName = "venv",
    [string]$AppFile = "app.py"
)

Write-Host "🔍 Checking virtual environment..."

# Create venv if not present
if (-Not (Test-Path $VenvName)) {
    Write-Host "📦 Creating virtual environment: $VenvName"
    python -m venv $VenvName
}

# Activate venv
Write-Host "⚡ Activating virtual environment..."
& "$VenvName\Scripts\Activate.ps1"

# Upgrade pip
Write-Host "⬆️ Upgrading pip..."
pip install --upgrade pip

# Install requirements
if (Test-Path "requirements.txt") {
    Write-Host "📥 Installing requirements..."
    pip install -r .\requirements.txt
} else {
    Write-Host "⚠️ requirements.txt not found, skipping..."
}

# Run Streamlit app
Write-Host "🚀 Starting Streamlit app: $AppFile"
streamlit run $AppFile
