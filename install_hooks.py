#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Git Hooks 安装脚本
将 Live-Sync 的 git hooks 安装到 .git/hooks/ 目录

使用方法：
python install_hooks.py

Windows 注意事项：
- 使用 Python 解释器执行 hook
- 需要将 hook 安装为 .py 文件并通过 python 调用
"""

import os
import sys
import shutil

# 获取当前目录
_CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
_HOOKS_SOURCE_DIR = os.path.join(_CURRENT_DIR, '.git', 'hooks')

# Hooks 配置：源文件 -> 目标文件
HOOKS = [
    ('post-commit.py', 'post-commit'),
]


def get_python_executable():
    """获取 Python 可执行文件路径"""
    # 尝试不同的 Python 命令名
    for cmd in ['python', 'python3', 'py']:
        try:
            result = os.popen(f'where {cmd} 2>nul').read().strip()
            if result:
                return cmd
        except:
            pass
    return sys.executable


def create_wrapper_script(python_cmd, source_path):
    """
    创建 wrapper 脚本用于调用 Python hook
    在某些系统上，git 可能无法直接执行 .py 文件
    """
    # 创建 post-commit 文件（纯 shell 包装器）
    wrapper = f'''#!/bin/sh
# Live-Sync post-commit hook wrapper
# 自动生成，请勿手动修改

"{python_cmd}" "{source_path}" "$@"
'''
    return wrapper


def install_hooks():
    """安装 git hooks"""
    print("Live-Sync Git Hooks 安装器")
    print("=" * 50)

    # 确保 .git/hooks 目录存在
    if not os.path.exists(_HOOKS_SOURCE_DIR):
        print(f"错误: 找不到 .git/hooks 目录")
        print(f"当前目录: {_CURRENT_DIR}")
        print("请在 Git 仓库根目录下运行此脚本")
        sys.exit(1)

    # 获取 Python 命令
    python_cmd = get_python_executable()
    print(f"使用 Python: {python_cmd}")

    for source_name, hook_name in HOOKS:
        source_path = os.path.join(_HOOKS_SOURCE_DIR, source_name)
        target_path = os.path.join(_HOOKS_SOURCE_DIR, hook_name)

        # 如果目标已存在，备份
        if os.path.exists(target_path):
            backup_path = target_path + '.backup'
            print(f"备份现有 hook: {hook_name} -> {hook_name}.backup")
            shutil.move(target_path, backup_path)

        # 直接复制 .py 文件
        print(f"安装 hook: {hook_name} (Python)")
        shutil.copy(source_path, target_path)

        # 确保可执行
        os.chmod(target_path, 0o755)

    print("=" * 50)
    print("安装完成！")
    print()
    print("现在每次 git commit 后，Live-Sync 会自动生成语音汇报。")
    print("如果不想使用，可以删除 .git/hooks/post-commit 文件")
    print()
    print("提示: Windows 上 Git 可能需要配置 core.autocrlf")
    print("      建议运行: git config core.autocrlf false")


def uninstall_hooks():
    """卸载 git hooks"""
    print("Live-Sync Git Hooks 卸载器")
    print("=" * 50)

    for source_name, hook_name in HOOKS:
        target_path = os.path.join(_HOOKS_SOURCE_DIR, hook_name)

        if os.path.exists(target_path):
            os.remove(target_path)
            print(f"已删除 hook: {hook_name}")
        else:
            print(f"hook 不存在，跳过: {hook_name}")

    print("=" * 50)
    print("卸载完成！")


def main():
    """主入口"""
    import argparse

    parser = argparse.ArgumentParser(description="Live-Sync Git Hooks 管理器")
    parser.add_argument('--uninstall', action='store_true',
                        help='卸载已安装的 hooks')

    args = parser.parse_args()

    if args.uninstall:
        uninstall_hooks()
    else:
        install_hooks()


if __name__ == "__main__":
    main()
