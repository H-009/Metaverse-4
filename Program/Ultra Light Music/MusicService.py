import json
import os
from re import compile,match
from ctypes import windll
from struct import unpack
from typing import List
from collections import defaultdict

from PyQt5.QtCore import Qt,QObject,pyqtSignal,QPoint,QTimer,QThread,QElapsedTimer,QMutex,QMutexLocker,QPointF,QEasingCurve,QPropertyAnimation
from PyQt5.QtGui import QMouseEvent,QFont,QPixmap
from PyQt5.QtWidgets import QListWidget,QPushButton,QSlider,QApplication,QWidget,QScrollArea,QStyle,QVBoxLayout,QLabel

from mutagen import File
from mutagen.mp3 import MP3
from mutagen.id3 import ID3, USLT, SYLT,APIC

#获取歌曲一般信息
def read_mp3_tag_v2(path):
    """
    处理mp3解析，获取ID3V2信息
    """
    def parse_ID3V2_frames(frames_ID3):
        """
        解析帧数据
        :param frames_ID3:
        :return:
        """
        pointer = 0
        frames_size = len(frames_ID3)
        frame = {}
        while pointer < frames_size - 10:
            frame_header_bin = frames_ID3[pointer:pointer + 10]
            frame_header = unpack('>4sI2s', frame_header_bin)
            frame_body_size = frame_header[1]
            if frame_body_size == 0:
                break
            pointer += 10
            frame[frame_header[0]] = frames_ID3[pointer:pointer + frame_body_size]
            pointer += frame_body_size
        TIT2_bin = frame.get(b'TIT2', None)
        TPE1_bin = frame.get(b'TPE1', None)
        TALB_bin = frame.get(b'TALB', None)

        if TALB_bin:
            encoding = encodings[TALB_bin[0]]
            frame[b'TALB'] = TALB_bin[1:].decode(encoding)
        if TIT2_bin:
            encoding = encodings[TIT2_bin[0]]
            frame[b'TIT2'] = TIT2_bin[1:].decode(encoding)
        if TPE1_bin:
            encoding = encodings[TPE1_bin[0]]
            frame[b'TPE1'] = TPE1_bin[1:].decode(encoding)
        return frame

    def parse_ID3V2_head(head_bin):
        """
        获取数据头位置
        :param head_bin:
        :return:
        """
        if head_bin[:3] != b'ID3':
            return None
        frames_size = (head_bin[6] << 21 | head_bin[7] << 14 |
                           head_bin[8] << 7 | head_bin[9])
        return frames_size

    encodings = ['GBK', 'UTF-16', 'UTF-16BE', 'UTF-8']

    f = open(path, 'rb')
    frames_bin_size = parse_ID3V2_head(f.read(10))
    if frames_bin_size is None:
        f.close()
        return ["标题 None","作者 None","专辑 None"]

    frames_bin = f.read(frames_bin_size - 10)
    f.close()
    frames = parse_ID3V2_frames(frames_bin)

    info = []

    try:
        tit2 = frames[b'TIT2']  # 标题
        info.append(f'标题 ' + tit2)
    except KeyError:
        info.append(f"标题 None")

    try:
        tpe1 = frames[b'TPE1']  # 作者
        info.append(f'艺术家 ' + tpe1)
    except KeyError:
        info.append(f"艺术家 None")

    try:
        talb = frames[b'TALB']  # 专辑
        info.append(f'专辑 ' + talb)
    except KeyError:
        info.append(f"专辑 None")

    return info

#格式化分钟
def format_minutes(minutes):
    # 计算小时和剩余的分钟
    hours = minutes // 60
    remaining_minutes = minutes % 60
    # 格式化分钟数为 X:XX 形式
    formatted_minutes = f"{hours}:{remaining_minutes:02d}"
    return formatted_minutes

def get_duration_mutagen(file_path, formatted=True):
    """
    使用 mutagen 库获取音频时长，可选择返回秒数或MM:SS格式
    """
    if not os.path.exists(file_path):
        print(f"文件不存在: {file_path}")
        return "0:00" if formatted else 0
    try:
        audio = File(file_path)
        if audio is None:
            print(f"无法解析音频文件: {file_path}")
            return "0:00" if formatted else 0

        duration_seconds = audio.info.length

        if not formatted:
            return round(duration_seconds)

        # 直接使用四舍五入，这是最准确的方式
        total_seconds = round(duration_seconds)
        minutes = total_seconds // 60
        seconds = total_seconds % 60

        return f"{minutes}:{seconds:02d}"
    except Exception as e:
        print(f"解析失败: {e}")
        return "0:00" if formatted else 0

def find_list_indices(list_widget: QListWidget,
                      target: str,
                      exact_match: bool = True,
                      case_sensitive: bool = True) -> list:
    """
    在 QListWidget 中查找包含指定字符串的项索引

    参数：
    - list_widget: 要搜索的 QListWidget 对象
    - target: 要查找的目标字符串
    - exact_match: True 精确匹配，False 模糊匹配（默认True）
    - case_sensitive: 是否区分大小写（默认True）

    返回：
    - 包含所有匹配项索引的列表（从0开始）
    """
    indices = []

    # 预处理目标字符串
    processed_target = target.strip()
    if not case_sensitive:
        processed_target = processed_target.lower()

    # 遍历所有项
    for row in range(list_widget.count()):
        item = list_widget.item(row)
        if not item:  # 跳过空项
            continue

        # 获取并处理项文本
        text = item.text().strip()
        if not case_sensitive:
            text = text.lower()

        # 匹配判断
        if exact_match:
            if text == processed_target:
                indices.append(row)
        else:
            if processed_target in text:
                indices.append(row)
    return indices

def str_bool(s):
    if s == 'True':
        return True
    elif s == 'False':
        return False

# 读取现有JSON，添加新键，写回文件
def add_key_json(file_path, new_key, new_value):
    # 读取现有数据
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 添加新键值对
    data[new_key] = new_value

    # 写回文件
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# 向JSON中指定键的列表添加新项，如果键不存在则创建新列表
def add_item_json(file_path, key, new_item):
    # 读取现有数据
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 添加新项到列表
    data[key].append(new_item)

    # 写回文件
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# 读取JSON文件获取所有键
def get_all_keys_from_file(file_path):
    """从JSON文件中获取所有键"""
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 获取所有顶级键
    keys = list(data.keys())
    return keys

def get_json_value_from_file(file_path, key):
    with open(file_path, 'r', encoding='utf-8') as file:
        data = json.load(file)
        return data.get(key)

def set_json_value_to_file(file_path, key, value):
    # 读取现有数据
    with open(file_path, 'r', encoding='utf-8') as file:
        data = json.load(file)

    # 更新数据
    data[key] = value

    # 写回文件
    with open(file_path, 'w', encoding='utf-8') as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

def remove_item_from_json_list(file_path, key, value):
    # 读取现有数据
    with open(file_path, 'r', encoding='utf-8') as file:
        data = json.load(file)

    # 检查键是否存在且值为列表
    if key in data and isinstance(data[key], list):
        # 从列表中删除指定项
        if value in data[key]:
            data[key].remove(value)
        else:
            print(f"值 '{value}' 不存在于键 '{key}' 的列表中")
            return False
    else:
        print(f"键 '{key}' 不存在或其值不是列表")
        return False

    # 写回文件
    with open(file_path, 'w', encoding='utf-8') as file:
        json.dump(data, file, ensure_ascii=False, indent=4)
    return True

