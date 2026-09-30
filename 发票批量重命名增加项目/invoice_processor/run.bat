@echo off
echo 数电发票PDF处理工具
echo =====================
echo 1. 运行程序
echo 2. 打包为EXE
echo 3. 退出
echo.

choice /c 123 /m "请选择操作"

if errorlevel 3 goto :exit
if errorlevel 2 goto :build
if errorlevel 1 goto :run

:run
echo 正在运行程序...
python main.py
goto :exit

:build
echo 正在打包程序为EXE...
pyinstaller --onefile --windowed main.py
echo 打包完成，EXE文件位于dist目录中
pause
goto :exit

:exit
echo 程序结束