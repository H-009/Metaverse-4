import configparser
import datetime
import os
import re
import json
import shutil
import subprocess
import sys
import threading
from typing import Optional
import requests
from PIL import Image, ImageDraw
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QInputDialog, QPushButton, QLineEdit, QMessageBox, QDialog, QHBoxLayout, QPlainTextEdit, \
    QLabel, QVBoxLayout, QApplication


# 返回读取到的json数据
def read_json(path, son1, son2):
    with open(path, 'r', encoding="UTF-8") as file:
        data = json.load(file)

        data2 = data[son1][son2]
    return data2


# 写入json
def write_json(path, son1, son2, new_value):
    with open(path, 'r+', encoding="UTF-8") as file:
        # 读取原始数据
        data = json.load(file)

        # 修改指定位置的值
        data[son1][son2] = new_value

        # 重置文件指针并写入
        file.seek(0)
        json.dump(data, file, ensure_ascii=False, indent=4)
        file.truncate()

# 读取ini配置文件
def read_ini_config(ini_file_path, section, key):
    """
    读取 ini 配置文件中的某个键值

    参数：
        ini_file_path (str): ini 文件的路径，比如 "config.ini"
        section (str): 节名，比如 "Settings"
        key (str): 键名，比如 "app_name"
        default (any): 如果找不到该键，返回的默认值（可选）

    返回：
        str | None: 找到的配置值，如果找不到则返回 default
    """
    config = configparser.ConfigParser()

    # 检查文件是否存在
    if not os.path.exists(ini_file_path):
        return "None"

    try:
        config.read(ini_file_path, encoding='utf-8')  # 推荐使用 utf-8，避免中文乱码

        # 检查 section 是否存在
        if not config.has_section(section):
            return "None"

        # 检查 key 是否存在
        if not config.has_option(section, key):
            return "None"

        # 获取值
        value = config.get(section, key)
        return value

    except Exception as e:
        print(f"[错误] 读取 ini 文件出错：{e}")
        return "None"

# 切片字符串中第一个数字以及它后面的所有字符
def remove_after_first_number(s: str) -> str:
    """
    去掉字符串中第一个数字以及它后面的所有字符，只保留数字之前的部分

    参数:
        s (str): 输入的字符串，比如 "abc123def"

    返回:
        str: 数字之前的子串，如果没有数字则返回原字符串
    """
    for i, char in enumerate(s):
        if char.isdigit():  # 判断当前字符是否是数字
            return s[:i-1]  # 返回此数字之前的部分
    return s  # 如果没有数字，返回原字符串

# 查找目录中唯一的.exe可执行文件
def find_single_exe(directory):
    exes = [f for f in os.listdir(directory) if f.endswith('.exe')]
    if len(exes) == 1:
        return os.path.join(directory, exes[0])
    else:
        return None

# 计算到今天的天数
def days_since_date(date_str: str) -> int:
    """
    计算给定日期到今天的间隔天数

    参数:
        date_str: 格式为YYYY-MM-DD的日期字符串

    返回:
        间隔天数（正整数）

    异常:
        ValueError: 当日期格式无效或为未来日期时
    """
    try:
        target_date = datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("日期格式错误，请使用YYYY-MM-DD格式")

    today = datetime.datetime.now().date()
    if target_date > today:
        raise ValueError("输入日期不能晚于今天")

    delta = today - target_date
    return delta.days

# 计算到今天的生日
def days_until_birthday(birth_date: str) -> Optional[int]:
    """
    计算距离生日的剩余天数

    参数:
        birth_date: 生日日期，格式为'YYYY-MM-DD'

    返回:
        剩余天数(当天为0)，日期格式错误返回None
    """
    try:
        # 解析输入日期
        year, month, day = map(int, birth_date.split('-'))
        today = datetime.date.today()

        # 计算今年生日
        this_year_bday = datetime.date(today.year, month, day)

        # 如果今年生日已过，计算明年生日
        if this_year_bday < today:
            next_bday = datetime.date(today.year + 1, month, day)
        else:
            next_bday = this_year_bday

        return (next_bday - today).days

    except (ValueError, AttributeError):
        return None

