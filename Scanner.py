import os
import win32com.client


def find_folders_with_config(root_dir, config_files=None):
    """
    在给定的根目录下，查找所有一级子文件夹，只要满足以下任意一个条件：

    条件1：该子文件夹的根目录下存在config_files列表中的任意一个文件
    条件2：该子文件夹下存在 Data 文件夹，且 Data 文件夹里存在config_files列表中的任意一个文件

    只要满足其中任意一个条件，该子文件夹就会被选中

    参数:
        root_dir (str): 要搜索的根目录路径，比如 "C:/Project" 或 "/home/user"
        config_files (list[str]): 配置文件名列表，默认为 ["Config.ini"]

    返回:
        list[str]: 所有满足条件的子文件夹的名称（仅文件夹名，不是完整路径）
    """
    # 如果未提供配置文件列表，则使用默认值
    if config_files is None:
        config_files = ["Config.ini","Metaverse.ini"]

    matched_folders = []

    # 遍历根目录下的所有子项
    for item in os.listdir(root_dir):
        item_path = os.path.join(root_dir, item)

        # 只处理文件夹，不处理文件
        if not os.path.isdir(item_path):
            continue

        folder_name = item  # 当前子文件夹的名字（比如 "ProjectA"）

        # ✅ 条件1：检查当前文件夹（item_path）里是否有config_files列表中的任意一个文件
        has_config_in_root = any(
            os.path.isfile(os.path.join(item_path, config_file))
            for config_file in config_files
        )

        # ✅ 条件2：检查是否有 Data 文件夹，并且 Data 文件夹里有config_files列表中的任意一个文件
        data_dir = os.path.join(item_path, "Data")
        has_config_in_data = (
                os.path.isdir(data_dir) and
                any(
                    os.path.isfile(os.path.join(data_dir, config_file))
                    for config_file in config_files
                )
        )

        # 只要满足任意一个条件，就加入结果列表
        if has_config_in_root or has_config_in_data:
            matched_folders.append(folder_name)  # 只添加文件夹名称

    return matched_folders

def scan_lnk_pointing_to_exe(folder_path, include_subdirs=True):
    def is_lnk_and_points_to_exe(file_path):
        if not file_path.lower().endswith('.lnk'):
            return False
        try:
            shell = win32com.client.Dispatch("WScript.Shell")
            shortcut = shell.CreateShortCut(file_path)
            return shortcut.Targetpath.lower().endswith('.exe')
        except:
            return False

    matched = []  # 存放不带扩展名的文件名，如 'MyApp'

    # 仅检查一级目录
    try:
        items = os.listdir(folder_path)
    except OSError:
        return matched

    for item in items:
        file_path = os.path.join(folder_path, item)

        # 跳过子目录（除非include_subdirs为True，但此处逻辑不变）
        if os.path.isdir(file_path) and not include_subdirs:
            continue

        # 处理 .exe 文件：直接添加不带扩展名的文件名
        if item.lower().endswith('.exe') and os.path.isfile(file_path):
            filename_without_ext = os.path.splitext(item)[0]
            matched.append(filename_without_ext)

        # 处理 .lnk 文件：判断是否指向 .exe，如果是则添加不带 .lnk 的文件名
        elif item.lower().endswith('.lnk') and os.path.isfile(file_path):
            if is_lnk_and_points_to_exe(file_path):
                filename_without_ext = os.path.splitext(item)[0]
                matched.append(filename_without_ext)

    return matched

