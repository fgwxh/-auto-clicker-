@echo off
setlocal enabledelayedexpansion

:: 设置颜色
echo.
echo [92m=========================================[0m
echo [92m      智能自动点击器打包脚本           [0m
echo [92m=========================================[0m
echo.

:: 检查Python是否安装
python --version > nul 2>&1
if %errorlevel% neq 0 (
    echo [91m错误：未找到Python环境！[0m
    echo 请先安装Python 3.6或更高版本
    pause
    exit /b 1
)

:: 创建assets文件夹（如果不存在）
if not exist "assets" (
    echo [93m警告：未找到assets文件夹，正在创建...[0m
    mkdir assets
)

:: 检查是否有图标文件
if not exist "assets\icon.ico" (
    echo [93m警告：未找到icon.ico文件，将使用默认图标[0m
    set "ICON_PARAM="
) else (
    set "ICON_PARAM=--icon=assets\icon.ico"
)

:: 检查SVG图标文件
if exist "assets\icon.svg" (
    echo [92m检测到SVG图标文件，将在打包时包含[0m
) else (
    echo [93m未检测到SVG图标文件[0m
)

:: 安装依赖包
echo [92m正在安装依赖包...[0m
pip install --upgrade pip
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [91m错误：依赖包安装失败！[0m
    echo 尝试单独安装关键依赖...
    pip install pyautogui Pillow pywin32
    if %errorlevel% neq 0 (
        echo [91m错误：关键依赖安装失败，请手动安装！[0m
        pause
        exit /b 1
    )
)

:: 打包应用程序
echo [92m正在打包应用程序...[0m
echo 使用参数：--onefile --windowed !ICON_PARAM! --name="自动点击器" dianjiqi.py

:: 设置--add-data参数，确保assets文件夹和配置文件被正确包含
set "ADD_DATA_PARAM="
if exist "assets" (
    set "ADD_DATA_PARAM=--add-data assets;assets"
)

:: 添加版本信息和清单设置以减少安全警告
set "VERSION_INFO=--version-file=version_info.txt"
set "MANIFEST_PARAM=--manifest=app.manifest"

:: 检查版本信息文件是否存在
if not exist "version_info.txt" (
    echo [93m未找到version_info.txt文件，将跳过版本信息设置[0m
    set "VERSION_INFO="
)

:: 检查清单文件是否存在
if not exist "app.manifest" (
    echo [93m未找到app.manifest文件，将跳过清单设置[0m
    set "MANIFEST_PARAM="
)

pyinstaller --onefile --windowed !ICON_PARAM! !ADD_DATA_PARAM! !VERSION_INFO! !MANIFEST_PARAM! --name="自动点击器" dianjiqi.py

if %errorlevel% equ 0 (
    echo.    
echo [92m=========================================[0m
echo [92m      打包完成！                        [0m
echo [92m=========================================[0m
echo 可执行文件位于：[93mdist\自动点击器.exe[0m
echo.    
echo 提示：
    echo 1. 如果杀毒软件拦截，请添加信任
    echo 2. 首次运行可能需要管理员权限
    echo 3. 程序支持Windows 10/11系统
    echo.    
) else (
    echo.    
echo [91m=========================================[0m
echo [91m      打包失败！                        [0m
echo [91m=========================================[0m
echo 请检查错误信息并尝试以下解决方案：
    echo 1. 更新PyInstaller: pip install --upgrade pyinstaller
    echo 2. 确保所有依赖已正确安装
    echo 3. 关闭杀毒软件后重试
    echo.
)

pause