# 返回月日
def extract_month_day(date_str: str) -> Optional[str]:
    """
    从YYYY-MM-DD格式提取月日部分

    参数:
        date_str: 标准日期字符串(YYYY-MM-DD)

    返回:
        "MM-DD"格式字符串，输入无效时返回None
    """
    if not re.match(r'^\d{4}-\d{2}-\d{2}$', date_str):
        return None

    try:
        _, month, day = date_str.split('-')
        # 验证月份和日期的有效性
        if 1 <= int(month) <= 12 and 1 <= int(day) <= 31:
            return f"{month}-{day}"
        return None
    except ValueError:
        return None

# 星座
def get_zodiac_sign(date_str):
    """
    输入格式: YYYY-MM-DD
    返回: (星座名称, 星座日期范围)
    """
    try:
        month_day = tuple(map(int, date_str.split('-')[1:3]))
    except:
        return "日期格式错误，请使用YYYY-MM-DD格式"

    zodiac_dates = [
        ((1, 20), (2, 18), "水瓶座"),
        ((2, 19), (3, 20), "双鱼座"),
        ((3, 21), (4, 19), "白羊座"),
        ((4, 20), (5, 20), "金牛座"),
        ((5, 21), (6, 21), "双子座"),
        ((6, 22), (7, 22), "巨蟹座"),
        ((7, 23), (8, 22), "狮子座"),
        ((8, 23), (9, 22), "处女座"),
        ((9, 23), (10, 23), "天秤座"),
        ((10, 24), (11, 22), "天蝎座"),
        ((11, 23), (12, 21), "射手座"),
        ((12, 22), (1, 19), "摩羯座")
    ]

    for start, end, sign in zodiac_dates:
        if (start <= month_day <= end) or \
           (start[0] > end[0] and (month_day >= start or month_day <= end)):
            return sign

    return "日期无效"

# 返回当前日期
def get_current_date() -> str:
    """返回当前日期的YYYY-MM-DD格式字符串

    Returns:
        str: 格式化的日期字符串，如'2025-08-17'
    """
    return datetime.datetime.now().strftime('%Y-%m-%d')

# 定位
def get_province_by_ip(model):
    try:
        response = requests.get("http://ip-api.com/json/")
        data = response.json()
        if data['status'] == 'success':
            country = data.get('country', '未知国家')
            province = data.get('regionName', '未知省份')  # 英文省份
            city = data.get('city', '未知城市')
            if model == 3:
                return country,province,city
            elif model == 2:
                return country, province
            else:
                return country
        else:
            print("IP定位失败:", data.get('message', '未知错误'))
            return "未知"
    except Exception as e:
        print(f"请求出错: {e}")
    return None

# 定位映射表
def english_to_chinese_province(en_cn,en_name):
    province_map = {
        "China":"中国",
        'Beijing': '北京市',
        'Tianjin': '天津市',
        'Hebei': '河北省',
        'Shanxi': '山西省',
        'NeiMongol': '内蒙古自治区',  # 内蒙古（有时也写作 Inner Mongolia）
        'Liaoning': '辽宁省',
        'Jilin': '吉林省',
        'Heilongjiang': '黑龙江省',
        'Shanghai': '上海市',
        'Jiangsu': '江苏省',
        'Zhejiang': '浙江省',
        'Anhui': '安徽省',
        'Fujian': '福建省',
        'Jiangxi': '江西省',
        'Shandong': '山东省',
        'Henan': '河南省',
        'Hubei': '湖北省',
        'Hunan': '湖南省',
        'Guangdong': '广东省',
        'Guangxi': '广西壮族自治区',
        'Hainan': '海南省',
        'Chongqing': '重庆市',
        'Sichuan': '四川省',
        'Guizhou': '贵州省',
        'Yunnan': '云南省',
        'Tibet': '西藏自治区',  # 或 Xizang（国内标准），但很多国外数据用 Tibet
        'Shaanxi': '陕西省',
        'Gansu': '甘肃省',
        'Qinghai': '青海省',
        'Ningxia': '宁夏回族自治区',
        'Xinjiang': '新疆维吾尔自治区',
        'Taiwan': '台湾省',
        'HongKong': '香港特别行政区',
        'Macao': '澳门特别行政区'
    }
    return province_map.get(en_cn),province_map.get(en_name)