def remove_key_from_json(file_path, key):
    # 读取现有数据
    with open(file_path, 'r', encoding='utf-8') as file:
        data = json.load(file)

    # 检查键是否存在
    if key in data:
        # 删除指定键
        del data[key]
    else:
        print(f"键 '{key}' 不存在于文件中")
        return False

    # 写回文件
    with open(file_path, 'w', encoding='utf-8') as file:
        json.dump(data, file, ensure_ascii=False, indent=4)
    return True

def toggle_buttons(button_list: List[QPushButton], disable_button: QPushButton):
    for btn in button_list:
        if btn is disable_button:
            btn.setEnabled(False)
        else:
            btn.setEnabled(True)

# 列表文件拖动
class ListWidgetDragDropHelper(QObject):
    """为QListWidget添加拖放功能的辅助类"""
    # 定义一个信号，当有文件被拖放时发射
    filesDropped = pyqtSignal(list)  # 参数是文件路径列表

    def __init__(self, list_widget):
        super().__init__()
        self.list_widget = list_widget
        self.setup_drag_drop()

    def setup_drag_drop(self):
        """设置拖放相关属性"""
        self.list_widget.setAcceptDrops(True)
        self.list_widget.setDragDropMode(QListWidget.DropOnly)

        # 保存原始的事件处理函数（如果需要）
        self.original_dragEnterEvent = self.list_widget.dragEnterEvent
        self.original_dragMoveEvent = self.list_widget.dragMoveEvent
        self.original_dropEvent = self.list_widget.dropEvent

        # 重写事件处理函数
        self.list_widget.dragEnterEvent = self.dragEnterEvent
        self.list_widget.dragMoveEvent = self.dragMoveEvent
        self.list_widget.dropEvent = self.dropEvent

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        if event.mimeData().hasUrls():
            event.setDropAction(Qt.CopyAction)
            event.accept()
        else:
            event.ignore()

    def dropEvent(self, event):
        if event.mimeData().hasUrls():
            file_paths = []
            for url in event.mimeData().urls():
                if url.isLocalFile():
                    file_paths.append(url.toLocalFile())

            # 发射信号，传递文件路径列表
            self.filesDropped.emit(file_paths)
            event.acceptProposedAction()
        else:
            event.ignore()

#设置滑动条跳转
def enable_click_to_seek(slider: QSlider):
    """使滑动条支持点击跳转功能（增强版）"""

    class ClickableSlider(QSlider):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self._is_click_seeking = False

        def mousePressEvent(self, event: QMouseEvent):
            if event.button() == Qt.LeftButton:
                self._is_click_seeking = True

                # 立即计算并设置值
                value = self._pos_to_value(event.pos())
                self.setValue(value)

                # 触发值变化信号
                self.valueChanged.emit(value)
                self.sliderMoved.emit(value)

                # 标记为拖动状态，这样看起来更自然
                self.setSliderDown(True)
                event.accept()
            else:
                super().mousePressEvent(event)

        def mouseMoveEvent(self, event: QMouseEvent):
            if self._is_click_seeking and event.buttons() & Qt.LeftButton:
                # 如果是在点击跳转后的拖动，继续更新值
                value = self._pos_to_value(event.pos())
                self.setValue(value)
                self.valueChanged.emit(value)
                self.sliderMoved.emit(value)
                event.accept()
            else:
                super().mouseMoveEvent(event)

        def mouseReleaseEvent(self, event: QMouseEvent):
            if event.button() == Qt.LeftButton and self._is_click_seeking:
                self._is_click_seeking = False
                self.setSliderDown(False)
                self.sliderReleased.emit()
                event.accept()
            else:
                super().mouseReleaseEvent(event)

        def _pos_to_value(self, pos: QPoint) -> int:
            """将点击位置转换为滑动条值"""
            if self.orientation() == Qt.Horizontal:
                # 考虑滑动条的边距
                available_width = max(1, self.width() - self.style().pixelMetric(QStyle.PM_SliderLength))
                if available_width <= 0:
                    ratio = pos.x() / max(1, self.width())
                else:
                    handle_half_width = self.style().pixelMetric(QStyle.PM_SliderLength) // 2
                    x_pos = max(handle_half_width, min(pos.x(), self.width() - handle_half_width))
                    ratio = (x_pos - handle_half_width) / available_width
            else:
                # 垂直方向
                available_height = max(1, self.height() - self.style().pixelMetric(QStyle.PM_SliderLength))
                if available_height <= 0:
                    ratio = (self.height() - pos.y()) / max(1, self.height())
                else:
                    handle_half_height = self.style().pixelMetric(QStyle.PM_SliderLength) // 2
                    y_pos = max(handle_half_height, min(pos.y(), self.height() - handle_half_height))
                    ratio = (self.height() - y_pos - handle_half_height) / available_height

            ratio = max(0.0, min(1.0, ratio))
            value = int(self.minimum() + ratio * (self.maximum() - self.minimum()))
            return value

    # 替换滑动条的类型
    original_class = slider.__class__
    slider.__class__ = ClickableSlider
    slider._original_class = original_class  # 保存原始类，便于恢复

# 智能字体调节
def set_resolution_font(widget, min_size=8, max_size=24, base_size=12, exclude_widgets=None):
    """
    智能分辨率字体适配函数(保留原字体)
    :param widget: 目标控件对象
    :param base_size: 基准字号(1920x1080下的标准字号)
    :param min_size: 最小允许字号
    :param max_size: 最大允许字号
    :param exclude_widgets: 要排除的控件列表(不调整这些控件的字体)
    """
    if exclude_widgets is None:
        exclude_widgets = []

    def get_system_scale():
        """返回系统缩放比例（1.0/1.25等标准值）"""
        try:
            # Windows API方法（精度最高）
            windll.shcore.SetProcessDpiAwareness(1)
            scale = windll.shcore.GetScaleFactorForDevice(0) / 100
            return round(scale * 4) / 4  # 标准化为1.0/1.25等
        except:
            # 备用方法：注册表查询
            import winreg
            try:
                key = winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                                     r"Control Panel\Desktop")
                logpixels = winreg.QueryValueEx(key, "LogPixels")[0]
                return round((logpixels / 96) * 4) / 4
            except:
                return 1.0

    scale = get_system_scale()
    print("系统缩放", scale)

    def _calc_font_size():
        screen = QApplication.primaryScreen()
        width = screen.size().width()
        height = screen.size().height()

        # 动态计算公式
        if width == 1920 and height == 1080 and scale == 1.0:  # 1920x1080 缩放100 最大字体
            return max_size
        elif width == 1920 and height == 1080 and scale == 1.25:  # 1920x1080 缩放125 最小字体
            return min_size
        else:
            ratio = min(width / 1920, height / 1080)
            scaled_size = int(base_size * ratio * scale)
            return min(max(scaled_size, min_size), max_size)

    def _apply_font(target_widget):
        # 跳过排除的控件
        if target_widget in exclude_widgets:
            return

        # 获取控件原有字体
        original_font = target_widget.font()
        # 仅修改字号
        original_font.setPointSize(_calc_font_size())
        original_font.setStyleStrategy(QFont.PreferAntialias)
        target_widget.setFont(original_font)

        for child in target_widget.findChildren(QWidget):
            _apply_font(child)

    _apply_font(widget)

