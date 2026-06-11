import subprocess, sys, os
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

def build():
    print("🔄 开始打包天气查询系统...")
    try:
        import customtkinter, requests
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("请先运行: pip install -r requirements.txt")
        sys.exit(1)
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name", "WeatherApp", "--onedir", "--windowed",
        "--add-data", f"weather_core.py{os.pathsep}.",
        "--add-data", f"weather_icons.py{os.pathsep}.",
        "--add-data", f"config.py{os.pathsep}.",
        "--hidden-import", "requests", "--hidden-import", "customtkinter",
        "--hidden-import", "PIL", "--hidden-import", "PIL._tkinter_finder",
        "--clean", "--noconfirm",
        os.path.join(PROJECT_ROOT, "main.py"),
    ]
    result = subprocess.run(cmd, cwd=PROJECT_ROOT)
    if result.returncode == 0:
        print("\n✅ 打包成功！")
        print(f"   输出目录: {os.path.join(PROJECT_ROOT, 'dist', 'WeatherApp')}")
        print(f"   运行: dist\\WeatherApp\\WeatherApp.exe")
    else:
        print(f"\n❌ 打包失败 (exit code: {result.returncode})")
        sys.exit(1)

if __name__ == "__main__":
    build()