def Box(self,title,text):
    """显示自定义确认对话框‌"""
    self.Box = QMessageBox()

    self.Box.setWindowTitle(title)  # 标题栏文本
    self.Box.setText(text)  # 正文内容
    self.Box.setIcon(QMessageBox.Warning)  # 设置警告图标‌

    confirm_btn = self.Box.addButton("是", QMessageBox.YesRole)
    cancel_btn = self.Box.addButton("否", QMessageBox.NoRole)
    self.Box.setDefaultButton(cancel_btn)  # 默认选中安全选项‌


    self.Box.exec_()  # 模态显示对话框

    if self.Box.clickedButton() == confirm_btn:
        return True
    else:
        return False

# 输入框消息框
def Rename_Input(widget, title, text, current_name=""):
    input_dialog = QInputDialog(widget)

    # 基础配置
    input_dialog.setWindowTitle(title)
    input_dialog.setLabelText(text)
    input_dialog.setTextValue(current_name)
    input_dialog.setInputMode(QInputDialog.TextInput)

    # 获取对话框内部组件引用
    line_edit = input_dialog.findChild(QLineEdit)
    ok_button = input_dialog.findChild(QPushButton, "okButton")
    cancel_button = input_dialog.findChild(QPushButton, "cancelButton")

    # 样式表增强
    input_dialog.setStyleSheet(f"""
    /* 主窗口样式 */
    QInputDialog {{
        background-color: rgb(84,84,84);
        font-family: "SimHei";
        font-size: 14pt;
    }}

    /* 输入框样式 */
    QLineEdit {{
        font-family: "SimHei";
        font-size: 14pt;
        min-width: 250px;
        min-height: 30px;
        border-radius: 5px;
        color: rgb(148,148,148);
        selection-color: rgba(84,84,84);
        selection-background-color: rgba(148,148,148);
        border: 2px solid rgb(148, 148, 148);
        font-size: 12pt;
        padding: 5px;
    }}

    /* 按钮基础样式 */
    QPushButton {{
        font-family: "SimHei";
        font-size: 14pt;
        min-width: 80px;
        min-height: 30px;
        background-color: rgb(84,84,84);
        color: rgb(148,148,148);
        border-radius: 5px;
        border: 2px solid rgb(148, 148, 148);
        font-size: 12pt;
        margin: 5px;
    }}
    /* 按钮按下效果 */
    QPushButton:pressed {{
        background-color:rgb(148,148,148);
        color:rgb(84,84,84)
    }}

    /* 标签样式 */
    QLabel {{
        font-family: "SimHei";
        font-size: 14pt;
        color: rgb(148,148,148);
        background-color: transparent;
        font-size: 12pt;
        qproperty-alignment: AlignCenter;
    }}
    """)

    # 手动调整布局间距
    if line_edit and ok_button and cancel_button:
        layout = input_dialog.layout()
        if layout:
            layout.setContentsMargins(20, 20, 20, 20)
            layout.setSpacing(15)

    if input_dialog.exec() == QInputDialog.Accepted:
        new_name = input_dialog.textValue().strip()
        if new_name:
            return new_name
    return None

# 多行输入框
def Rename_Input_MultiLine(parent_widget, title, label_text, current_text=""):
    """
    自定义多行输入对话框
    :param parent_widget: 父窗口
    :param title: 对话框标题
    :param label_text: 提示文本，如 "请输入新名称："
    :param current_text: 输入框默认文本
    :return: 用户输入的内容（多行文本，已去除首尾空格），如果取消则为 None
    """

    dialog = QDialog(parent_widget)
    dialog.setWindowTitle(title)
    dialog.setFixedSize(450, 350)  # 宽一点，支持多行
    dialog.setStyleSheet("""
        QDialog {
            background-color: rgb(84, 84, 84);
            color: rgb(148, 148, 148);
            font-family: "SimHei";
            font-size: 14pt;
        }

        QPlainTextEdit {
            background-color: rgb(84, 84, 84);
            color: rgb(148, 148, 148);
            border: 2px solid rgb(148, 148, 148);
            border-radius: 5px;
            font-family: "SimHei";
            font-size: 12pt;
            padding: 8px;
            min-height: 120px;
            selection-color: rgba(84,84,84);
            selection-background-color: rgba(148,148,148);
        }

        QPushButton {
            background-color: rgb(84, 84, 84);
            color: rgb(148, 148, 148);
            border: 2px solid rgb(148, 148, 148);
            border-radius: 5px;
            font-family: "SimHei";
            font-size: 14pt;
            min-width: 80px;
            min-height: 30px;
            margin: 5px;
        }

        QPushButton:hover {
            background-color: rgb(100, 100, 100);
        }

        QPushButton:pressed {
            background-color: rgb(148, 148, 148);
            color: rgb(84, 84, 84);
        }

        QLabel {
            qproperty-alignment: AlignCenter;
            font-family: "SimHei";
            font-size: 14pt;
            color: rgb(148, 148, 148);
            background-color: transparent;
        }
    """)

    layout = QVBoxLayout(dialog)

    # 标签
    label = QLabel(label_text)
    layout.addWidget(label)

    # 多行文本框
    text_edit = QPlainTextEdit(current_text)
    text_edit.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)  # 禁用垂直滚动条
    layout.addWidget(text_edit)

    # 按钮布局
    button_layout = QHBoxLayout()

    ok_button = QPushButton("确定")
    cancel_button = QPushButton("取消")

    button_layout.addWidget(ok_button)
    button_layout.addWidget(cancel_button)

    layout.addLayout(button_layout)

    # 结果变量
    result_text = None

    def on_ok():
        nonlocal result_text
        result_text = text_edit.toPlainText().strip()  # 获取多行文本并去除首尾空格
        dialog.accept()

    def on_cancel():
        dialog.reject()

    ok_button.clicked.connect(on_ok)
    cancel_button.clicked.connect(on_cancel)

    if dialog.exec_() == QDialog.Accepted:
        return result_text
    else:
        return None

