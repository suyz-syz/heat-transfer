[app]

# (str) 应用标题（Android 桌面显示名称）
title = 窑衬传热计算

# (str) 包名（APK 的 Java package）
package.name = kilnheat

# (str) 反向域名（与 package.name 组成完整包名 org.example.kilnheat）
package.domain = org.example

# (str) 源目录
source.dir = .

# (list) 打包进 APK 的文件扩展名
source.include_exts = py,png,jpg,kv,atlas,ttf,txt,json,md

# (list) 需要额外包含的目录/文件（计算核心包）
source.include_patterns = kiln_ht/*.py

# (list) 排除的扩展名
source.exclude_exts = spec,pyc

# (str) 应用版本号
version = 1.0.0
# (str) 从文件正则提取版本号（可选）
# version.regex = __version__ = ['\"]([^'\"]+)['\"]
# version.filename = kiln_ht/__init__.py

# (int) Android versionCode（必须随版本递增）
version.code = 1

# (list) Buildozer 使用的依赖（Android 平台通过 python-for-android 打包）
# 采用 p4a develop 分支测试过的默认组合：python3==3.14.2 + kivy==2.3.1。
# 原因：
#  - python3==3.12 在 p4a develop 上会触发 grpmodule 编译失败（bionic 不声明 setgrent 等），
#    而 3.14.2 是 p4a 默认且带专属补丁（3.14_armv7l_fix.patch 等），CI 已验证；
#  - kivy==2.3.1 是 p4a kivy 配方默认版本，已支持 CPython 3.14
#    （2.3.0 因 Cython 代码兼容问题无法在 3.14 上编译）；
#  - hostpython3 与 python3 必须同版本，故两者都固定 3.14.2。
# 计算核心 kiln_ht/calc.py 零第三方依赖（不含 numpy），因此 Android 打包无需
# numpy，彻底避开 numpy 交叉编译这一最脆弱环节。
#
# requests / charset_normalizer 固定版本的原因：
#  kivy 配方的 python_depends 含 requests，而 requests 依赖 charset_normalizer；
#  charset_normalizer >=3.4 使用 mypyc 编译成 cp314-cp314-android_* 平台专用 wheel，
#  在 Android 上无预编译 wheel、p4a 本地交叉编译后安装会被 pip 拒绝
#  （"not a supported wheel on this platform"）。固定 3.3.2（纯 Python 通用 wheel）
#  可避免该问题；requests 固定 2.32.3 保证解析确定性。
requirements = hostpython3==3.14.2,python3==3.14.2,kivy==2.3.1,requests==2.32.3,charset_normalizer==3.3.2

# (str) 屏幕方向：portrait / landscape
orientation = portrait

# (bool) 全屏模式
fullscreen = 0

# ============ Android 配置 ============
# (list) Android 权限
android.permissions = INTERNET

# (bool) 自动接受 Android SDK 许可证协议（仅用于自动化/CI，避免 sdkmanager 交互卡死）
android.accept_sdk_license = True

# (int) 目标 API 级别与最低支持
android.api = 34
# numpy==2.3.0 的 p4a recipe 要求 min_ndk_api_support = 24
android.minapi = 24

# (str) 固定 Android SDK build-tools 版本为稳定版。
# 新版 buildozer 默认会请求 build-tools;38.0.0rc1，但该 rc 版本不在
# Google SDK 仓库公开渠道，sdkmanager 找不到导致 CI 失败（Aidl not found）。
# 34.0.0 与 android.api=34 匹配，是 Google 官方稳定版。
android.buildtools_version = 34.0.0

# (str) 固定 NDK 版本为 r27c：与 GitHub Actions ubuntu 镜像预装的
# 27.3.13750724 (=r27c) 一致，避免 buildozer 自动选用过新的 r28c 导致 p4a 交叉编译失败
android.ndk = 27c

# (list) 目标 CPU 架构
# 仅 arm64-v8a：规避 numpy 2.x 在 32 位 armeabi-v7a 上脆弱的交叉编译，
# 现代手机均为 64 位，且 CI 构建时间减半
android.archs = arm64-v8a

# (bool) 启用 AndroidX
android.enable_androidx = True

# (bool) 允许应用备份
android.allow_backup = True

# 自定义图标 / 启动图（如使用请放入 assets/ 目录并取消注释）
# presplash.filename = assets/presplash.png
# icon.filename = assets/icon.png

# ============ macOS（可选） ============
osx.package_name = KilnHeat
osx.bundle_name = KilnHeat

# ============ iOS（可选） ============
ios.package_name = org.example.kilnheat

# ============ Windows / Linux（可选） ============
# win.kivy_version = 2.3.0

[buildozer]

# (int) 日志级别
log_level = 2

# (bool) 在 root 下运行时警告
warn_on_root = 1
