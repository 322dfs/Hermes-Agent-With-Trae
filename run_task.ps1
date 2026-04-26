Write-Host "启动 Hermes Agent 并执行任务..." -ForegroundColor Green
Write-Host "===============================" -ForegroundColor Green

# 启动Hermes Agent并自动执行任务
"/task" | python main.py

# 等待用户按键
Write-Host "===============================" -ForegroundColor Green
Write-Host "任务执行完成！" -ForegroundColor Green
Write-Host "按任意键退出..." -ForegroundColor Green
$null = $Host.UI.RawUI.ReadKey('NoEcho,IncludeKeyDown')