# 经验计算机
class ExperienceCalculator:
    def __init__(self):
        self.exp_table = {
            1: 100, 2: 300, 3: 500, 4: 700, 5: 1000,
            6: 1300, 7: 1500, 8: 1700, 9: 2000, 10: 2500,
            11: 2800, 12: 3500 ,13: 4000, 14: 5000 ,15:7000
        }
        # 从11级开始，每级升级都固定需要 6000 经验
        self.level_cap = 16  # 从这一级开始，固定经验需求

    def calculate(self, current_level: int, current_exp: int, add_exp: int) -> tuple:
        total_exp = current_exp + add_exp
        new_level = current_level
        new_exp = total_exp

        if current_level < self.level_cap:
            required_exp = self.exp_table.get(current_level, 0)
            while new_level < self.level_cap and new_exp >= required_exp:
                new_exp -= required_exp
                new_level += 1
                required_exp = self.exp_table.get(new_level, 0)
        else:
            # 从11级开始，每级都固定需要 6000 经验
            required_exp = 10000
            while new_exp >= required_exp:
                new_exp -= required_exp
                new_level += 1

        # 下一级所需经验
        if new_level < self.level_cap:
            next_required = self.exp_table.get(new_level, 0)
        elif new_level >= self.level_cap:
            next_required = 10000  # 11级及以后固定6000
        else:
            next_required = 0

        return new_level, new_exp, next_required

def replace_slash_with_backslash(path: str) -> str:
    """
    将字符串中的所有正斜杠 '/' 替换为反斜杠 '\\'

    :param path: 输入的路径字符串，例如 "C:/Users/Test/file.txt"
    :return: 替换后的字符串，例如 "C:\\Users\\Test\\file.txt"
    """
    return path.replace('/', '\\')

# 圆角图片
def add_rounded_corners(image_path, out_path,radius=100):

    # 打开原始图片
    image = Image.open(image_path)
    mask = Image.new('L', image.size, 0)
    draw = ImageDraw.Draw(mask)

    # 画一个圆角矩形作为遮罩
    left_upper = (0, 0)
    right_lower = image.size
    draw.rounded_rectangle([left_upper, right_lower], radius, fill=255)

    # 将原始图片和遮罩合并，得到圆角图片
    image.putalpha(mask)

    # 保存结果
    image.save(out_path, format='PNG')

# 统资源管理器打开指定路径
def open_in_explorer(path):
    """
    用系统资源管理器打开指定路径
    :param path: 要打开的目录/文件路径（需确保路径存在）
    :return: bool 是否成功打开
    """
    try:
        if os.path.isfile(path):
            # Windows下选中文件而非仅打开目录
            os.system(f'explorer /select,"{os.path.abspath(path)}"')
        else:
            os.startfile(os.path.abspath(path))
    except Exception as e:
        print(f"打开失败: {e}")
        return False

