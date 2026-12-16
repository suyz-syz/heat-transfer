# -*- coding: utf-8 -*-
"""复用 UI 组件（吸收自 kivy_enhanced_app / kivy_enhanced_widgets，统一使用 ui_tokens 色板）。

提供：
- AccordionSection: 折叠参数分组（标题栏点击展开/收起，高度自适应）
- SemanticMetricCard: 语义色安全指标卡（绿/橙/红阈值状态条）
- StepperRow: +/- 步进器输入行（含手动输入与震动反馈）
- FAB: 圆形浮动操作按钮

不引入任何魔法数字，全部走 ui_tokens。
"""

from kivy.animation import Animation
from kivy.graphics import Color, Rectangle, RoundedRectangle
from kivy.metrics import dp
from kivy.properties import BooleanProperty, ListProperty, NumericProperty, ObjectProperty, StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput

from ui_tokens import (
    CARD_BORDER,
    GAP_S,
    PRIMARY,
    PRIMARY_DK,
    RADIUS_CARD,
    RADIUS_INPUT,
    RADIUS_PILL,
    TEXT_BODY,
    TEXT_DISPLAY,
    TEXT_SMALL,
    TOUCH_TARGET,
    WARNING,
    DANGER,
    SUCCESS,
)

# Android 震动反馈（桌面 / 无 pyjnius 时静默跳过）
try:
    from jnius import autoclass
    PythonActivity = autoclass("org.kivy.android.PythonActivity")
    Context = autoclass("android.content.Context")
    Vibrator = autoclass("android.os.Vibrator")
    ANDROID = True
except Exception:
    ANDROID = False


def trigger_haptic(duration=50):
    """触发震动反馈（Android），桌面环境静默。"""
    if ANDROID:
        try:
            activity = PythonActivity.mActivity
            vibrator = activity.getSystemService(Context.VIBRATOR_SERVICE)
            vibrator.vibrate(duration)
        except Exception:
            pass


# ============ StepperRow: +/- 步进器 ============
class StepperRow(BoxLayout):
    """数值步进器行：标签 + [−] 数值 [+]（含单位），触控目标 ≥ 48dp。"""

    label_text = StringProperty("参数")
    unit = StringProperty("")
    value = NumericProperty(0)
    step = NumericProperty(1)
    min_value = NumericProperty(0)
    max_value = NumericProperty(100)

    def __init__(self, label="参数", unit="", value=0, step=1,
                 min_val=0, max_val=100, **kwargs):
        super().__init__(orientation="horizontal", size_hint_y=None,
                         height=TOUCH_TARGET, spacing=GAP_S, **kwargs)
        self.label_text = label
        self.unit = unit
        self.value = value
        self.step = step
        self.min_value = min_val
        self.max_value = max_val

        with self.canvas.before:
            Color(*CARD_BORDER)
            self.rect = RoundedRectangle(pos=self.pos, size=self.size,
                                         radius=[RADIUS_INPUT])
        self.bind(pos=self._update_rect, size=self._update_rect)

        self.label = Label(text=self.label_text, size_hint_x=0.42,
                           color=PRIMARY, font_size=TEXT_BODY,
                           halign="left", valign="middle")
        self.label.bind(size=self.label.setter("text_size"))
        self.add_widget(self.label)

        self.btn_minus = Button(text="−", size_hint_x=0.16,
                                font_size=TEXT_DISPLAY,
                                background_color=PRIMARY,
                                color=(1, 1, 1, 1))
        self.btn_minus.bind(on_press=self._decrement)
        self.add_widget(self.btn_minus)

        self.input = TextInput(text=f"{self.value:.2f}", size_hint_x=0.24,
                               multiline=False, input_filter="float",
                               halign="center", font_size=TEXT_BODY)
        self.input.bind(on_text_validate=self._on_input_change)
        self.add_widget(self.input)

        self.unit_label = Label(text=self.unit, size_hint_x=0.12,
                                color=(1, 1, 1, 1), font_size=TEXT_SMALL)
        self.add_widget(self.unit_label)

        self.btn_plus = Button(text="+", size_hint_x=0.16,
                               font_size=TEXT_DISPLAY,
                               background_color=PRIMARY,
                               color=(1, 1, 1, 1))
        self.btn_plus.bind(on_press=self._increment)
        self.add_widget(self.btn_plus)

    def _update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

    def _increment(self, instance):
        self.value = min(self.value + self.step, self.max_value)
        self.input.text = f"{self.value:.2f}"
        trigger_haptic(30)

    def _decrement(self, instance):
        self.value = max(self.value - self.step, self.min_value)
        self.input.text = f"{self.value:.2f}"
        trigger_haptic(30)

    def _on_input_change(self, instance):
        try:
            new_val = float(instance.text)
            self.value = max(self.min_value, min(new_val, self.max_value))
            self.input.text = f"{self.value:.2f}"
        except ValueError:
            self.input.text = f"{self.value:.2f}"


