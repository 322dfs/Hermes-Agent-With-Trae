Write-Host "Starting Hermes Agent and executing task..." -ForegroundColor Green
Write-Host "===============================" -ForegroundColor Green

# Start Hermes Agent and automatically execute task
"/task" | python main.py

# Wait for user input
Write-Host "===============================" -ForegroundColor Green
Write-Host "Task execution completed!" -ForegroundColor Green
Write-Host "Press any key to exit..." -ForegroundColor Green
$null = $Host.UI.RawUI.ReadKey('NoEcho,IncludeKeyDown')