# 线程删除文件夹
def delete_folder_contents_in_thread(folder_path: str, self):
    Box = QMessageBox()
    Box.setWindowTitle("删除提示")
    Box.setText("全部库程序删除完成后自动关闭")
    Box.setIcon(QMessageBox.Information)
    Box.exec_()
    def _delete_contents():
        try:
            for item_name in os.listdir(folder_path):
                item_path = os.path.join(folder_path, item_name)
                try:
                    if os.path.isfile(item_path) or os.path.islink(item_path):
                        os.remove(item_path)
                        print(f"[线程] 已删除文件: {item_path}")
                    elif os.path.isdir(item_path):
                        shutil.rmtree(item_path)
                        print(f"[线程] 已删除子文件夹: {item_path}")
                except Exception as e:
                    print(f"[线程] 删除 {item_path} 出错: {e}")

            print(f"[线程] 文件夹内容已清空，根目录保留: {folder_path}")
            self.app.quit()

        except Exception as e:
            print(f"[线程] 清空文件夹内容出错: {e}")
            sys.exit()


    thread = threading.Thread(target=_delete_contents, daemon=True)
    thread.start()

# 线程删除文件夹 无UI
def delete_folder_contents_in_thread2(folder_path: str):
    def _delete_contents():
        try:
            for item_name in os.listdir(folder_path):
                item_path = os.path.join(folder_path, item_name)
                try:
                    if os.path.isfile(item_path) or os.path.islink(item_path):
                        os.remove(item_path)
                        print(f"[线程] 已删除文件: {item_path}")
                    elif os.path.isdir(item_path):
                        shutil.rmtree(item_path)
                        print(f"[线程] 已删除子文件夹: {item_path}")
                except Exception as e:
                    print(f"[线程] 删除 {item_path} 出错: {e}")

            print(f"[线程] 文件夹内容已清空，根目录保留: {folder_path}")

        except Exception as e:
            print(f"[线程] 清空文件夹内容出错: {e}")


    thread = threading.Thread(target=_delete_contents, daemon=True)
    thread.start()

def copy_file_to_folder(source_file_path: str, target_folder_path: str):
    """
    将一个文件复制到目标文件夹中（保留原文件名）

    :param source_file_path: 源文件路径，例如 "C:/Users/Test/Desktop/photo.jpg"
    :param target_folder_path: 目标文件夹路径，例如 "C:/Users/Test/Documents/Backup/"
    :return: 返回复制后的完整目标文件路径，例如 "C:/Users/Test/Documents/Backup/photo.jpg"
    :raises FileNotFoundError: 如果源文件不存在，或不是文件
    :raises NotADirectoryError: 如果目标路径不是文件夹
    :raises Exception: 其它复制错误（比如权限不足、路径无效等）
    """
    # 标准化路径（统一斜杠，解析 ~ 等）
    source_file_path = os.path.normpath(source_file_path)
    target_folder_path = os.path.normpath(target_folder_path)

    # 检查源文件是否存在，且是一个文件
    if not os.path.exists(source_file_path):
        raise FileNotFoundError(f"源文件不存在: {source_file_path}")
    if not os.path.isfile(source_file_path):
        raise ValueError(f"源路径不是文件: {source_file_path}")

    # 检查目标路径是否存在，且是一个文件夹
    if not os.path.exists(target_folder_path):
        raise FileNotFoundError(f"目标文件夹不存在: {target_folder_path}")
    if not os.path.isdir(target_folder_path):
        raise NotADirectoryError(f"目标路径不是文件夹: {target_folder_path}")

    # 获取源文件名（比如 photo.jpg）
    file_name = os.path.basename(source_file_path)

    # 拼接目标文件的完整路径（目标文件夹 + 文件名）
    target_file_path = os.path.join(target_folder_path, file_name)

    # 执行复制（推荐用 copy2，可保留元数据如修改时间）
    shutil.copy2(source_file_path, target_file_path)

    print(f"✅ 文件已复制: {source_file_path} -> {target_file_path}")
    return target_file_path

