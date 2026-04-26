@echo off

setlocal

echo 启动 Hermes Agent 并执行任务...
echo ===============================

:: 启动Hermes Agent并自动执行任务
echo /task | python main.py

:: 等待用户按键
echo ===============================
echo 任务执行完成！
echo 按任意键退出...
pause > nul

endlocal