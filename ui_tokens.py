# -*- coding: utf-8 -*-
"""UI 设计 Token：颜色 / 间距 / 字号 / 圆角 / 高度 / 触控目标。

以 main.py 原有工业蓝 #1E88E5 为主色，统一 Kivy 移动端与增强版组件风格。
所有 UI 尺寸一律使用 dp()/sp()，布局代码不再出现魔法数字。
"""

from kivy.metrics import dp, sp

# ============ 颜色（深色工业主题） ============
BG          = (0.071, 0.071, 0.071, 1.0)     # #121212  页面背景
CARD        = (0.145, 0.153, 0.165, 1.0)     # #25272A  卡片背景
CARD_ELEV   = (0.176, 0.192, 0.212, 1.0)     # 输入框 / 抬升控件底色
CARD_BORDER = (0.271, 0.302, 0.353, 1.0)     # 卡片 / 控件描边
PRIMARY     = (0.118, 0.533, 0.898, 1.0)     # #1E88E5  主色（深天蓝）
PRIMARY_DK  = (0.082, 0.396, 0.753, 1.0)     # #1565C0  主色按压缩影
ACCENT      = (1.0, 0.596, 0.0, 1.0)         # #FF9800  强调色（工业橙）
TEXT        = (0.925, 0.929, 0.933, 1.0)     # #ECEDEE  主文字
TEXT_DIM    = (0.663, 0.690, 0.741, 1.0)     # #A9B0BD  次要文字（对比度 ≥ 4.6:1）
GRID        = (0.227, 0.239, 0.259, 1.0)     # #3A3D42  图表网格线
AXIS        = (0.353, 0.373, 0.416, 1.0)     # 坐标轴
DANGER      = (0.937, 0.325, 0.314, 1.0)     # #EF5350  错误提示（深底亮红，对比度高）

# 语义色（阈值状态卡 / 结果页安全指标）
SUCCESS     = (0.298, 0.686, 0.314, 1.0)     # #4CAF50  安全（绿）
WARNING     = ACCENT                        # 警示（橙，与强调色一致）
METRIC_SAFE    = SUCCESS
METRIC_WARNING = WARNING
METRIC_ALERT   = DANGER

# ============ 间距（对齐 4dp 网格） ============
GAP_XS = dp(4)
GAP_S  = dp(8)
GAP_M  = dp(12)
GAP_L  = dp(16)
GAP_XL = dp(24)

# 页面 / 卡片内边距
GUTTER     = dp(14)   # 页面左右统一外边距
PAGE_PAD   = [GUTTER, dp(14), GUTTER, dp(14)]
CARD_PAD   = [dp(16), dp(14), dp(16), dp(14)]
CARD_PAD_S = [dp(12), dp(10), dp(12), dp(10)]

# ============ 字号（sp） ============
TEXT_CAPTION = sp(11)    # 单位 / 角标 / 图表刻度
TEXT_SMALL   = sp(12)    # 次要行 / 按钮小号
TEXT_BODY    = sp(14)    # 正文 / 表单标签
TEXT_LABEL   = sp(15)    # 卡片标题 / 输入值
TEXT_TITLE   = sp(17)    # 页面标题
TEXT_DISPLAY = sp(22)    # 指标大数值（窄屏可读）

# ============ 圆角 ============
RADIUS_CARD  = dp(14)    # 卡片
RADIUS_INPUT = dp(10)    # 输入框
RADIUS_BTN   = dp(14)    # 主按钮
RADIUS_PILL  = dp(28)    # 圆形 FAB

# ============ 高度 / 触控目标 ============
TOUCH_TARGET = dp(48)    # MD3 最小触控目标
APPBAR_H     = dp(50)    # 顶部应用栏
NAV_H        = dp(60)    # 底部导航栏
BTN_H        = dp(54)    # 主操作按钮
INPUT_H      = dp(46)    # 输入框
FIELD_H      = dp(50)    # 表单行
LAYER_ROW_H  = dp(44)    # 衬层参数行
METRIC_H     = dp(110)   # 结果页指标卡
CIRCLE_BTN_D = TOUCH_TARGET  # 步进器圆形按钮
