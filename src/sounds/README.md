# Background Sounds Directory

此目录用于存放自定义背景音文件。

## 文件格式
- 支持格式: `.wav`, `.mp3`, `.ogg`
- 命名规则:
  - `keyboard.wav` - 键盘打字声
  - `office.wav` - 办公室白噪声

## 使用方法
1. 将背景音文件放入此目录
2. 确保文件名正确 (`keyboard.wav` 或 `office.wav`)
3. 程序会自动加载这些文件

## 如果没有自定义文件
程序会自动生成模拟的背景音：
- 键盘声：随机生成的点击声
- 办公室白噪声：柔和的低频噪声

## 注意
- 背景音音量由 `config.json` 中的 `background_volume` 控制
- 默认音量: 10% (微弱)