# 智能字体调节 指定
def set_resolution_font2(target_widgets=None,min_size=8,max_size=24,base_size=12,exclude_widgets=None):
    """
    智能分辨率字体适配函数（保留原字体），仅对指定的控件列表进行字体调整

    :param widget: 当前主窗口/父控件（可选，可用于获取屏幕信息，但不再用于遍历子控件）
    :param target_widgets: 🆕 你希望调整字体的控件列表，例如 [listWidget1, label1]。如果为None则不处理任何控件。
    :param base_size: 基准字号，在1920x1080分辨率下缩放100%的标准字号
    :param min_size: 最小允许字号
    :param max_size: 最大允许字号
    :param exclude_widgets: 要排除的控件列表（从 target_widgets 中排除，不调整这些控件）
    """
    if target_widgets is None:
        target_widgets = []  # 如果没有指定目标控件，则什么都不做
    if exclude_widgets is None:
        exclude_widgets = []

    # 确保 target_widgets 和 exclude_widgets 都是列表
    target_widgets = [target_widgets] if not isinstance(target_widgets, list) else target_widgets
    exclude_widgets = [exclude_widgets] if not isinstance(exclude_widgets, list) else exclude_widgets

    def get_system_scale():
        """返回系统缩放比例（1.0 / 1.25 / 1.5 等）"""
        try:
            # 方法1：Windows API （推荐，最准确）
            windll.shcore.SetProcessDpiAwareness(1)
            scale = windll.shcore.GetScaleFactorForDevice(0) / 100
            return round(scale * 4) / 4  # 标准化到 1.0, 1.25, 1.5, ...
        except:
            try:
                # 方法2：注册表查询（备用）
                import winreg
                key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop")
                logpixels = winreg.QueryValueEx(key, "LogPixels")[0]
                return round((logpixels / 96) * 4) / 4
            except:
                return 1.0  # 默认无缩放

    scale = get_system_scale()
    print("系统DPI缩放比例", scale)

    def _calc_font_size():
        screen = QApplication.primaryScreen()
        width = screen.size().width()
        height = screen.size().height()

        # 动态计算公式（可按需调整）
        if width == 1920 and height == 1080 and scale == 1.0:
            return max_size  # 1080p 100% 使用最大字号
        elif width == 1920 and height == 1080 and scale == 1.25:
            return min_size  # 1080p 125% 使用最小字号
        else:
            ratio = min(width / 1920, height / 1080)
            scaled_size = int(base_size * ratio * scale)
            return min(max(scaled_size, min_size), max_size)

    def _apply_to_target(target_widget):
        # 如果该控件在排除列表中，跳过
        if target_widget in exclude_widgets:
            return

        # 计算最终字号
        dynamic_size = _calc_font_size()
        final_size = int(dynamic_size)  # 确保是整数

        # 获取原字体，只修改字号
        original_font = target_widget.font()
        original_font.setPointSize(final_size)
        original_font.setStyleStrategy(QFont.PreferAntialias)
        target_widget.setFont(original_font)

    # 只对 target_widgets 中的控件进行设置
    for w in target_widgets:
        if w is not None and isinstance(w, QWidget):  # 安全判断
            _apply_to_target(w)

# 解析歌词
def extract_lyrics_from_mp3(file_path, mode=1):
    """
    参数:
        file_path: MP3文件路径
        mode: 歌词显示模式
            1 - 多行模式：保留所有歌词行
            2 - 单行模式：只保留第一条歌词
    返回:
        list: 包含时间戳和歌词的元组列表 [(时间戳(秒), 歌词)]
    """

    def parse_lyrics_content(lyrics_text):
        """
        解析歌词内容，兼容多种时间格式
        参数:
            lyrics_text: 歌词文本内容
        返回:
            list: 包含时间戳和歌词的元组列表 [(时间戳(秒), 歌词)]
        """
        lyrics_dict = defaultdict(list)
        time_pattern = compile(r'\[(-?\d{2})[:.](-?\d{2})[:.](-?\d{1,3})')

        for line in lyrics_text.splitlines():
            line = line.strip()
            if not line or line.startswith(('[ti:', '[ar:', '[al:')):
                continue

            matches = list(time_pattern.finditer(line))
            if not matches:
                continue

            lyric = line[matches[-1].end() + 1:].strip()
            for match in matches:
                mins, secs, frac = match.groups()
                total_sec = abs(int(mins)) * 60 + abs(int(secs)) + abs(int(frac)) / 1000
                if '-' in mins + secs + frac:
                    total_sec *= -1
                time_key = round(total_sec, 3)
                if lyric not in lyrics_dict[time_key]:  # 避免重复添加相同歌词
                    lyrics_dict[time_key].append(lyric)

        # 处理不同模式
        if mode == 1:
            # 多行模式：保留所有歌词行，用换行符连接
            lyrics_data = [
                (time, '\n'.join(lyrics))
                for time, lyrics in sorted(lyrics_dict.items())
            ]
        elif mode == 2:
            # 单行模式：只保留第一条歌词
            lyrics_data = [
                (time, lyrics[0] if lyrics else '')
                for time, lyrics in sorted(lyrics_dict.items())
            ]
        else:
            raise ValueError("不支持的mode参数，请使用1(多行模式)或2(单行模式)")

        return lyrics_data

    # 处理MP3文件
    try:
        audio = MP3(file_path, ID3=ID3)
        if not audio.tags:
            # 如果没有标签，返回纯音乐提示
            return [(0.0, "纯音乐，请欣赏")]

        lyrics_data = []
        has_valid_lyrics = False
        # 正则表达式匹配标准时间戳格式
        timestamp_pattern = compile(r'^\[\d+:\d{2}\.\d{2}\]')

        for tag in audio.tags.values():
            if isinstance(tag, USLT) and tag.text:
                # 解析USLT标签中的歌词
                parsed_lyrics = parse_lyrics_content(tag.text)
                if parsed_lyrics:
                    lyrics_data.extend(parsed_lyrics)
                    has_valid_lyrics = True

            elif isinstance(tag, SYLT) and tag.lyrics:
                # 处理SYLT标签（同步歌词）
                for ts, text in tag.lyrics:
                    if text.strip():
                        mins, ms = divmod(ts, 60000)
                        secs, cs = divmod(ms, 1000)
                        time_str = f"[{mins:02d}:{secs:02d}.{cs // 10:02d}]"
                        lyric_line = f"{time_str}{text.strip()}"

                        # 解析SYLT歌词行
                        parsed_line = parse_lyrics_content(lyric_line)
                        if parsed_line:
                            lyrics_data.extend(parsed_line)
                            has_valid_lyrics = True

        # 如果没有找到有效歌词，返回纯音乐提示
        if not has_valid_lyrics:
            return [(0.0, "纯音乐，请欣赏")]

        # 去重并排序
        unique_lyrics = {}
        for time, lyric in lyrics_data:
            if time not in unique_lyrics or len(lyric) > len(unique_lyrics[time]):
                unique_lyrics[time] = lyric

        # 按时间戳排序
        sorted_lyrics = sorted(unique_lyrics.items(), key=lambda x: x[0])

        # 确保至少有一条歌词（如果排序后为空，仍然返回纯音乐提示）
        if not sorted_lyrics:
            return [(0.0, "纯音乐，请欣赏")]

        return sorted_lyrics

    except Exception as e:
        # 获取错误追踪信息
        print(f"提取歌词函数发生错误: {e}")
        # 发生错误时也返回纯音乐提示
        return [(0.0, "纯音乐，请欣赏")]

