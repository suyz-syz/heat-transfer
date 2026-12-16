# -*- coding: utf-8 -*-
"""Android 安全区（状态栏/刘海、手势导航条）读取 + 软键盘避让入口。

Kivy 2.3 的 Window 只提供 keyboard_height，没有 safe_area 属性。
- 软键盘：在 main.py 设置 Window.softinput_mode='resize'，Kivy 自动把
  窗口高度收缩到键盘上方，底部按钮/导航条随之抬升，无需手动监听事件。
- 刘海 / 手势导航条：本模块通过 pyjnius 尽力读取系统 WindowInsets，
  返回 (top, bottom) 像素值供顶部应用栏 / 底部导航栏加内边距。
  非 Android 或读取失败时返回 (0, 0)，不影响桌面调试与布局。
"""

import threading

# 各 Android API 的取值路径：
#   API 30+  : WindowInsets.Type.statusBars() / navigationBars()
#   API 23-29: WindowInsets.getSystemWindowInsetTop/Bottom()
#   API < 23 : 无系统窗口 inset，返回 0


def _read_android_px():
    """在 Android 上读取 (top, bottom) 系统 inset 像素；其余返回 (0, 0)。

    全部包在 try/except 里：任何一步失败都静默回退为 0，
    保证绝不影响应用启动与布局。
    """
    try:
        from kivy.utils import platform
        if platform != "android":
            return 0, 0
        from jnius import autoclass
        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        activity = PythonActivity.mActivity
        view = activity.getWindow().getDecorView()
        insets = view.getRootWindowInsets()
        if insets is None:
            return 0, 0
        try:
            # API 30+：按类型取状态条 / 导航条 inset
            from android.view import WindowInsets as WI
            sb = insets.getInsets(WI.Type.statusBars())
            nb = insets.getInsets(WI.Type.navigationBars())
            return sb.top, nb.bottom
        except Exception:
            pass
        # 旧 API：系统窗口 inset
        return (insets.getSystemWindowInsetTop(),
                insets.getSystemWindowInsetBottom())
    except Exception:
        return 0, 0


_insets = None
_lock = threading.Lock()


def insets_px():
    """返回 (顶部, 底部) 安全区 inset（像素，进程内缓存一次）。"""
    global _insets
    if _insets is None:
        with _lock:
            if _insets is None:
                _insets = _read_android_px()
    return _insets