def copy_file_to_desktop(source_file_path: str):
    """
    将一个文件复制到当前用户的桌面文件夹中（保留原文件名）

    :param source_file_path: 源文件路径，例如 "C:/Users/Test/Desktop/photo.jpg"
    :return: 返回复制后的完整目标文件路径，例如 "C:/Users/Test/Desktop/photo.jpg"
    :raises FileNotFoundError: 如果源文件不存在，或不是文件
    :raises Exception: 其它复制错误（比如权限不足、路径无效等）
    """
    # 标准化路径（统一斜杠，解析 ~ 等）
    source_file_path = os.path.normpath(source_file_path)

    # 检查源文件是否存在，且是一个文件
    if not os.path.exists(source_file_path):
        raise FileNotFoundError(f"源文件不存在: {source_file_path}")
    if not os.path.isfile(source_file_path):
        raise ValueError(f"源路径不是文件: {source_file_path}")

    # 获取当前用户的桌面路径
    desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")

    # 检查桌面路径是否存在（通常是存在的，但为了健壮性可以检查）
    if not os.path.exists(desktop_path):
        raise NotADirectoryError(f"桌面路径不存在: {desktop_path}")
    if not os.path.isdir(desktop_path):
        raise NotADirectoryError(f"桌面路径不是一个文件夹: {desktop_path}")

    # 获取源文件名（比如 photo.jpg）
    file_name = os.path.basename(source_file_path)

    # 拼接目标文件的完整路径（桌面路径 + 文件名）
    target_file_path = os.path.join(desktop_path, file_name)

    # 执行复制（推荐用 copy2，可保留元数据如修改时间）
    shutil.copy2(source_file_path, target_file_path)

    print(f"✅ 文件已复制到桌面: {source_file_path} -> {target_file_path}")
    return target_file_path

def replace_file_to_folder(source_file_path: str, target_folder_path: str):
    """
    将一个文件复制到目标文件夹中（保留原文件名，如果文件存在则替换）

    :param source_file_path: 源文件路径，例如 "C:/Users/Test/Desktop/photo.jpg"
    :param target_folder_path: 目标文件夹路径，例如 "C:/Users/Test/Documents/Backup/"
    :return: 返回复制后的完整目标文件路径，例如 "C:/Users/Test/Documents/Backup/photo.jpg"
    :raises FileNotFoundError: 如果源文件不存在，或目标文件夹不存在
    :raises ValueError: 如果源路径不是文件
    :raises NotADirectoryError: 如果目标路径不是文件夹
    :raises Exception: 其它复制错误（比如权限不足、路径无效等）
    """
    # 标准化路径（统一斜杠，解析 ~ 等）
    source_file_path = os.path.normpath(source_file_path)
    target_folder_path = os.path.normpath(target_folder_path)

    # 检查源文件是否存在，且是一个文件
    if not os.path.exists(source_file_path):
        raise FileNotFoundError(f"源文件不存在: {source_file_path}")
    if not os.path.isfile(source_file_path):
        raise ValueError(f"源路径不是文件: {source_file_path}")

    # 检查目标文件夹是否存在，且是一个文件夹
    if not os.path.exists(target_folder_path):
        raise FileNotFoundError(f"目标文件夹不存在: {target_folder_path}")
    if not os.path.isdir(target_folder_path):
        raise NotADirectoryError(f"目标路径不是文件夹: {target_folder_path}")

    # 获取源文件名（比如 photo.jpg）
    file_name = os.path.basename(source_file_path)

    # 拼接目标文件的完整路径（目标文件夹 + 文件名）
    target_file_path = os.path.join(target_folder_path, file_name)

    # 执行复制（使用 copy2 可保留元数据如修改时间，如果文件存在会直接替换）
    shutil.copy2(source_file_path, target_file_path)

    print(f"✅ 文件已复制/替换: {source_file_path} -> {target_file_path}")
    return target_file_path

# 复制到粘贴板
def copy_to_clipboard_qt(text: str):
    app = QApplication.instance()  # 获取当前已存在的 QApplication
    if not app:
        raise RuntimeError("需要在 PyQt 应用程序环境中运行此函数")

    clipboard = app.clipboard()
    clipboard.setText(text)
    print(f"✅ 已通过 PyQt 将文本复制到剪贴板: '{text}'")


def get_absolute_path(relative_path: str) -> str:
    """
    接收一个相对路径，返回它对应的完整绝对路径

    :param relative_path: 相对路径，例如 "./data/file.txt" 或 "../docs/readme.md"
    :return: 对应的绝对路径，例如 "C:\\Users\\You\\project\\data\\file.txt"
    """
    # 使用 os.path.abspath 自动转换为绝对路径，并解析 . / ..
    absolute_path = os.path.abspath(relative_path)
    return absolute_path
