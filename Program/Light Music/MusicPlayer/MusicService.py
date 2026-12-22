import struct
import json
import logging
import os
import shutil
import re
import sys
import traceback
import ctypes
from typing import Union, Optional, List
from collections import defaultdict

from PyQt5.QtCore import Qt, QEvent, QObject, pyqtSignal, QPoint, QRectF, QTimer
from PyQt5.QtGui import QMouseEvent, QKeySequence, QFont, QPixmap, QPainterPath, QPainter, QRegion, QColor, QBrush,QLinearGradient, QPen, QTransform
from PyQt5.QtWidgets import QListWidget, QPushButton, QScrollArea, QSlider, QShortcut, QApplication, QWidget, \
    QGraphicsDropShadowEffect

from mutagen import File,MutagenError
from mutagen.mp3 import MP3
from mutagen.id3 import ID3, USLT, SYLT,APIC
import io

from PIL import Image

#返回无mp3后缀字符串
def remove_mp3_extension(filename):
    """
    去除字符串中的.mp3后缀

    参数:
    filename (str): 格式为XXX.mp3的字符串

    返回:
    str: 去掉.mp3后缀的字符串
    """
    # 检查字符串是否以.mp3结尾
    if filename.endswith('.mp3'):
        # 返回去掉.mp3后缀的字符串
        return filename[:-4]
    elif filename.endswith('.MP3'):
        # 返回去掉.mp3后缀的字符串
        return filename[:-4]
    else:
        # 如果字符串不是以.mp3结尾，则返回原字符串
        # 或者你可以选择抛出一个异常或进行其他处理
        return filename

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
            frame_header = struct.unpack('>4sI2s', frame_header_bin)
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
    # 确保输入是整数
    if not isinstance(minutes, int):
        raise ValueError("Input must be an integer")

    # 计算小时和剩余的分钟
    hours = minutes // 60
    remaining_minutes = minutes % 60

    # 格式化分钟数为 X:XX 形式
    formatted_minutes = f"{hours}:{remaining_minutes:02d}"

    return formatted_minutes

#格式化时间戳字符串
def format_seconds(seconds_str: str) -> str:
    try:
        seconds = int(seconds_str)
    except ValueError:
        return "0秒"

    if seconds < 60:
        return f"{seconds}秒"
    elif 60 <= seconds < 3600:
        return f"{seconds // 60}分钟"
    else:
        hours = seconds // 3600
        return f"{hours}小时"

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

