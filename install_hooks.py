#!/usr/bin/env python3
"""
Git Hooks 安装脚本
将 Live-Sync 的 git hooks 安装到 .git/hooks/ 目录

使用方法：
python install_hooks.py
"""

import os
import sys
import shutil

# 获取当前目录
_CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
_HOOKS_SOURCE_DIR = os.path.join(_CURRENT_DIR, '.git', 'hooks')
_GIT_DIR = os.path.dirname(_HOOKS_SOURCE_DIR)  # .git 目录

# Hooks 源文件（Python 版本）
HOOKS = [
    ('post-commit.py', 'post-commit'),
]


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

    for source_name, hook_name in HOOKS:
        source_path = os.path.join(_HOOKS_SOURCE_DIR, source_name)
        target_path = os.path.join(_HOOKS_SOURCE_DIR, hook_name)

        # 如果目标已存在，备份
        if os.path.exists(target_path):
            backup_path = target_path + '.backup'
            print(f"备份现有 hook: {hook_name} -> {hook_name}.backup")
            shutil.move(target_path, backup_path)

        # 复制新 hook
        print(f"安装 hook: {hook_name}")
        shutil.copy(source_path, target_path)

        # 确保可执行（Windows 下可能不需要，但保持跨平台）
        os.chmod(target_path, 0o755)

    print("=" * 50)
    print("安装完成！")
    print()
    print("现在每次 git commit 后，Live-Sync 会自动生成语音汇报。")
    print("如果不想使用，可以删除 .git/hooks/post-commit 文件")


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
