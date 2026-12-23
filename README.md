# 桌面伙伴 · Mac v03

仓库保留图标与鼠标主题验证源码、30 份 v03 单款包的 SHA-256 清单和文件夹脚本补丁。单款完整包由本机提供，仓库不再分发测试样本。

## 本机复核

在 macOS 上使用干净的工作副本和原始单款压缩包。下面的命令使用 Python 3 和 Swift。第一条命令只解出验证所需的文件。

```sh
python3 verify.py "/path/to/02-单款赠送包"
swiftc -O Check.swift -o check-icons
swiftc -O Readback.swift -o readback
python3 roundtrip.py
./check-icons samples
```

脚本自动选择临时目录中的「工作」文件夹，代答对话框，将换装记录写入临时目录，并在换装前、换装后和还原后读取图标。指针测试包括主题解析、图像解码、动画帧数、点击位置和指针对象构建。测试不更改系统全局指针。

作者　chen siyu
