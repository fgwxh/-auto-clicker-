import sys

def test_compatibility():
    """测试系统兼容性 - 移除subprocess调用，避免被杀毒软件误报"""
    print("=== 自动点击器兼容性测试 ===")
    print("此脚本将检查系统环境和依赖项")
    
    try:
        # 检查Python版本
        print(f"Python版本: {sys.version}")
        
        # 检查主要依赖项
        required_modules = [
            "tkinter", 
            "pyautogui",
            "ctypes"
        ]
        
        print("\n检查核心依赖项:")
        for module in required_modules:
            try:
                __import__(module)
                print(f"✅ {module} - 已安装")
            except ImportError:
                print(f"❌ {module} - 未安装")
                print(f"   请运行: pip install {module}")
        
        # 检查可选依赖项
        optional_modules = ["keyboard", "pywin32"]
        print("\n检查可选依赖项:")
        for module in optional_modules:
            try:
                __import__(module)
                print(f"✅ {module} - 已安装")
            except ImportError:
                print(f"⚠️ {module} - 未安装 (部分功能可能受限)")
                print(f"   可选安装: pip install {module}")
        
        print("\n兼容性测试完成")
        print("\n要启动自动点击器，请手动运行:")
        print(f"   {sys.executable} main.py")
        
        return True
        
    except Exception as e:
        print(f"❌ 兼容性测试失败: {str(e)}")
        return False

def main():
    """主测试函数 - 简化版"""
    # 运行兼容性测试
    test_compatibility()
    
    print("\n测试提示:")
    print("1. 请确保所有必要依赖项已安装")
    print("2. 手动启动主程序进行功能测试")
    print("3. 测试主要功能: 设置点击位置、调整间隔、启动/停止点击")
    print("\n感谢使用自动点击器！")

if __name__ == "__main__":
    main()