class SimpleDragHelper:
    """
    支持阴影效果的窗口拖拽辅助类
    """

    def __init__(self, main_window, drag_widgets=None):
        """
        初始化拖拽辅助类

        Args:
            main_window: 主窗口对象
            drag_widgets: 用于拖拽的widget列表
        """
        self.main_window = main_window
        self.dragging = False
        self.drag_position = QPoint()

        # 处理拖拽widget列表
        if drag_widgets is None:
            self.drag_widgets = [main_window]
        elif isinstance(drag_widgets, (list, tuple)):
            self.drag_widgets = list(drag_widgets)
        else:
            self.drag_widgets = [drag_widgets]

        # 保存原始的方法
        self._save_original_methods()

        # 为所有拖拽widget设置拖拽功能
        self._setup_drag_for_widgets()

        # 重写paintEvent和resizeEvent
        self.main_window.resizeEvent = self._resize_event

    def _save_original_methods(self):
        """保存原始的方法"""
        if not hasattr(self.main_window, '_original_paint_event'):
            self.main_window._original_paint_event = self.main_window.paintEvent
        if not hasattr(self.main_window, '_original_resize_event'):
            self.main_window._original_resize_event = self.main_window.resizeEvent

        for widget in self.drag_widgets:
            if not hasattr(widget, '_original_mouse_press'):
                widget._original_mouse_press = widget.mousePressEvent
            if not hasattr(widget, '_original_mouse_move'):
                widget._original_mouse_move = widget.mouseMoveEvent
            if not hasattr(widget, '_original_mouse_release'):
                widget._original_mouse_release = widget.mouseReleaseEvent

    def _setup_drag_for_widgets(self):
        """为所有拖拽widget设置拖拽功能"""
        for widget in self.drag_widgets:
            widget.setMouseTracking(True)
            widget.mousePressEvent = self._create_mouse_press_handler(widget)
            widget.mouseMoveEvent = self._create_mouse_move_handler(widget)
            widget.mouseReleaseEvent = self._create_mouse_release_handler(widget)

    def _create_mouse_press_handler(self, widget):
        def handler(event):
            self._mouse_press(event, widget)

        return handler

    def _create_mouse_move_handler(self, widget):
        def handler(event):
            self._mouse_move(event, widget)

        return handler

    def _create_mouse_release_handler(self, widget):
        def handler(event):
            self._mouse_release(event, widget)

        return handler

    def _mouse_press(self, event, widget):
        """鼠标按下事件"""
        if event.button() == Qt.LeftButton:
            self.dragging = True
            self.drag_position = event.globalPos() - self.main_window.frameGeometry().topLeft()
            event.accept()
        elif hasattr(widget, '_original_mouse_press'):
            widget._original_mouse_press(event)

    def _mouse_move(self, event, widget):
        """鼠标移动事件"""
        if self.dragging and event.buttons() == Qt.LeftButton:
            self.main_window.move(event.globalPos() - self.drag_position)
            event.accept()
        elif hasattr(widget, '_original_mouse_move'):
            widget._original_mouse_move(event)

    def _mouse_release(self, event, widget):
        """鼠标释放事件"""
        if event.button() == Qt.LeftButton:
            self.dragging = False
            event.accept()
        elif hasattr(widget, '_original_mouse_release'):
            widget._original_mouse_release(event)

    def _resize_event(self, event):
        """窗口大小改变事件"""
        if hasattr(self.main_window, '_original_resize_event'):
            self.main_window._original_resize_event(event)

    def add_drag_widget(self, widget):
        """添加拖拽widget"""
        if widget not in self.drag_widgets:
            self.drag_widgets.append(widget)
            if not hasattr(widget, '_original_mouse_press'):
                widget._original_mouse_press = widget.mousePressEvent
            if not hasattr(widget, '_original_mouse_move'):
                widget._original_mouse_move = widget.mouseMoveEvent
            if not hasattr(widget, '_original_mouse_release'):
                widget._original_mouse_release = widget.mouseReleaseEvent

            widget.setMouseTracking(True)
            widget.mousePressEvent = self._create_mouse_press_handler(widget)
            widget.mouseMoveEvent = self._create_mouse_move_handler(widget)
            widget.mouseReleaseEvent = self._create_mouse_release_handler(widget)

    def remove_drag_widget(self, widget):
        """移除拖拽widget"""
        if widget in self.drag_widgets:
            self.drag_widgets.remove(widget)
            if hasattr(widget, '_original_mouse_press'):
                widget.mousePressEvent = widget._original_mouse_press
            if hasattr(widget, '_original_mouse_move'):
                widget.mouseMoveEvent = widget._original_mouse_move
            if hasattr(widget, '_original_mouse_release'):
                widget.mouseReleaseEvent = widget._original_mouse_release

#获取音频封面
def get_mp3_cover(mp3_path):
    """
    提取MP3封面并直接返回QPixmap对象
    兼容 ID3v2和旧版ID3v1

    参数:
        mp3_path: MP3文件路径

    返回:
        成功返回QPixmap对象，失败返回空的QPixmap对象
    """
    try:
        # 尝试多种方式读取ID3标签
        tags = None
        try:
            tags = ID3(mp3_path)
        except:
            # 如果标准方式失败，尝试强制读取
            try:
                tags = ID3(mp3_path, translate=False)
            except:
                return QPixmap()  # 返回空QPixmap

        if not tags:
            return QPixmap()

        # 查找所有可能的封面图片
        covers = []
        for tag in tags.values():
            if isinstance(tag, APIC):
                covers.append(tag)

        # 如果没有找到封面
        if not covers:
            return QPixmap()

        # 选择最佳封面（优先选择类型为'cover front'的）
        selected_cover = None
        for cover in covers:
            if cover.type == 3:  # 3表示'cover front'
                selected_cover = cover
                break

        if not selected_cover:
            selected_cover = covers[0]  # 如果没有front cover，使用第一个

        # 处理封面数据
        img_data = selected_cover.data

        # 方法1: 直接通过QPixmap加载
        pixmap = QPixmap()
        if pixmap.loadFromData(img_data):
            return pixmap

        return QPixmap()  # 所有方法都失败时返回空QPixmap

    except Exception as e:
        print(f"封面提取失败: {str(e)}")
        return QPixmap()  # 异常时返回空QPixmap