# ============ SemanticMetricCard: 语义色安全指标卡 ============
class SemanticMetricCard(BoxLayout):
    """安全状态指标卡：左侧状态条 + 标题 + 大数值，按阈值自动变色。"""

    title = StringProperty("指标")
    value = NumericProperty(0)
    unit = StringProperty("")
    thresholds = ListProperty([80, 120])  # [safe_max, warning_max]

    def __init__(self, title="指标", value=0, unit="", thresholds=None, **kwargs):
        super().__init__(orientation="horizontal", size_hint_y=None,
                         height=TOUCH_TARGET * 2, **kwargs)
        self.title = title
        self.value = value
        self.unit = unit
        if thresholds:
            self.thresholds = thresholds

        # 左侧状态条
        self.status_bar = BoxLayout(size_hint_x=0.05)
        with self.status_bar.canvas.before:
            self.status_color = Color(*self._get_status_color())
            self.status_rect = Rectangle(pos=self.status_bar.pos,
                                         size=self.status_bar.size)
        self.status_bar.bind(pos=self._update_status_rect,
                             size=self._update_status_rect)
        self.add_widget(self.status_bar)

        # 右侧内容
        content = BoxLayout(orientation="vertical", padding=(dp(14), dp(10)),
                            spacing=GAP_S)
        with content.canvas.before:
            Color(*CARD_BORDER)
            self.content_rect = RoundedRectangle(pos=content.pos, size=content.size,
                                                 radius=[RADIUS_CARD])
        content.bind(pos=self._update_content_rect, size=self._update_content_rect)

        self.title_label = Label(text=self.title, size_hint_y=0.4,
                                 color=(1, 1, 1, 1), font_size=TEXT_SMALL,
                                 halign="left", valign="bottom")
        self.title_label.bind(size=self.title_label.setter("text_size"))
        content.add_widget(self.title_label)

        self.value_label = Label(text=f"{self.value:.1f} {self.unit}",
                                 size_hint_y=0.6, color=self._get_status_color(),
                                 font_size=TEXT_DISPLAY, bold=True,
                                 halign="left", valign="top")
        self.value_label.bind(size=self.value_label.setter("text_size"))
        content.add_widget(self.value_label)

        self.add_widget(content)
        self.bind(value=self._on_value_change)

    def _get_status_color(self):
        if self.value < self.thresholds[0]:
            return SUCCESS
        elif self.value < self.thresholds[1]:
            return WARNING
        return DANGER

    def _update_status_rect(self, *args):
        self.status_rect.pos = self.status_bar.pos
        self.status_rect.size = self.status_bar.size

    def _update_content_rect(self, *args):
        self.content_rect.pos = self.status_rect.pos
        self.content_rect.size = self.status_rect.size

    def _on_value_change(self, instance, value):
        new_color = self._get_status_color()
        self.status_color.rgba = new_color
        self.value_label.color = new_color
        self.value_label.text = f"{value:.1f} {self.unit}"


