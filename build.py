"""
构建脚本:自动递增版本号并打包为单文件 EXE

用法:
    python build.py            # 递增版本号后打包
    python build.py --no-bump  # 保持当前版本号直接打包

版本号格式:X.Y.Z-dev.N,每次构建把 N 加一
若 version.py 中写的是不带 -dev 的正式版本(如 1.0.0),则构建时生成 1.0.0-dev.1
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VERSION_FILE = ROOT / "version.py"
APP_NAME = "IconGenerator"

# X.Y.Z-dev.N 格式
DEV_PATTERN = re.compile(r"^(?P<base>\d+\.\d+\.\d+)-dev\.(?P<build>\d+)$")
# 纯语义版本 X.Y.Z
RELEASE_PATTERN = re.compile(r"^\d+\.\d+\.\d+$")


def read_version():
    """从 version.py 读取当前版本号"""
    text = VERSION_FILE.read_text(encoding="utf-8")
    match = re.search(r'VERSION\s*=\s*"([^"]+)"', text)
    if not match:
        raise SystemExit("version.py 中未找到 VERSION 定义")
    return match.group(1)


def write_version(version):
    """把版本号写回 version.py"""
    VERSION_FILE.write_text(
        '"""版本号定义:构建脚本(build.py)会自动递增 -dev.N 后缀"""\n\n'
        f'VERSION = "{version}"\n',
        encoding="utf-8",
    )


def bump(version):
    """递增构建号:1.0.0-dev.1 -> 1.0.0-dev.2;正式版本则追加 -dev.1"""
    match = DEV_PATTERN.match(version)
    if match:
        return f"{match.group('base')}-dev.{int(match.group('build')) + 1}"
    if RELEASE_PATTERN.match(version):
        return f"{version}-dev.1"
    raise SystemExit(f"无法识别的版本号格式:{version}")


def build(version):
    """调用 PyInstaller 打包,并把产物重命名为带版本号的文件名"""
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm", "--onefile", "--windowed",
        "--icon", "ICO.ico", "--name", APP_NAME,
        str(ROOT / "main.py"),
    ]
    subprocess.run(cmd, cwd=ROOT, check=True)

    # PyInstaller 固定输出 IconGenerator.exe,构建后按版本号重命名
    built = ROOT / "dist" / f"{APP_NAME}.exe"
    target = ROOT / "dist" / f"{APP_NAME}-v{version}.exe"
    built.replace(target)
    return target


def main():
    version = read_version()
    if "--no-bump" in sys.argv:
        print(f"保持版本号 v{version}")
    else:
        version = bump(version)
        write_version(version)
        print(f"版本号已更新为 v{version}")

    exe = build(version)
    print(f"打包完成:{exe}")


if __name__ == "__main__":
    main()