#更新进度条 毫秒级高精度计时器
class SliderUpdater(QThread):
    update_slider = pyqtSignal(int)  # 更新滑动条信号
    update_label = pyqtSignal(str)  # 新增：更新标签信号
    update_label2 = pyqtSignal(str)  # 新增：更新标签信号
    next = pyqtSignal()
    update = pyqtSignal(str)

    def __init__(self, slider, max_value, min_v,max_s):
        super().__init__()

        self.current_value = format_minutes(min_v)
        self.slider = slider
        self.max_value = max_value
        self.min = min_v
        self.max_s = max_s


        # 初始化滑动条范围
        self.slider.setMinimum(0)
        self.slider.setMaximum(max_value)

        self.timer = QElapsedTimer() #高精度计时器

        # 线程安全控制
        self.mutex = QMutex()
        self._is_paused = False  # 私有变量 + 线程锁保护

    def stop(self):
        """暂停线程（线程安全）"""
        self.slider.setValue(0)
        with QMutexLocker(self.mutex):
            self._is_paused = True

    def pause(self):
        """暂停线程（线程安全）"""
        with QMutexLocker(self.mutex):
            self._is_paused = True

    def resume(self):
        """恢复线程（线程安全）"""
        with QMutexLocker(self.mutex):
            self._is_paused = False

    def run(self):
        try:
            current_value = self.min  # 假设是秒，从 min 开始
            if current_value == 0:
                current_value = 1

            max_value = self.max_value
            max_s = self.max_s

            last_update_time = 0  # 上一次触发更新的时间点
            update_interval_ms = 1000  # 每 1000ms（1秒）更新一次

            # 计时器先不启动，等到第一次非暂停时再启动
            timer_started = False

            while current_value <= max_value:
                with QMutexLocker(self.mutex):
                    is_paused = self._is_paused

                if not is_paused:
                    if not timer_started:
                        self.timer.start()  # ✅ 第一次进入运行状态时，启动计时器
                        timer_started = True
                        last_update_time = self.timer.elapsed()  # 初始化为当前时间

                    current_time_ms = self.timer.elapsed()

                    if current_time_ms - last_update_time >= update_interval_ms:
                        self.update_slider.emit(current_value)
                        self.current_value = format_minutes(current_value)
                        self.update_label.emit(self.current_value)
                        self.update_label2.emit(max_s)

                        if self.current_value == max_s:
                            self.next.emit()
                            self.update_label.emit("0:00")
                            self.update_label.emit("0:00")
                            print("匹配成功")

                        current_value += 1
                        last_update_time = current_time_ms

                    elapsed_since_last_update = current_time_ms - last_update_time
                    self.update.emit(f"{self.current_value}.{elapsed_since_last_update:03d}")

                    QThread.msleep(1)

                else:
                    # 暂停时，确保计时器不要误导，可以重置标志位或直接不操作计时器
                    if timer_started:
                        # 可选：暂停时可以选择不修改任何计时逻辑
                        pass
                    QThread.msleep(10)

        except Exception as a:
            print(f"run() 异常: {a}")

# 列表 滚动条动画
class ElasticListWidgetScrollAnimator(QObject):
    def __init__(self, ListWidget):
        """
        初始化弹性滚动动画器

        参数:
            scroll_area: 要添加弹性滚动效果的QScrollArea
        """
        super().__init__()

        # 保存引用
        self.scroll_area = ListWidget
        # 禁用自身的动画
        self.scroll_area.setVerticalScrollMode(QListWidget.ScrollPerPixel)
        self.scroll_area.setHorizontalScrollMode(QListWidget.ScrollPerPixel)

        # 弹性滚动相关变量
        self._elastic_enabled = True  # 是否启用弹性效果
        self._momentum = QPointF(0, 0)  # 当前动量
        self._is_dragging = False  # 是否正在拖动
        self._is_animating = False  # 是否正在执行动画
        self._velocity = QPointF(0, 0)  # 当前速度
        self._last_pos = QPointF(0, 0)  # 上一次的位置
        self._last_time = 0  # 上一次的时间戳

        # 弹性参数
        self._elastic_factor = 0.05  # 弹性系数，控制回弹速度
        self._momentum_factor = 0.8  # 动量衰减因子
        self._drag_resistance = 0.9  # 拖动阻力，控制拖动时的减速

        # 动画定时器
        self._animation_timer = QTimer(self)
        self._animation_timer.timeout.connect(self._animate)
        self._animation_timer.setInterval(16)  # 约60fps

        # 使用QElapsedTimer来精确测量时间
        self._elapsed_timer = QElapsedTimer()
        self._elapsed_timer.start()

        # 初始化状态
        self._last_animation_time = 0

        # 连接滚动画布的事件
        self._connect_scroll_area_events()

    def _connect_scroll_area_events(self):
        """连接滚动画布的事件处理函数"""
        # 使用事件过滤器来接收鼠标事件
        self.scroll_area.viewport().installEventFilter(self)

        # 保存原始的wheelEvent方法
        if not hasattr(self.scroll_area, '_original_wheel_event'):
            self.scroll_area._original_wheel_event = self.scroll_area.wheelEvent

        # 重写滚轮事件处理
        self.scroll_area.wheelEvent = self._wrapped_wheel_event

    def _wrapped_wheel_event(self, event):
        """包装滚轮事件处理函数"""
        if not self._elastic_enabled:
            # 如果弹性效果禁用，调用原始的wheelEvent
            if hasattr(self.scroll_area, '_original_wheel_event'):
                self.scroll_area._original_wheel_event(event)
            else:
                # 如果没有保存原始方法，直接调用基类方法
                super(QScrollArea, self.scroll_area).wheelEvent(event)
            return

        # 获取滚轮增量
        delta = event.angleDelta().y() / 120  # 标准化滚轮增量

        # 应用滚轮增量到动量
        self._momentum.setY(self._momentum.y() - delta * 10)  # 调整系数以获得合适的滚动速度

        # 无论是否正在动画，都开始动画
        self._start_animation()

        # 接受事件，防止进一步传播
        event.accept()

    def _start_animation(self):
        """开始弹性动画"""
        if not self._is_animating:
            self._is_animating = True
            self._last_animation_time = self._elapsed_timer.elapsed()
            self._animation_timer.start()

    def _stop_animation(self):
        """停止弹性动画"""
        if self._is_animating:
            self._animation_timer.stop()
            self._is_animating = False

    def _animate(self):
        """执行弹性动画"""
        if not self._elastic_enabled:
            self._stop_animation()
            return

        # 计算时间增量(秒)
        current_time = self._elapsed_timer.elapsed()
        delta_time = (current_time - self._last_animation_time) / 1000.0  # 转换为秒
        self._last_animation_time = current_time

        # 如果时间增量过大，限制它以避免不稳定
        if delta_time > 0.1:
            delta_time = 0.1

        # 获取滚动条
        h_scroll = self.scroll_area.horizontalScrollBar()
        v_scroll = self.scroll_area.verticalScrollBar()

        # 应用动量到滚动条
        new_h_value = h_scroll.value() + self._momentum.x() * delta_time * 100
        new_v_value = v_scroll.value() + self._momentum.y() * delta_time * 100

        # 检查水平边界
        max_h = h_scroll.maximum()
        min_h = h_scroll.minimum()
        over_h = False

        if new_h_value > max_h:
            over_h = True
            # 关键修改点：到达边界时不继续同方向动画，直接限制在边界
            new_h_value = max_h
        elif new_h_value < min_h:
            over_h = True
            # 关键修改点：到达边界时不继续同方向动画，直接限制在边界
            new_h_value = min_h
        else:
            # 如果没有超过边界，水平动量衰减
            self._momentum.setX(self._momentum.x() * self._momentum_factor)
            if abs(self._momentum.x()) < 0.1:
                self._momentum.setX(0)

        # 改进垂直边界的处理 - 关键修改点
        max_v = v_scroll.maximum()
        min_v = v_scroll.minimum()
        over_v = False

        if new_v_value > max_v:
            over_v = True
            # 关键修改点：到达边界时不继续同方向动画，直接限制在边界
            new_v_value = max_v
        elif new_v_value < min_v:
            over_v = True
            # 关键修改点：到达边界时不继续同方向动画，直接限制在边界
            new_v_value = min_v
        else:
            # 如果没有超过边界，垂直动量衰减
            self._momentum.setY(self._momentum.y() * self._momentum_factor)
            if abs(self._momentum.y()) < 0.1:
                self._momentum.setY(0)

        # 设置新的滚动位置
        current_h_value = h_scroll.value()
        current_v_value = v_scroll.value()

        # 只有当值发生变化时才更新滚动条
        if new_h_value != current_h_value:
            h_scroll.setValue(int(new_h_value))
        if new_v_value != current_v_value:
            v_scroll.setValue(int(new_v_value))

        # 关键修改点：如果超过边界，继续动画以实现回弹效果
        # 但不再应用同方向的动量
        if over_h or over_v:
            # 当超过边界时，应用弹性效果
            # 这里我们不再修改new_h_value和new_v_value，因为已经在上面限制了
            # 而是让动画继续运行，通过动量衰减来实现回弹
            # 但由于我们已经限制了位置，所以实际上不会有同方向的动画
            # 只会有动量衰减导致的缓慢回弹
            pass
        elif not self._momentum.isNull():
            # 如果没有超过边界但有动量，继续动画
            pass
        else:
            # 如果没有动量且没有超过边界，停止动画
            self._stop_animation()

        # 新增：如果超过边界，施加一个轻微的反向力以实现回弹效果
        # 但不像之前那样直接反转动量
        if over_h or over_v:
            # 施加一个非常轻微的反向力，让滚动条缓慢回弹
            # 这个力足够小，不会导致明显的"弹回"效果，但足以让滚动条回到边界内
            if over_h: #禁用反向力
                self._momentum.setX(-self._momentum.x() * 0)  # 非常轻微的反向力
            if over_v:
                self._momentum.setY(-self._momentum.y() * 0)  # 非常轻微的反向力

    def setElasticEnabled(self, enabled):
        """设置是否启用弹性效果"""
        self._elastic_enabled = enabled
        if not enabled and self._is_animating:
            self._stop_animation()

    def setElasticFactor(self, factor):
        """设置弹性系数"""
        self._elastic_factor = factor

    def setMomentumFactor(self, factor):
        """设置动量衰减因子"""
        self._momentum_factor = factor

    def setDragResistance(self, resistance):
        """设置拖动阻力"""
        self._drag_resistance = resistance

    def eventFilter(self, obj, event):
        """事件过滤器，用于处理鼠标事件"""
        # 对于鼠标事件，我们不需要做任何特殊处理，因为QScrollArea已经处理了拖动
        # 我们只需要让事件继续传递
        return False

