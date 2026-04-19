#!/usr/bin/env python3
"""
LEAN 环境自检脚本
检查：LEAN CLI、Docker、QC 凭证、Data Folder、Python 环境

使用方法: python3 check_env.py
退出码: 0 = 全部通过，1 = 存在问题
"""

import os
import sys
import subprocess
import json
from pathlib import Path
from datetime import datetime


def check_command(cmd, name):
    """
    检查命令是否可用

    Args:
        cmd: 命令名（如 'lean', 'docker'）
        name: 显示名称

    Returns:
        (bool) 命令是否可用
    """
    try:
        result = subprocess.run(
            [cmd, "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            version = result.stdout.strip().split('\n')[0]
            print(f"✓ {name}: {version}")
            return True
        else:
            print(f"⚠ {name}: 安装但版本检查失败")
            return False
    except FileNotFoundError:
        print(f"✗ {name}: 未找到（未安装）")
        return False
    except Exception as e:
        print(f"✗ {name}: 检查失败 - {e}")
        return False


def check_docker():
    """检查 Docker 是否已安装且运行"""
    try:
        result = subprocess.run(
            ["docker", "ps"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            print("✓ Docker: 已安装且正在运行")
            return True
        else:
            print("⚠ Docker: 已安装但未运行（请启动 Docker Desktop）")
            return False
    except FileNotFoundError:
        print("✗ Docker: 未安装")
        return False
    except Exception as e:
        print(f"✗ Docker: 检查失败 - {e}")
        return False


def check_qc_credentials():
    """检查 QuantConnect 凭证是否已配置"""
    cred_paths = [
        Path.home() / ".lean" / "credentials",
        Path.home() / ".lean" / "api_token"
    ]

    for cred_path in cred_paths:
        if cred_path.exists() and cred_path.stat().st_size > 0:
            print(f"✓ QC 凭证: 已配置 ({cred_path})")
            return True

    print("✗ QC 凭证: 未配置（运行 'lean login' 获取）")
    return False


def check_data_folder():
    """
    检查数据文件夹是否存在且可读写

    环境变量优先级：
    1. LEAN_DATA_FOLDER（如果设置）
    2. ~/Data（默认路径）
    """
    # 检查环境变量
    data_dir = os.getenv("LEAN_DATA_FOLDER")

    if not data_dir:
        # 尝试默认位置
        data_dir = str(Path.home() / "Data")

    data_path = Path(data_dir)

    if data_path.exists():
        # 检查子文件夹
        subdirs = ["equity", "crypto", "forex"]
        existing = [d for d in subdirs if (data_path / d).exists()]

        print(f"✓ Data Folder: {data_path}")
        if existing:
            print(f"  └─ 已包含: {', '.join(existing)}")
        else:
            print(f"  └─ 文件夹为空（需要下载数据或用 create_tiny_sample.py 生成）")

        # 检查权限
        if os.access(data_path, os.W_OK):
            print(f"  └─ 权限: 可读写 ✓")
            return True
        else:
            print(f"  └─ 权限: 只读 ⚠（可能无法保存数据）")
            return False
    else:
        print(f"✗ Data Folder: 不存在")
        print(f"  └─ 请创建: mkdir -p {data_path}")
        return False


def check_python():
    """检查 Python 版本和关键依赖库"""
    try:
        version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        print(f"✓ Python: {version}")

        # 检查关键库
        required_libs = ["pandas", "numpy", "scipy"]
        missing = []

        for lib in required_libs:
            try:
                __import__(lib)
            except ImportError:
                missing.append(lib)

        if missing:
            print(f"  └─ 缺失库: {', '.join(missing)}")
            print(f"     修复: pip install -r requirements.txt")
            return False
        else:
            print(f"  └─ 关键库: 完整 ✓")
            return True
    except Exception as e:
        print(f"✗ Python: 检查失败 - {e}")
        return False


def check_disk_space():
    """检查磁盘空闲空间"""
    import shutil
    try:
        # 获取根文件夹的磁盘使用情况
        stat = shutil.disk_usage("/")
        free_gb = stat.free / (1024**3)

        if free_gb >= 20:
            print(f"✓ 磁盘空间: {free_gb:.1f} GB 可用")
            return True
        else:
            print(f"⚠ 磁盘空间: 仅 {free_gb:.1f} GB（推荐 ≥20 GB）")
            return False
    except Exception as e:
        print(f"✗ 磁盘空间: 检查失败 - {e}")
        return False


def check_internet():
    """检查与 QuantConnect 的网络连接"""
    try:
        import socket
        socket.create_connection(("quantconnect.com", 443), timeout=3)
        print("✓ 互联网: 可连接 QuantConnect")
        return True
    except:
        print("✗ 互联网: 无法连接 QuantConnect（检查网络/防火墙）")
        return False


def print_header(title):
    """打印格式化的标题"""
    print()
    print("=" * 70)
    print(title)
    print("=" * 70)


def print_installation_hint():
    """
    当某项检查失败时，打印安装提示
    """
    print()
    print("=" * 70)
    print("安装与配置提示")
    print("=" * 70)
    print()
    print("LEAN CLI 未安装：")
    print("  • macOS: brew tap quantconnect/lean && brew install lean")
    print("  • Linux: sudo add-apt-repository ppa:quantconnect/lean && sudo apt install lean")
    print("  • Windows: choco install lean")
    print()
    print("Docker 未安装：")
    print("  • 访问 https://docs.docker.com/desktop/install/")
    print("  • 选择对应操作系统下载并安装")
    print()
    print("QC 凭证未配置：")
    print("  • 访问 https://www.quantconnect.com 创建账号")
    print("  • 运行: lean login")
    print("  • 按提示输入邮箱和密码")
    print()
    print("数据文件夹不存在：")
    print("  • mkdir -p ~/Data/equity ~/Data/crypto")
    print("  • export LEAN_DATA_FOLDER=~/Data")
    print()
    print("Python 依赖缺失：")
    print("  • pip install -r requirements.txt")
    print()


def main():
    """主函数：执行所有检查并生成报告"""
    print_header("LEAN 环境自检工具")
    print(f"检查时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    # 执行所有检查
    checks = {
        "lean": ("LEAN CLI", check_command("lean", "LEAN CLI")),
        "docker_cmd": ("Docker 安装", check_command("docker", "Docker")),
        "docker_run": ("Docker 运行状态", check_docker()),
        "qc_cred": ("QC 凭证", check_qc_credentials()),
        "data": ("Data Folder", check_data_folder()),
        "python": ("Python 环境", check_python()),
        "internet": ("互联网连接", check_internet()),
        "disk": ("磁盘空间", check_disk_space())
    }

    print_header("检查结果统计")

    passed = sum(1 for _, (_, result) in checks.items() if result)
    total = len(checks)

    for key, (name, result) in checks.items():
        status = "✓" if result else "✗"
        print(f"{status} {name}")

    print()
    print(f"总计: {passed}/{total} 项通过")
    print()

    # 根据结果输出建议
    if passed == total:
        print("=" * 70)
        print("✓ 环境就绪！可以开始 LEAN 开发。")
        print("=" * 70)
        print()
        print("快速开始:")
        print("  lean init my_first_algo")
        print("  cd my_first_algo")
        print("  lean backtest .")
        print()
        sys.exit(0)
    elif passed >= total - 2:
        print("=" * 70)
        print("⚠ 环境基本就绪，但存在需要修复的项目。")
        print("=" * 70)
        print()
        print(f"还需修复 {total - passed} 项（见上方标记为 ✗ 的项）")
        print()
        print_installation_hint()
        sys.exit(1)
    else:
        print("=" * 70)
        print(f"✗ 还有 {total - passed} 项需要修复。")
        print("=" * 70)
        print()
        print_installation_hint()
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n检查被中止。")
        sys.exit(130)
    except Exception as e:
        print(f"\n✗ 检查过程中发生错误: {e}")
        sys.exit(1)