# 读取JSON 全读
def json_all_read(source):
    """
    读取JSON全部数据
    """
    with open(source, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data

# 读取json
def json_read(source: Union[str, dict], key_path: str, default=None):
    """
    通过键路径从JSON文件或字典中提取值
    :param source: JSON文件路径或字典对象
    :param key_path: 键路径（支持嵌套如"user.address.city"）
    :param default: 键不存在时返回的默认值
    :return: 匹配的值或默认值
    """
    try:
        # 处理文件路径或直接传入的字典
        data = source if isinstance(source, dict) else json.load(open(source))

        # 分割嵌套路径
        keys = key_path.split('.')
        value = data

        # 递归查找嵌套键
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default

        return value
    except (FileNotFoundError, json.JSONDecodeError, AttributeError):
        return default

# 写入json
def json_write(target: Union[str, dict], key_path: str, value, create_missing: bool = True):
    """
    通过键路径向JSON文件或字典中写入值
    :param target: JSON文件路径或字典对象
    :param key_path: 键路径（支持嵌套如"user.address.city"）
    :param value: 要写入的值
    :param create_missing: 是否自动创建缺失的中间键（默认为True）
    :return: 成功返回True，失败返回False
    """
    try:
        # 处理文件路径或直接传入的字典
        if isinstance(target, str):
            try:
                with open(target, 'r') as f:
                    data = json.load(f)
            except FileNotFoundError:
                data = {}
        else:
            data = target.copy() if target else {}

        # 分割嵌套路径
        keys = key_path.split('.')
        current = data

        # 遍历到倒数第二个键
        for key in keys[:-1]:
            if key not in current and create_missing:
                current[key] = {}
                current = current[key]
            elif isinstance(current, dict) and key in current:
                current = current[key]
            else:
                return False

        # 设置最终键的值
        last_key = keys[-1]
        current[last_key] = value

        # 如果是文件路径，写回文件
        if isinstance(target, str):
            with open(target, 'w') as f:
                json.dump(data, f, indent=4)

        return True
    except (TypeError, PermissionError, json.JSONDecodeError):
        return False

#读取AMC配置文件
def amc_read(path):
    with open (path,'r',encoding="UTF-8") as file:
        data = file.read()

    return data

#写入AMC配置文件
def amc_write(path,data):
    with open (path,'w',encoding="UTF-8") as file:
        file.write(data)

#读取AMS统计文件
def ams_read(path):
    with open (path,'r') as file:
        data = file.read()

    return data

#写入AMS统计文件
def ams_write(path,data):
    with open (path,'w') as file:
        file.write(data)

#AMS整数化处理
def process_ams_file(ams_path, b):
    with open(ams_path, 'r', encoding='utf-8') as file:
        a = file.read()

    with open(ams_path, 'w', encoding='utf-8') as f:
        a = int(a)+b
        f.write(str(a))

def delete_file(
        file_path: Union[str, os.PathLike],
        logger: Optional[logging.Logger] = None,
        raise_errors: bool = False
) -> bool:
    """
    安全删除指定路径的文件

    Args:
        file_path: 要删除的文件路径(字符串或PathLike对象)
        logger: 可选的日志记录器对象
        raise_errors: 是否抛出异常(False时仅返回False)

    Returns:
        bool: 是否成功删除(文件不存在视为成功)

    """
    try:
        if not os.path.exists(file_path):
            if logger:
                logger.debug(f"文件不存在，无需删除: {file_path}")
            return True

        if not os.path.isfile(file_path):
            if logger:
                logger.error(f"路径不是文件: {file_path}")
            if raise_errors:
                raise ValueError(f"路径不是文件: {file_path}")
            return False

        os.remove(file_path)

        # 验证是否删除成功
        if os.path.exists(file_path):
            if logger:
                logger.error(f"文件删除失败: {file_path}")
            if raise_errors:
                raise RuntimeError(f"文件删除失败: {file_path}")
            return False

        if logger:
            logger.info(f"文件已删除: {file_path}")
        return True

    except PermissionError as e:
        if logger:
            logger.error(f"权限不足，无法删除文件 {file_path}: {str(e)}")
        if raise_errors:
            raise
        return False

    except Exception as e:
        if logger:
            logger.error(f"删除文件时发生意外错误 {file_path}: {str(e)}", exc_info=True)
        if raise_errors:
            raise
        return False

def delete_folder(folder_path):
    try:
        """删除文件夹及其所有内容

        参数:
            folder_path (str): 要删除的文件夹路径
        """
        if os.path.exists(folder_path):
            shutil.rmtree(folder_path)
            print(f"成功删除文件夹: {folder_path}")
        else:
            print(f"文件夹不存在: {folder_path}")
    except Exception as a:
        print(a)

#获取文件夹中第一个文件
def get_first_filename(folder_path: str):
    """
    获取指定文件夹中的第一个文件名称

    Args:
        folder_path: 目标文件夹路径

    Returns:
        str: 第一个文件的完整名称（含后缀）
        None: 文件夹不存在或没有文件时返回空
    """
    # 路径有效性校验‌:ml-citation{ref="1" data="citationList"}
    if not os.path.exists(folder_path) or not os.path.isdir(folder_path):
        return None

    try:
        # 获取目录下所有条目‌:ml-citation{ref="3,7" data="citationList"}
        entries = os.listdir(folder_path)

        # 遍历条目寻找第一个文件‌:ml-citation{ref="3,7" data="citationList"}
        for entry in entries:
            full_path = os.path.join(folder_path, entry)
            if os.path.isfile(full_path):  # 严格判断文件类型‌:ml-citation{ref="7" data="citationList"}
                return entry  # 返回文件名部分‌:ml-citation{ref="4" data="citationList"}

        return None  # 无文件时返回空
    except PermissionError:
        return None

#获取文件夹中第一个文件夹
def get_first_subdirectory(folder_path: str):
    """
    获取指定目录下的第一个子目录名称

    特性：
    - 自动过滤文件和非目录条目‌:ml-citation{ref="2,4" data="citationList"}
    - 条目名称按字母序排列‌:ml-citation{ref="2,8" data="citationList"}
    - 空目录或无效路径返回None‌:ml-citation{ref="1,7" data="citationList"}

    参数：
    folder_path: 目标目录绝对路径

    返回：
    str: 首个子目录名称（不含路径）
    None: 无子目录或路径无效时返回
    """
    # 路径有效性校验‌:ml-citation{ref="1,7" data="citationList"}
    if not os.path.exists(folder_path) or not os.path.isdir(folder_path):
        return None

    try:
        # 获取排序后的目录条目‌:ml-citation{ref="2,8" data="citationList"}
        entries = sorted(os.listdir(folder_path))

        for entry in entries:
            full_path = os.path.join(folder_path, entry)
            # 严格判断目录类型‌:ml-citation{ref="4,8" data="citationList"}
            if os.path.isdir(full_path):
                return entry
        return None
    except PermissionError:
        return None

#获取文件夹下的mp3文件
def get_all_files(path):

    """
    接收一个文件夹路径，返回该文件夹中所有MP3文件的名称列表（不包括路径）。

    :param path: 文件夹路径
    :return: MP3文件名称列表
    """
    mp3_files = []

    # 遍历文件夹中的所有文件和子文件夹
    for root, dirs, files in os.walk(path):
        # 遍历文件列表
        for file in files:
            # 检查文件扩展名是否为.mp3（不区分大小写）
            if file.lower().endswith('.mp3'):
                # 将文件名（不包括路径）添加到列表中
                mp3_files.append(file)

    return mp3_files

def toggle_buttons(button_list: List[QPushButton], disable_button: QPushButton):
    """
    禁用指定的按钮，同时启用列表中的其他所有按钮

    参数:
        button_list: QPushButton对象列表
        disable_button: 需要禁用的QPushButton对象
    """
    for btn in button_list:
        if btn is disable_button:
            btn.setEnabled(False)
        else:
            btn.setEnabled(True)

def disable_button_keyboard_capture(widget):
    """
    递归禁用widget及其子控件中的QPushButton键盘捕捉能力
    参数:
        widget: QWidget及其子类实例
    特性:
        1. 仅影响QPushButton及其子类
        2. 保留其他控件的键盘交互能力
        3. 自动跳过非按钮控件
    """
    if not hasattr(widget, 'findChildren'):
        return

    # 递归处理所有按钮
    for button in widget.findChildren(QPushButton):
        button.setFocusPolicy(Qt.NoFocus)
        button.clearFocus()

def install_slider_filter(slider):
    """
    禁用滑动条方向键响应
    :param slider:
    :return:
    """
    def eventFilter(obj, event):
        if event.type() == QEvent.KeyPress:
            if event.key() in (Qt.Key_Left, Qt.Key_Right, Qt.Key_Up, Qt.Key_Down):
                return True
        return False
    slider.installEventFilter(slider)
    slider.eventFilter = eventFilter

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
    """使滑动条支持点击跳转功能"""

    class ClickableSlider(QSlider):
        def mousePressEvent(self, event: QMouseEvent):
            if event.button() == Qt.LeftButton:
                value = self._pos_to_value(event.pos())
                self.setValue(value)
            super().mousePressEvent(event)

        def _pos_to_value(self, pos: QPoint) -> int:
            """将点击位置转换为滑动条值"""
            if self.orientation() == Qt.Horizontal:
                ratio = pos.x() / self.width()
            else:
                ratio = (self.height() - pos.y()) / self.height()  # 垂直方向从下到上计算
            return int(self.minimum() + ratio * (self.maximum() - self.minimum()))

    # 动态替换原始滑动条的类（需确保父控件允许修改）
    slider.__class__ = ClickableSlider

def copy_file(file_path, target_path):
    """
    将文件从 file_path 复制到 target_path。

    参数:
        file_path (str): 要复制的文件的路径。
        target_path (str): 目标路径，可以是文件夹或文件的完整路径。

    如果 target_path 是文件夹，则文件将被复制到该文件夹内，并保持原名。
    如果 target_path 是文件的完整路径，则文件将被复制并重命名为该路径指定的名称。
    """
    try:
        # 检查源文件是否存在
        if not os.path.isfile(file_path):
            raise FileNotFoundError(f"指定的文件不存在: {file_path}")

        # 处理目标路径类型
        if os.path.isdir(target_path):
            # 如果是文件夹，拼接保留原文件名的新路径
            target_file_path = os.path.join(target_path, os.path.basename(file_path))
        else:
            # 如果是文件路径，直接使用目标路径
            target_file_path = target_path

        # 执行文件复制（保留元数据）
        shutil.copy2(file_path, target_file_path)

    except Exception as e:
        print(f"复制文件时发生错误: {e}")

def bind_key_to_slot(widget, slot_function, key_sequence):
    """
    为指定的widget绑定一个快捷键，禁用自动重复功能。
    """
    shortcut = QShortcut(QKeySequence(key_sequence), widget)
    shortcut.setAutoRepeat(False)  # 关键设置，禁用自动重复
    shortcut.activated.connect(slot_function)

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
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
            scale = ctypes.windll.shcore.GetScaleFactorForDevice(0) / 100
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
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
            scale = ctypes.windll.shcore.GetScaleFactorForDevice(0) / 100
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
    从MP3文件中提取歌词并解析为时间戳-歌词列表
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
        time_pattern = re.compile(r'\[(-?\d{2})[:.](-?\d{2})[:.](-?\d{1,3})')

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
        timestamp_pattern = re.compile(r'^\[\d+:\d{2}\.\d{2}\]')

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
        tb = traceback.extract_tb(sys.exc_info()[2])
        line_number = tb[-1].lineno if tb else '未知'
        print(f"提取歌词函数发生错误: {e}, 所在行: {line_number}")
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
        self.main_window.paintEvent = self._paint_event
        self.main_window.resizeEvent = self._resize_event

        # 延迟更新窗口区域
        QTimer.singleShot(10, self._update_window_region)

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

    def _update_window_region(self):
        """更新窗口区域以实现圆角（可选）"""
        # 对于阴影效果，可以不需要设置窗口mask
        # 或者根据需要调整
        pass

    def _paint_event(self, event):
        """自定义绘制事件"""
        # 对于阴影效果，主窗口背景应该是透明的
        # 这里只需要确保内容区域正确绘制
        painter = QPainter(self.main_window)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.main_window.rect(), Qt.transparent)
        painter.end()

        # 调用原始的paintEvent（如果有）
        if (hasattr(self.main_window, '_original_paint_event') and
                self.main_window._original_paint_event is not None):
            self.main_window._original_paint_event(event)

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
def get_mp3_cover(mp3_path, corner_radius=10):
    """
    提取MP3封面并返回QPixmap对象，支持圆角效果
    兼容 ID3v2和旧版ID3v1，提供多重加载保障

    参数:
        mp3_path: MP3文件路径
        corner_radius: 圆角半径，默认为10像素，设为0则无圆角

    返回:
        成功返回带圆角的QPixmap对象，失败返回空的QPixmap对象（而非None）
    """

    def _apply_rounded_corners(pixmap, corner_radius):
        """
        为QPixmap添加圆角效果
        """
        if corner_radius <= 0 or pixmap.isNull():
            return pixmap

        try:
            # 创建与原图相同大小的透明画布
            rounded_pixmap = QPixmap(pixmap.size())
            rounded_pixmap.fill(Qt.transparent)

            # 创建QPainter进行绘制，开启抗锯齿
            painter = QPainter(rounded_pixmap)
            painter.setRenderHint(QPainter.Antialiasing, True)
            painter.setRenderHint(QPainter.SmoothPixmapTransform, True)

            # 创建圆角矩形路径
            path = QPainterPath()
            rect = QRectF(0, 0, pixmap.width(), pixmap.height())
            path.addRoundedRect(rect, corner_radius, corner_radius)

            # 设置裁剪区域并绘制图片
            painter.setClipPath(path)
            painter.drawPixmap(0, 0, pixmap)
            painter.end()

            return rounded_pixmap

        except Exception as e:
            print(f"圆角处理失败: {str(e)}")
            return pixmap  # 失败时返回原始图片

    try:
        # 尝试多种方式读取ID3标签
        tags = None
        try:
            tags = ID3(mp3_path)
        except MutagenError:
            try:
                tags = ID3(mp3_path, translate=False)
            except Exception as e:
                print(f"读取ID3标签失败: {str(e)}")
                return QPixmap()

        if not tags:
            return QPixmap()

        # 查找所有封面图片
        covers = []
        for tag in tags.values():
            if isinstance(tag, APIC):
                covers.append(tag)

        if not covers:
            return QPixmap()

        # 优先选择正面封面(类型3)
        selected_cover = None
        for cover in covers:
            if cover.type == 3:
                selected_cover = cover
                break
        if not selected_cover:
            selected_cover = covers[0]

        # 处理封面数据
        img_data = selected_cover.data

        # 方法1: 直接加载
        pixmap = QPixmap()
        if pixmap.loadFromData(img_data):
            return _apply_rounded_corners(pixmap, corner_radius)

        # 方法2: 使用PIL转换格式后加载（兼容更多图片格式）
        try:
            img = Image.open(io.BytesIO(img_data))

            # 处理不同的图片模式
            if img.mode in ('P', 'L'):
                img = img.convert('RGB')
            elif img.mode != 'RGBA':
                img = img.convert('RGBA')

            # 保存为PNG格式
            img_byte_arr = io.BytesIO()
            img.save(img_byte_arr, format='PNG', quality=95)
            img_data_png = img_byte_arr.getvalue()

            # 重新加载
            if pixmap.loadFromData(img_data_png, 'PNG'):
                return _apply_rounded_corners(pixmap, corner_radius)

        except Exception as pil_error:
            print(f"PIL处理失败: {str(pil_error)}")

        # 所有方法都失败时返回空的QPixmap
        return QPixmap()

    except Exception as e:
        print(f"封面提取失败: {str(e)}")
        return QPixmap()