# 主题器
def theme(color="30,200,150", background="21,21,21", background2="19,19,19", background3="38,38,38"):
    theme = f'''
/* 全局样式 */
* {{
outline: none; /* 去除焦点虚线 */
}}

/* 子界面 背景界面*/
#MusicPlayer_Bottom_Widget,
#Center_set_Widget,
#scrollAreaWidgetContents,
#Center_Homepage_Page_Widget,
#Center_Details_Page_Widget
{{
background-color:rgb({background})
}}

/* 播放栏 */
#Play_Main_Widget
{{
background-color:rgb({background2});
}}

/* 菜单栏 背景界面*/
#Song_Menu_Widget
{{
background-color:rgb({background3})
}}

/* 标题栏 */
#Windows_Widget{{
background-color:rgba(0,0,0,0);
}}



QListWidget {{
background-color: rgba({background}); /* 设置QListWidget的背景色 */
border: none;;
border-radius: 0px;
}}

QListWidget::item {{
background-color: rgba({background},0); /* 设置QListWidgetItem的背景色 */
color:rgb({color}); /* 设置文字颜色 */
padding: 5px; /* 设置每个项的内边距 */
}}

QListWidget::item:selected {{
background-color: rgba({color},0.2); /* 设置选中项的背景色 */
color:rgb({color}); /* 设置选中项的文字颜色 */
}}

QListWidget::item:hover {{
background-color: rgba({color},0.1); /* 设置鼠标悬停时项的背景色 */
color:rgb({color}); /* 设置选中项的文字颜色 */
}}



QScrollBar:vertical {{
border: none; /*无边框*/
background:rgb(0, 0, 0,0); /*透明背景*/
width:5px; /*宽度*/
}}

QScrollBar::handle:vertical {{
background: rgba({color},0.5); /*滑块颜色*/
min-height: 20px; /*手柄最小高度*/
max-height: 20px; /*手柄最大高度*/
margin: 0 0px 0 0px; /*无外边框*/
border-radius: 2px; /*圆角*/
}}
QScrollBar::add-line:vertical {{
height: 0px; /*隐藏增加行*/
}}

QScrollBar::sub-line:vertical {{
height: 0 px; /*隐藏滚动条轨道*/
}}

QScrollBar::sub-page:vertical {{
background: rgba(0, 0, 0, 0); /*透明滚动条轨道*/
}}

QScrollBar::add-page:vertical {{
background: rgba(0, 0, 0, 0); /*透明增加行*/
}}



QSlider {{
background-color: transparent;
}}

/* 滑槽样式 - 细线设计 */
QSlider::groove:horizontal {{
height: 4px;
background: rgba({color}, 0.2);
border-radius: 2px;
}}
/* 加粗的圆形滑块手柄 */
QSlider::handle:horizontal {{
background: rgba(0,0,0,0);
width: 1px;                  /* 加宽手柄 */
}}

/* 滑动区域 */
QSlider::sub-page:horizontal {{
background: rgba({color}, 0.5);
height: 4px;
border-radius: 2px;
}}

QSlider::add-page:horizontal {{
background: rgba({color}, 0.1);
height: 4px;
border-radius: 2px;
}}
'''

    return theme

class TimeMonitorThread(QThread):
    # 信号：发射解析后的时间（单位：秒，类型 float）
    time_updated = pyqtSignal(float)

    def __init__(self):
        super().__init__()
        self._current_time_str = "0:00.000"
        self._running = True

    def run(self):
        try:
            while self._running:
                current_time_sec = self.parse_time()
                if current_time_sec is not None:
                    self.time_updated.emit(current_time_sec)
                self.msleep(1)
        except Exception as e:
            print(f"[TimeMonitorThread] 运行异常: {e}")

    def parse_time(self):
        try:
            mch = match(r'^(\d+):(\d{2})\.(\d{3})$', self._current_time_str.strip())
            if match:
                minutes = int(mch.group(1))
                seconds = int(mch.group(2))
                milliseconds = int(mch.group(3))
                total_seconds = minutes * 60 + seconds + milliseconds / 1000.0
                return total_seconds
            else:
                print(f"[TimeMonitorThread] 时间格式不匹配，当前值: '{self._current_time_str}'")
        except Exception as e:
            print(f"[TimeMonitorThread] 解析时间出错: {e}")
        return None

    def update_time_string(self, time_str):
        self._current_time_str = time_str

    def stop(self):
        self._running = False
        self.wait()