# ============ AccordionSection: 折叠分组 ============
class AccordionSection(BoxLayout):
    """折叠面板：标题栏可点击展开/收起，内容高度随子组件自动增长。"""

    content_height = NumericProperty(0)
    title = StringProperty("分组")
    expanded = BooleanProperty(True)

    def __init__(self, title="分组", expanded=True, **kwargs):
        super().__init__(orientation="vertical", size_hint_y=None, **kwargs)
        self.title = title
        self.expanded = expanded

        # 标题栏
        self.header = BoxLayout(orientation="horizontal", size_hint_y=None,
                                height=TOUCH_TARGET)
        with self.header.canvas.before:
            Color(*CARD_BORDER)
            self.header_rect = RoundedRectangle(
                pos=self.header.pos, size=self.header.size,
                radius=[RADIUS_CARD, RADIUS_CARD, 0, 0])
        self.header.bind(pos=self._update_header_rect,
                         size=self._update_header_rect)

        self.header_label = Label(text=self.title, size_hint_x=0.9,
                                  color=PRIMARY, font_size=TEXT_BODY,
                                  halign="left", valign="middle")
        self.header_label.bind(size=self.header_label.setter("text_size"))
        self.header.add_widget(self.header_label)

        self.arrow_btn = Button(text="▼" if self.expanded else "▶",
                                size_hint_x=0.1,
                                background_color=(0, 0, 0, 0),
                                color=(1, 1, 1, 1), font_size=TEXT_BODY)
        self.arrow_btn.bind(on_press=self._toggle)
        self.header.add_widget(self.arrow_btn)
        self.add_widget(self.header)

        # 内容区
        self.content_container = BoxLayout(orientation="vertical",
                                           size_hint_y=None,
                                           height=self.content_height)
        self.content_container.bind(minimum_height=self._on_min_height)
        with self.content_container.canvas.before:
            Color(*CARD_BORDER)
            self.content_rect = Rectangle(pos=self.content_container.pos,
                                          size=self.content_container.size)
        self.content_container.bind(pos=self._update_content_rect,
                                    size=self._update_content_rect)
        self.add_widget(self.content_container)

        self.bind(content_height=self._update_height)
        self._update_height()

    def _on_min_height(self, instance, value):
        if self.expanded:
            self.content_height = value

    def _update_height(self, *args):
        self.height = TOUCH_TARGET + self.content_height

    def add_content(self, widget):
        self.content_container.add_widget(widget)

    def _toggle(self, instance):
        self.expanded = not self.expanded
        if self.expanded:
            self.content_height = self.content_container.minimum_height
        else:
            self.content_container.height = 0
            self.content_height = 0
        self.arrow_btn.text = "▼" if self.expanded else "▶"
        trigger_haptic(30)

    def _update_header_rect(self, *args):
        self.header_rect.pos = self.header.pos
        self.header_rect.size = self.header.size

    def _update_content_rect(self, *args):
        self.content_rect.pos = self.content_container.pos
        self.content_rect.size = self.content_container.size


# ============ FAB: 浮动操作按钮 ============
class FAB(Button):
    """圆形浮动操作按钮，固定在容器右下角。"""

    def __init__(self, icon="+", on_press_callback=None, **kwargs):
        super().__init__(text=icon, size_hint=(None, None),
                         size=(dp(56), dp(56)),
                         pos_hint={"right": 0.95, "y": 0.05},
                         font_size=dp(28), background_color=PRIMARY,
                         color=(1, 1, 1, 1), **kwargs)
        with self.canvas.before:
            Color(*PRIMARY)
            self.circle = RoundedRectangle(pos=self.pos, size=self.size,
                                           radius=[RADIUS_PILL])
        self.bind(pos=self._update_circle, size=self._update_circle)
        if on_press_callback:
            self.bind(on_press=lambda _i: on_press_callback())
        self.bind(on_press=lambda _i: trigger_haptic(50))

    def _update_circle(self, *args):
        self.circle.pos = self.pos
        self.circle.size = self.size
