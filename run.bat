@echo off
echo ===========================================
echo AIoT智能运维系统启动脚本
echo ===========================================
echo.

echo 检查Python环境...
python --version
if errorlevel 1 (
    echo 错误: 未找到Python，请确保Python已安装并添加到PATH
    pause
    exit /b 1
)

echo.
echo 检查依赖包...
pip show flask > nul 2>&1
if errorlevel 1 (
    echo 安装依赖包...
    pip install -r requirements.txt
)

echo.
echo 启动系统...
echo ===========================================
echo 访问地址: http://localhost:5000
echo 按 Ctrl+C 停止系统
echo ===========================================
echo.

python app.py

pause