class LyricWidget(QWidget):
    # 新增信号：当歌词行高亮时发送当前高亮的文本
    lyricHighlighted = pyqtSignal(str)  # 发送当前高亮的歌词文本

    def __init__(self, label, scroll_area=None, parent=None):
        super().__init__(parent)
        self.color = "30,200,150"
        self.lyrics = []  # [(时间秒数 float, 歌词 str), ...] - 有翻译的多行歌词
        self.simple_lyrics = []  # [(时间秒数 float, 歌词 str), ...] - 无翻译的单行歌词
        self.current_line = 0
        self._fixed_width = 950
        self._fixed_height = 220
        self.none_sp = 0  # 空白距离
        self.none_sp_init = 10  # 预冲距离
        self.monitor_thread = None
        self.line_height = 50
        self.label_font = label

        # 存储外部传入的滚动区域
        self.external_scroll_area = scroll_area

        self._scroll_anim = None
        self._scale_anim = None
        self._user_is_scrolling = False

        self.NORMAL_FONT_SIZE = 15
        self.HIGHLIGHT_FONT_SIZE = 20

        self.init_ui()

    def init_line(self):
        max_newlines = 0
        for _, text in self.lyrics:
            newline_count = text.count('\n')
            if newline_count > max_newlines:
                max_newlines = newline_count

        if max_newlines == 1:  # 两行歌词
            self.layout.setSpacing(20)
            self.none_sp_init = 18
        elif max_newlines >= 2:  # 3行歌词
            self.layout.setSpacing(30)
            self.none_sp_init = 20
        elif max_newlines >= 3:  # 4行歌词
            self.layout.setSpacing(50)
            self.none_sp_init = 28
        else:  # 包括0和1个换行符的情况
            self.layout.setSpacing(0)
            self.none_sp_init = 15

    def disable_horizontal_scroll_keys(self, scroll_area: QScrollArea):
        """禁用滚动区域的左右方向键功能"""

        def keyPressEvent(event):
            if event.key() in (Qt.Key_Left, Qt.Key_Right, Qt.Key_Up, Qt.Key_Down):
                event.ignore()
            else:
                QScrollArea.keyPressEvent(scroll_area, event)

        scroll_area.keyPressEvent = keyPressEvent

    def init_ui(self):
        # 如果传入了外部滚动区域，则使用它
        self.scroll = self.external_scroll_area
        # 设置滚动区域属性
        self.scroll.setWidgetResizable(False)
        self.scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        vertical_scrollbar = self.scroll.verticalScrollBar()
        vertical_scrollbar.setEnabled(False)

        # 设置固定尺寸（如果外部滚动区域已有尺寸，可以跳过）
        if not self.scroll.size().isValid() or self.scroll.size().isEmpty():
            self.scroll.setFixedSize(self._fixed_width, self._fixed_height)

        # 创建容器
        self.container = QWidget()
        self.container.setStyleSheet("background: transparent; border: none;")
        self.container.setFixedWidth(self.scroll.width())

        # 设置布局
        self.layout = QVBoxLayout(self.container)
        self.layout.setAlignment(Qt.AlignCenter)
        self.layout.setContentsMargins(0, 0, 0, 0)

        # 将容器设置为滚动区域的widget
        self.scroll.setWidget(self.container)

        # 禁用水平滚动键
        self.disable_horizontal_scroll_keys(self.scroll)

        # 如果使用外部滚动区域，需要设置布局来包含它
        if not self.external_scroll_area:
            layout = QVBoxLayout(self)
            layout.addWidget(self.scroll)
            layout.setContentsMargins(0, 0, 0, 0)
        else:
            # 如果使用外部滚动区域，确保LyricWidget的大小与滚动区域匹配
            self.setFixedSize(self.scroll.size())

    def bind_time_label(self):
        if self.monitor_thread:
            self.monitor_thread.stop()
        self.monitor_thread = TimeMonitorThread()
        self.monitor_thread.time_updated.connect(self.update_lyric_position)
        self.monitor_thread.start()

    def update_current_time_str(self, time_str):
        if self.monitor_thread:
            self.monitor_thread.update_time_string(time_str)
        else:
            print("[LyricWidget] 警告：时间监控线程未启动，请先调用 bind_time_monitor()")

    def update_lyric_position(self, current_sec: float):
        try:
            if not self.lyrics:
                return

            new_line = 0
            for i, (time_sec, _) in enumerate(self.lyrics):
                if time_sec <= current_sec:
                    new_line = i
                else:
                    break

            if new_line != self.current_line:
                self.current_line = new_line
                self.highlight_current_line()

        except Exception as e:
            print("update_lyric_position 异常:", e)

    def highlight_current_line(self):
        """高亮当前行，并发送信号"""
        self._highlight_line_internal(self.current_line, is_auto_scroll=True)

    def highlight_line(self, line_number: int):
        """
        手动高亮指定行号的歌词（从0开始），不检查是否越界，强制尝试操作。
        同时滚动到该行，使其位于视口中央。
        """
        self._highlight_line_internal(line_number, is_auto_scroll=True)

    def _highlight_line_internal(self, line_number: int, is_auto_scroll: bool = True):
        """
        内部高亮方法
        Args:
            line_number: 要高亮的行号
            is_auto_scroll: 是否自动滚动到该行（True表示自动滚动，False表示只改变样式）
        """
        try:
            total_lines = self.layout.count()

            # 安全检查
            if line_number < 0 or line_number >= total_lines:
                print(f"调试：line_number={line_number} 越界 [0, {total_lines - 1}]")
                return

            # 强制刷新布局，确保控件位置正确
            self.container.updateGeometry()
            self.container.adjustSize()
            QApplication.processEvents()

            # 获取当前行的歌词文本（优先使用简单歌词，如果没有则使用完整歌词）
            current_lyric_text = ""
            if 0 <= line_number < len(self.simple_lyrics):
                # 使用简单歌词（无翻译版本）
                current_lyric_text = self.simple_lyrics[line_number][1]
            elif 0 <= line_number < len(self.lyrics):
                # 如果没有简单歌词，使用完整歌词
                current_lyric_text = self.lyrics[line_number][1]
                # 如果完整歌词包含换行符，只取第一行
                if '\n' in current_lyric_text:
                    current_lyric_text = current_lyric_text.split('\n')[0]

            # 遍历所有行，设置样式
            for i in range(total_lines):
                item = self.layout.itemAt(i)
                if not item:
                    continue
                label = item.widget()
                if not label:
                    continue

                if i == line_number:  # 高亮指定行
                    label.setStyleSheet(f"font-size: 20px; color: rgba({self.color});"
                                        f"min-height: {self.line_height}px; background-color: rgba(0, 0, 0, 0);")
                else:
                    label.setStyleSheet(f"font-size: 15px; color: rgba({self.color}, 0.5);"
                                        f"min-height: {self.line_height}px; background-color: rgba(0, 0, 0, 0);")

                label.setFont(self.label_font.font())

            # 发送高亮信号（发送简单歌词或无翻译的歌词）
            self.lyricHighlighted.emit(current_lyric_text)

            # 自动滚动到指定行（仅在自动高亮时执行）
            if is_auto_scroll and not self._user_is_scrolling:
                self._scroll_to_line(line_number)

        except Exception as a:
            print(f"[_highlight_line_internal] 异常: {a}, 行号: {line_number}")

    def _scroll_to_line(self, line_number: int):
        """滚动到指定行"""
        try:
            if line_number < 0 or line_number >= self.layout.count():
                return

            current_item = self.layout.itemAt(line_number)
            if not current_item or not current_item.widget():
                return

            current_label = current_item.widget()
            label_geometry = current_label.geometry()
            label_top_in_container = label_geometry.top()
            label_height = label_geometry.height()
            label_center_y = label_top_in_container + label_height // 2

            # Viewport 信息
            viewport = self.scroll.viewport()
            viewport_height = viewport.height()
            viewport_center_y = viewport_height // 2

            # 目标滚动位置
            target_scroll_y = label_center_y - viewport_center_y
            target_scroll_y = max(0, target_scroll_y)

            # 滚动动画
            if self._scroll_anim:
                self._scroll_anim.stop()

            if not hasattr(self, '_scroll_anim') or self._scroll_anim is None:
                self._scroll_anim = QPropertyAnimation(self.scroll.verticalScrollBar(), b"value")
                self._scroll_anim.setEasingCurve(QEasingCurve.OutQuad)
                self._scroll_anim.setDuration(400)

            current_scroll = self.scroll.verticalScrollBar().value()
            self._scroll_anim.setStartValue(current_scroll)
            self._scroll_anim.setEndValue(target_scroll_y)
            self._scroll_anim.start()

        except Exception as e:
            print(f"[_scroll_to_line] 滚动异常: {e}")

    def set_custom_size(self, width, height):
        self._fixed_width = width
        self._fixed_height = height
        if not self.external_scroll_area:
            self.setFixedSize(width, height)
            self.scroll.setFixedSize(width, height)
        self.container.setFixedWidth(width)

    def clear_layout(self):
        while self.layout.count():
            item = self.layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.hide()
                widget.setParent(None)
                widget.deleteLater()

    def get_current_lyric_text(self, use_simple=True) -> str:
        """
        获取当前高亮的歌词文本
        Args:
            use_simple: 是否使用简单歌词（无翻译版本）
        Returns:
            歌词文本
        """
        try:
            if 0 <= self.current_line < len(self.lyrics):
                if use_simple and 0 <= self.current_line < len(self.simple_lyrics):
                    return self.simple_lyrics[self.current_line][1]
                else:
                    return self.lyrics[self.current_line][1]
            return ""
        except Exception as e:
            print(f"[get_current_lyric_text] 异常: {e}")
            return ""

    def get_highlighted_lyric_info(self, use_simple=True) -> tuple:
        """
        获取当前高亮歌词的详细信息（行号，文本，时间）
        Args:
            use_simple: 是否使用简单歌词（无翻译版本）
        Returns:
            (行号, 歌词文本, 时间)
        """
        try:
            if 0 <= self.current_line < len(self.lyrics):
                time_sec = self.lyrics[self.current_line][0]
                if use_simple and 0 <= self.current_line < len(self.simple_lyrics):
                    text = self.simple_lyrics[self.current_line][1]
                else:
                    text = self.lyrics[self.current_line][1]
                return self.current_line, text, time_sec
            return -1, "", 0.0
        except Exception as e:
            print(f"[get_highlighted_lyric_info] 异常: {e}")
            return -1, "", 0.0

    def has_translation(self) -> bool:
        """检查当前歌词是否包含翻译（多行歌词）"""
        try:
            if not self.lyrics:
                return False
            # 检查是否有歌词包含换行符（表示有翻译）
            for _, text in self.lyrics:
                if '\n' in text:
                    return True
            return False
        except Exception as e:
            print(f"[has_translation] 异常: {e}")
            return False

    def get_lyric_pair(self, line_number: int) -> tuple:
        """
        获取指定行的歌词对（原文和翻译）
        Args:
            line_number: 行号
        Returns:
            (原文, 翻译) 如果没有翻译，则翻译为空字符串
        """
        try:
            if 0 <= line_number < len(self.lyrics):
                text = self.lyrics[line_number][1]
                if '\n' in text:
                    parts = text.split('\n')
                    if len(parts) >= 2:
                        return parts[0], parts[1]  # 原文, 翻译
                    else:
                        return text, ""
                else:
                    return text, ""  # 只有原文，没有翻译
            return "", ""
        except Exception as e:
            print(f"[get_lyric_pair] 异常: {e}")
            return "", ""

    def set_lyrics(self, lyrics, color, simple_lyrics=None,model=False):
        # 清空布局
        self.clear_layout()

        self.scroll.hide()

        self.lyrics = lyrics
        self.color = color

        # 设置简单歌词（如果没有提供，则从完整歌词中提取第一行）
        if simple_lyrics is not None:
            self.simple_lyrics = simple_lyrics
        else:
            # 自动从完整歌词中提取简单版本（只取第一行）
            self.simple_lyrics = []
            for time_sec, text in lyrics:
                # 如果有多行，只取第一行；如果没有换行符，直接使用
                simple_text = text.split('\n')[0] if '\n' in text else text
                self.simple_lyrics.append((time_sec, simple_text))

        self.current_line = 0
        self.none_sp = 600

        self.init_line()

        total_height = 0
        for time_sec, text in self.lyrics:
            label = QLabel(text)
            label.setFixedHeight(100)
            label.setStyleSheet(f"font-size: 15px; color: rgba({color}, 0.5);"
                                f"min-height: {self.line_height}px; background-color: rgba(0, 0, 0, 0);")
            label.font_size = 15
            label.setAlignment(Qt.AlignCenter)
            total_height += 50
            total_height += self.layout.spacing()
            self.none_sp += self.none_sp_init

            self.layout.addWidget(label)

            new_font = QFont(self.label_font.font())
            new_font.setPointSize(15)
            label.setFont(new_font)

        # 更新容器尺寸
        self.container.updateGeometry()
        self.container.adjustSize()
        QApplication.processEvents()

        self.container.setFixedHeight(total_height + self.none_sp)
        self.scroll.setStyleSheet("background-color: rgba(0, 0, 0, 0); border: 0px solid rgba(0,0,0,0);")

        self.scroll.show()

        # 高亮第一行并发送信号
        if not model:
            self.highlight_line(0)

def find_item_index_by_text(self, text):
    """
    根据文本查找项的索引
    返回第一个匹配项的索引，未找到返回-1
    """
    items = self.music.music_song_ListWidget.findItems(text, Qt.MatchExactly)
    if items:
        return self.music.music_song_ListWidget.row(items[0])
    return -1