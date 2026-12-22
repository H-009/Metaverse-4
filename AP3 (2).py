import os
import subprocess
from PyQt5.QtCore import Qt, QCoreApplication
import Service
import CCUI
import sys
import ctypes

from PyQt5.QtGui import QPixmap, QIcon, QFont
from PyQt5.QtWidgets import QApplication, QMainWindow, QPushButton, QMessageBox, QFileDialog
from AutoFlowScrollWidget import AutoFlowScrollWidget
import Scanner


class CC(QMainWindow):
    def __init__(self):
        self.Box = None
        self.model = None
        self.file = None
        self.pwd = None
        self.path = None
        self.app = QApplication(sys.argv)
        self.Main = QMainWindow()
        self.cc = CCUI.Ui_MainWindow()
        self.service = Service

        QCoreApplication.setAttribute(Qt.AA_EnableHighDpiScaling)  # 适应Windows缩放

        # 调用setupUi方法动态创建控件
        self.cc.setupUi(self.Main)

        self.path_user_json = 'Data/User/user.json'
        self.path_system_json = 'Data/Data.json'

        self.path_Program = Scanner.find_folders_with_config("Program/")
        self.path_program = Scanner.scan_lnk_pointing_to_exe("Program/")

        super().__init__()

    def Welcome(self):
        self.cc.CC_StackedWidget.setCurrentIndex(0)

    def Center(self):
        self.cc.CC_StackedWidget.setCurrentIndex(1)

    def Account(self):
        self.cc.CC_StackedWidget.setCurrentIndex(2)
        # 设置账户头像
        user_image = QPixmap("Data/User/"+self.service.read_json(self.path_user_json, "User", "image"))
        self.cc.user_image.setPixmap(user_image)
        self.cc.user_image.setScaledContents(True)
        self.cc.user_image.setAlignment(Qt.AlignCenter)

        # 用户名
        self.cc.user_name.setText(self.service.read_json(self.path_user_json, "User", "name"))

        # 用户等级
        self.cc.user_level.setText("Lv." + self.service.read_json(self.path_user_json, "User", "level"))

        # 用户经验标签
        user_exp = self.service.read_json(self.path_user_json, "User", "exp")
        user_max_exp = self.service.read_json(self.path_user_json, "User", "max exp")
        self.cc.user_sum.setText(user_exp + "/" + user_max_exp)

        # 用户经验进度条
        self.cc.user_progress.setMaximum(int(user_max_exp))
        self.cc.user_progress.setValue(int(user_exp))
        self.cc.user_progress.setTextVisible(False)

        # 注册时长
        self.cc.info_1.setText(f"{self.service.days_since_date(self.service.read_json(self.path_user_json, 'User', 'date'))}天")
        # 注册日期
        self.cc.info_2.setText(self.service.read_json(self.path_user_json, "User", "date"))
        # 生日时间
        self.cc.info_3.setText(f"{self.service.days_until_birthday(self.service.read_json(self.path_user_json, 'User', 'birthday'))}天")
        # 生日日期
        self.cc.info_4.setText(self.service.extract_month_day(self.service.read_json(self.path_user_json, 'User', 'birthday')))
        # 星座
        self.cc.info_5.setText(self.service.get_zodiac_sign(self.service.read_json(self.path_user_json, 'User', 'birthday')))

        # 出生天数
        birthday_time = self.service.days_since_date(self.service.read_json(self.path_user_json, 'User', 'birthday'))
        self.cc.info_03.setText("“根据档案记载 "+str(birthday_time)+"天前是您生命的原点坐标”")
        # 最后活跃
        self.cc.info_02.setText(f"最后活跃 {self.service.read_json(self.path_user_json, 'Data', 'active')}")
        # 留言板
        self.cc.Text.setText(self.service.read_json(self.path_user_json, 'Data', 'message board'))

    def active(self):
        if self.service.read_json(self.path_user_json,"Data","active") != self.service.get_current_date():
            self.service.write_json(self.path_user_json,"Data","active",self.service.get_current_date())

    def Set(self):
        self.cc.CC_StackedWidget.setCurrentIndex(3)

    def program(self,btn):
        text = btn.text()
        if os.path.exists(f"Program/{text}.lnk"):
            self.cc.name.setText(text)
            self.cc.version.setText("")
            self.cc.versionson.setText("快捷方式")
            self.cc.belong.setText("")
            self.file = "lnk"
            self.path = f"Program\\{text}.lnk"
            self.model = "Program"
        else:
            self.cc.name.setText(text)
            self.cc.version.setText("")
            self.cc.versionson.setText("应用程序")
            self.cc.belong.setText("")
            self.file = "exe"
            self.path = f"Program\\{text}.exe"
            self.model = "Program"
            self.pwd = "Program/"

    def Program(self,btn):
        try:
            text = btn.text()
            if os.path.exists("Program/"+text+"/Config.ini"):
                version = self.service.read_ini_config("Program/"+text+"/Config"+".ini",
                                                        self.service.remove_after_first_number(text),
                                                        "version")
                version2 = self.service.read_ini_config("Program/"+text+"/Config"+".ini",
                                                        self.service.remove_after_first_number(text),
                                                        "advanced")
                belong = self.service.read_ini_config("Program/"+text+"/Config"+".ini",
                                                        self.service.remove_after_first_number(text),
                                                        "subsidiary")
                self.cc.name.setText(self.service.remove_after_first_number(text))
                self.cc.version.setText(version)
                self.cc.versionson.setText(version2)
                self.cc.belong.setText(belong)
            elif os.path.exists("Program/"+text+"/Data/Config.ini"):
                version = self.service.read_ini_config("Program/"+text+"/Data/Config"+".ini",
                                                        self.service.remove_after_first_number(text),
                                                        "version")
                version2 = self.service.read_ini_config("Program/"+text+"/Data/Config"+".ini",
                                                        self.service.remove_after_first_number(text),
                                                        "advanced")
                belong = self.service.read_ini_config("Program/"+text+"/Data/Config"+".ini",
                                                        self.service.remove_after_first_number(text),
                                                        "subsidiary")
                self.cc.name.setText(self.service.remove_after_first_number(text))
                self.cc.version.setText(version)
                self.cc.versionson.setText(version2)
                self.cc.belong.setText(belong)
            result = self.service.find_single_exe("Program/"+text)
            if result:
                self.path = result
                self.pwd = "Program/"+text
                self.model = "Program"
            else:
                self.path = None
                self.model = "Program"
        except Exception as a:
            print(a)

    def run(self):
        try:
            if self.model == "Program":
                if self.path is None:
                    self.Box = QMessageBox()
                    self.Box.setWindowTitle("错误")
                    self.Box.setText("没有可用的应用程序")
                    self.Box.setIcon(QMessageBox.Critical)
                    self.Box.exec_()
                else:
                    subprocess.Popen(self.path, cwd=self.pwd)
            elif self.model == "Program":
                if self.file == "lnk":
                    os.startfile(self.path)
                else:
                    subprocess.Popen(self.path, cwd=self.pwd)

            # 任务模块
            day_task = self.service.read_json(self.path_user_json, "Task", "run")
            day_time2 = self.service.get_current_date()
            if day_task != day_time2:
                # 发送经验代办
                self.service.write_json(self.path_user_json, "Task", "run", self.service.get_current_date())
                self.service.write_json(self.path_user_json, "Task", "replace", "True")
                # 更新任务进度
                self.task()

        except WindowsError:
            self.Box = QMessageBox()
            self.Box.setWindowTitle("错误")
            self.Box.setText("请求的权限需要提升")
            self.Box.setIcon(QMessageBox.Critical)
            self.Box.exec_()
        except Exception as a:
            self.Box = QMessageBox()
            self.Box.setWindowTitle("错误")
            self.Box.setText(f"应用程序无法被运行或已损坏\n{a}")
            self.Box.setIcon(QMessageBox.Critical)
            self.Box.exec_()

    def init_flow_layout_1(self):
        flow = AutoFlowScrollWidget(
            parent=self.cc.Center_Info_Page_Widget,
            x=0, y=50,
            width=980, height=220
        )
        for i in range(len(self.path_program)):
            btn = QPushButton(self.path_program[i])
            btn.setFont(QFont("黑体",14))
            btn.adjustSize()  # 宽度根据文本内容自动调整
            new_width = btn.width() + 10
            btn.setFixedHeight(50)  # 高度也按推荐值设置
            btn.setStyleSheet(self.cc.user1_Button.styleSheet())
            btn.setFixedSize(new_width,btn.height())
            btn.clicked.connect(lambda checked, b=btn: self.program(b))
            flow.add_widget(btn)  #只需调用这个，自动排列 + 滚动

    def init_flow_layout_2(self):
        flow = AutoFlowScrollWidget(
            parent=self.cc.Center_Info_Page_Widget_2,
            x=0, y=50,
            width=980, height=220
        )
        for i in range(len(self.path_Program)):  # 添加 20 个按钮
            btn = QPushButton(self.path_Program[i])
            btn.setFont(QFont("黑体",14))
            btn.adjustSize()  # 宽度根据文本内容自动调整
            new_width = btn.width() + 10
            btn.setFixedHeight(50)  # 高度也按推荐值设置
            btn.setStyleSheet(self.cc.user1_Button.styleSheet())
            btn.setFixedSize(new_width,btn.height())
            btn.clicked.connect(lambda checked, b=btn: self.Program(b))
            flow.add_widget(btn)  #只需调用这个，自动排列 + 滚动

    def xy_pos(self):
        time = self.service.read_json(self.path_user_json,"Data","active")
        time2 = self.service.get_current_date()
        pos = self.service.read_json(self.path_user_json,"Data","pos")

        if time != time2 or pos == "未知":
            # 获取定位并写入
            country, province = self.service.get_province_by_ip(2)
            cn_province, cn_country = self.service.english_to_chinese_province(country, province)
            self.service.write_json(self.path_user_json, "Data", "pos", f"{cn_province} {cn_country}")
            self.cc.info_01.setText(f"{cn_province} {cn_country}")
        elif time2 == time2:
            # 使用缓存的信息
            pos = self.service.read_json(self.path_user_json, "Data", "pos")
            self.cc.info_01.setText(pos)
        else:
            self.cc.info_01.setText("未知")

    def task_button1(self):
        # 获取任务进度
        exp = self.service.read_json(self.path_user_json, "User", "exp")
        level = self.service.read_json(self.path_user_json, "User", "level")

        # 计算经验 +100
        new_lv, new_exp, req_exp = self.service.ExperienceCalculator().calculate(int(level),int(exp),100)

        self.service.write_json(self.path_user_json, "User", "level", str(new_lv))
        self.service.write_json(self.path_user_json, "User", "exp", str(new_exp))
        self.service.write_json(self.path_user_json, "User", "max exp", str(req_exp))

        self.cc.user_level.setText(f"Lv.{new_lv}")
        self.cc.user_sum.setText(f"{new_exp}/{req_exp}")
        self.cc.user_progress.setMaximum(req_exp)
        self.cc.user_progress.setValue(new_exp)
        self.service.write_json(self.path_user_json, "Task", "day1", self.service.get_current_date())

        # 更新连续进度 独立进度
        sun = self.service.read_json(self.path_user_json, "Task", "day sun 2")
        sun2 = int(sun)+1
        self.service.write_json(self.path_user_json, "Task", "day sun 2", str(sun2))

        sun_2 = self.service.read_json(self.path_user_json, "Task", "day sun 7")
        sun_2_2 = int(sun_2)+1
        self.service.write_json(self.path_user_json, "Task", "day sun 7", str(sun_2_2))

        sun_3 = self.service.read_json(self.path_user_json, "Task", "day sun 14")
        sun_3_2 = int(sun_3)+1
        self.service.write_json(self.path_user_json, "Task", "day sun 14", str(sun_3_2))

        sun_4 = self.service.read_json(self.path_user_json, "Task", "day sun 30")
        sun_4_2 = int(sun_4)+1
        self.service.write_json(self.path_user_json, "Task", "day sun 30", str(sun_4_2))

        # 更新任务 以便禁用按钮
        self.task()

    def task_button2(self):
        # 获取任务进度
        exp = self.service.read_json(self.path_user_json, "User", "exp")
        level = self.service.read_json(self.path_user_json, "User", "level")

        # 计算经验 +100
        new_lv, new_exp, req_exp = self.service.ExperienceCalculator().calculate(int(level),int(exp),150)

        self.service.write_json(self.path_user_json, "User", "level", str(new_lv))
        self.service.write_json(self.path_user_json, "User", "exp", str(new_exp))
        self.service.write_json(self.path_user_json, "User", "max exp", str(req_exp))

        self.cc.user_level.setText(f"Lv.{new_lv}")
        self.cc.user_sum.setText(f"{new_exp}/{req_exp}")
        self.cc.user_progress.setMaximum(req_exp)
        self.cc.user_progress.setValue(new_exp)

        # 更新任务 以便禁用按钮
        self.task()

    def task_button_2(self):
        # 获取任务进度
        exp = self.service.read_json(self.path_user_json, "User", "exp")
        level = self.service.read_json(self.path_user_json, "User", "level")

        # 计算经验 +100
        new_lv, new_exp, req_exp = self.service.ExperienceCalculator().calculate(int(level),int(exp),250)

        self.service.write_json(self.path_user_json, "User", "level", str(new_lv))
        self.service.write_json(self.path_user_json, "User", "exp", str(new_exp))
        self.service.write_json(self.path_user_json, "User", "max exp", str(req_exp))

        self.cc.user_level.setText(f"Lv.{new_lv}")
        self.cc.user_sum.setText(f"{new_exp}/{req_exp}")
        self.cc.user_progress.setMaximum(req_exp)
        self.cc.user_progress.setValue(new_exp)

        # 更新连续进度 独立进度
        sun = self.service.read_json(self.path_user_json, "Task", "day sun 2")
        sun2 = int(sun)-2
        self.service.write_json(self.path_user_json, "Task", "day sun 2", str(sun2))

        # 更新任务 以便禁用按钮
        self.task()

    def task_button_7(self):
        # 获取任务进度
        exp = self.service.read_json(self.path_user_json, "User", "exp")
        level = self.service.read_json(self.path_user_json, "User", "level")

        # 计算经验 +100
        new_lv, new_exp, req_exp = self.service.ExperienceCalculator().calculate(int(level),int(exp),700)

        self.service.write_json(self.path_user_json, "User", "level", str(new_lv))
        self.service.write_json(self.path_user_json, "User", "exp", str(new_exp))
        self.service.write_json(self.path_user_json, "User", "max exp", str(req_exp))

        self.cc.user_level.setText(f"Lv.{new_lv}")
        self.cc.user_sum.setText(f"{new_exp}/{req_exp}")
        self.cc.user_progress.setMaximum(req_exp)
        self.cc.user_progress.setValue(new_exp)

        # 更新连续进度 独立进度
        sun = self.service.read_json(self.path_user_json, "Task", "day sun 7")
        sun2 = int(sun)-7
        self.service.write_json(self.path_user_json, "Task", "day sun 7", str(sun2))

        # 更新任务 以便禁用按钮
        self.task()

    def task_button_14(self):
        # 获取任务进度
        exp = self.service.read_json(self.path_user_json, "User", "exp")
        level = self.service.read_json(self.path_user_json, "User", "level")

        # 计算经验 +100
        new_lv, new_exp, req_exp = self.service.ExperienceCalculator().calculate(int(level),int(exp),2000)

        self.service.write_json(self.path_user_json, "User", "level", str(new_lv))
        self.service.write_json(self.path_user_json, "User", "exp", str(new_exp))
        self.service.write_json(self.path_user_json, "User", "max exp", str(req_exp))

        self.cc.user_level.setText(f"Lv.{new_lv}")
        self.cc.user_sum.setText(f"{new_exp}/{req_exp}")
        self.cc.user_progress.setMaximum(req_exp)
        self.cc.user_progress.setValue(new_exp)

        # 更新连续进度 独立进度
        sun = self.service.read_json(self.path_user_json, "Task", "day sun 14")
        sun2 = int(sun)-14
        self.service.write_json(self.path_user_json, "Task", "day sun 14", str(sun2))

        # 更新任务 以便禁用按钮
        self.task()

    def task_button_30(self):
        # 获取任务进度
        exp = self.service.read_json(self.path_user_json, "User", "exp")
        level = self.service.read_json(self.path_user_json, "User", "level")

        # 计算经验 +100
        new_lv, new_exp, req_exp = self.service.ExperienceCalculator().calculate(int(level),int(exp),4000)

        self.service.write_json(self.path_user_json, "User", "level", str(new_lv))
        self.service.write_json(self.path_user_json, "User", "exp", str(new_exp))
        self.service.write_json(self.path_user_json, "User", "max exp", str(req_exp))

        self.cc.user_level.setText(f"Lv.{new_lv}")
        self.cc.user_sum.setText(f"{new_exp}/{req_exp}")
        self.cc.user_progress.setMaximum(req_exp)
        self.cc.user_progress.setValue(new_exp)

        # 更新连续进度 独立进度
        sun = self.service.read_json(self.path_user_json, "Task", "day sun 30")
        sun2 = int(sun)-30
        self.service.write_json(self.path_user_json, "Task", "day sun 30", str(sun2))

        # 更新任务 以便禁用按钮
        self.task()

    def task(self):
        day_time = self.service.read_json(self.path_user_json,"Data","active")
        day_time2 = self.service.get_current_date()
        day_task = self.service.read_json(self.path_user_json,"Task","day1")
        day_run = self.service.read_json(self.path_user_json, "Task", "run")
        run_replace = self.service.read_json(self.path_user_json, "Task", "replace")
        day_2 = self.service.read_json(self.path_user_json, "Task", "day sun 2")
        day_7 = self.service.read_json(self.path_user_json, "Task", "day sun 7")
        day_14 = self.service.read_json(self.path_user_json, "Task", "day sun 14")
        day_30 = self.service.read_json(self.path_user_json, "Task", "day sun 30")

        # 相同一天 每日任务为空
        if day_time == day_time2 and day_task != day_time2:
            self.cc.exp_1.setText("1/1")
        elif day_time != day_time2 and day_task != day_time2:
            self.cc.exp_1.setText("1/1")
        # 任务已完成
        elif day_time == day_time2 and day_task == day_time2:
            self.cc.exp_1.setText("1/1")
            self.cc.exp_1_1.setEnabled(False)
        # 任务未完成
        else:
            print(day_time,day_time2,day_task,day_time2)
            self.cc.exp_1.setText("0/1")
            self.cc.exp_1_1.setEnabled(False)

        # 经验待办
        if run_replace == "True":
            self.cc.exp_2.setText("1/1")
            # 自动领取 修复
            exp = self.service.read_json(self.path_user_json, "User", "exp")
            level = self.service.read_json(self.path_user_json, "User", "level")

            new_lv, new_exp, req_exp = self.service.ExperienceCalculator().calculate(int(level), int(exp), 150)

            self.service.write_json(self.path_user_json, "User", "level", str(new_lv))
            self.service.write_json(self.path_user_json, "User", "exp", str(new_exp))
            self.service.write_json(self.path_user_json, "User", "max exp", str(req_exp))

            self.cc.user_level.setText(f"Lv.{new_lv}")
            self.cc.user_sum.setText(f"{new_exp}/{req_exp}")
            self.cc.user_progress.setMaximum(req_exp)
            self.cc.user_progress.setValue(new_exp)
            self.service.write_json(self.path_user_json, "Task", "replace", "False")
        # 不同一天
        elif run_replace == "False"  and day_run == day_time2:
            self.cc.exp_2.setText("1/1")
            self.cc.exp_2_2.setEnabled(False)
        # 任务未完成 没有待办
        else:
            self.cc.exp_2.setText("0/1")
            self.cc.exp_2_2.setEnabled(False)

        # 连续任务
        if int(day_2) >= 2:
            self.cc.exp_3.setText(f"{day_2}/2")
        else:
            self.cc.exp_3.setText(f"{day_2}/2")
            self.cc.exp_3_3.setEnabled(False)

        if int(day_7) >= 7:
            self.cc.exp_4.setText(f"{day_7}/7")
        else:
            self.cc.exp_4.setText(f"{day_7}/7")
            self.cc.exp_4_4.setEnabled(False)

        if int(day_14) >= 14:
            self.cc.exp_5.setText(f"{day_14}/14")
        else:
            self.cc.exp_5.setText(f"{day_14}/14")
            self.cc.exp_5_5.setEnabled(False)

        if int(day_30) >= 30:
            self.cc.exp_6.setText(f"{day_30}/30")
        else:
            self.cc.exp_6.setText(f"{day_30}/30")
            self.cc.exp_6_6.setEnabled(False)

    def user_image(self):
        png, sift = QFileDialog.getOpenFileName(self.cc.AP_Widget,
                                              '选择头像', "Data/User"
                                              , 'PNG Files (*.png)')
        if png != "":
            png2 = os.path.basename(png)
            self.service.write_json(self.path_user_json, "User", "image", png2)

    def import_image(self):
        try:
            image, sift = QFileDialog.getOpenFileName(self.cc.AP_Widget,
                                                                      '导入头像', os.path.join(os.path.expanduser("~"), "Desktop")
                                                                      , 'PNG Files (*.png)')
            if image != "":
                self.service.add_rounded_corners(image,"Data/User/"+os.path.basename(image))
        except Exception as a:
            print(a)

    def none_key(self):
        key = self.service.Box(self.cc.AP_Widget,"安全提示","是否删除密码")
        if key:
            self.service.write_json(self.path_user_json, "User", "key", "None")
            self.Box = QMessageBox()
            self.Box.setWindowTitle("安全提示")
            self.Box.setText("密码已删除")
            self.Box.setIcon(QMessageBox.Information)
            self.Box.exec_()

    def none_task(self):
        key = self.service.Box(self.cc.AP_Widget,"进度提示","是否重置连续任务进度")
        if key:
            self.service.write_json(self.path_user_json, "Task", "day sun 2", "0")
            self.service.write_json(self.path_user_json, "Task", "day sun 7", "0")
            self.service.write_json(self.path_user_json, "Task", "day sun 14", "0")
            self.service.write_json(self.path_user_json, "Task", "day sun 30", "0")
            self.Box = QMessageBox()
            self.Box.setWindowTitle("进度提示")
            self.Box.setText("连续任务进度已重置")
            self.Box.setIcon(QMessageBox.Information)
            self.Box.exec_()
            self.task()

    def exp(self,model):
        if model == 1:
            key = self.service.Box(self.cc.AP_Widget, "经验提示", "是否重置经验")
            if key:
                self.service.write_json(self.path_user_json, "User", "exp", "0")
                self.service.write_json(self.path_user_json, "User", "max exp", "100")
                self.Box = QMessageBox()
                self.Box.setWindowTitle("经验提示")
                self.Box.setText("经验已重置")
                self.Box.setIcon(QMessageBox.Information)
                self.Box.exec_()
                self.task()
        elif model == 2:
            key = self.service.Box(self.cc.AP_Widget, "等级提示", "是否重置等级")
            if key:
                self.service.write_json(self.path_user_json, "User", "level", "0")
                self.Box = QMessageBox()
                self.Box.setWindowTitle("等级提示")
                self.Box.setText("等级已重置")
                self.Box.setIcon(QMessageBox.Information)
                self.Box.exec_()
                self.task()
        elif model == 3:
            key = self.service.Box(self.cc.AP_Widget, "等级经验进度提示", "是否重置等级经验进度")
            if key:
                self.service.write_json(self.path_user_json, "User", "exp", "0")
                self.Box = QMessageBox()
                self.Box.setWindowTitle("等级经验进度提示")
                self.Box.setText("等级经验进度已重置")
                self.Box.setIcon(QMessageBox.Information)
                self.Box.exec_()
                self.task()

    def change_input(self,model):
        if model == 1:
            name = self.service.Rename_Input(self.cc.AP_Widget,"修改用户名","新的用户名")
            if name is not None:
                self.service.write_json(self.path_user_json, "User", "name", name)
        elif model == 2:
            day = self.service.Rename_Input(self.cc.AP_Widget,"修改生日","新的生日\n格式 YYYY-MM-DD")
            if day is not None:
                self.service.write_json(self.path_user_json, "User", "birthday", day)
        elif model == 3:
            key = self.service.Rename_Input(self.cc.AP_Widget,"修改密码","新的密码")
            if key is not None:
                self.service.write_json(self.path_user_json, "User", "key", key)
        elif model == 4:
            text = self.service.read_json(self.path_user_json, "Data", "message board")
            key = self.service.Rename_Input_MultiLine(self.cc.AP_Widget,"设置留言板","输入留言板文本",text)
            if key is not None:
                self.service.write_json(self.path_user_json, "Data", "message board", key)

    def import_Program(self):
        try:
            self.Box = QMessageBox()
            self.Box.setWindowTitle("导入库提示")
            self.Box.setText("导入完成后重启生效")
            self.Box.setIcon(QMessageBox.Information)
            self.Box.exec_()
            file, sift = QFileDialog.getOpenFileName(self.cc.AP_Widget,
                                                     '导入库', os.path.join(os.path.expanduser("~"), "Desktop")
                                                      , 'Program Files (*.exe *.lnk)')
            if file != "":
                self.service.copy_file_to_folder(file,"Program/")
        except Exception as a:
            print(a)

    def import_Program(self):
        try:
            self.Box = QMessageBox()
            self.Box.setWindowTitle("导入程序提示")
            self.Box.setText("导入完成后重启生效")
            self.Box.setIcon(QMessageBox.Information)
            self.Box.exec_()

            self.service.copy_to_clipboard_qt(self.service.get_absolute_path("Program/")+"\\")
            self.Box = QMessageBox()
            self.Box.setWindowTitle("导入程序提示")
            self.Box.setText("安装路径已复制到粘贴板")
            self.Box.setIcon(QMessageBox.Information)
            self.Box.exec_()
        except Exception as a:
            print(a)

    def zero_Program(self):
        key = self.service.Box(self.cc.AP_Widget, "库重置提示", "是否重置库数据")
        if key:
            self.service.delete_folder_contents_in_thread("Program\\", self)
            self.Box = QMessageBox()
            self.Box.setWindowTitle("库重置提示")
            self.Box.setText("库数据已重置")
            self.Box.setIcon(QMessageBox.Information)
            self.Box.exec_()
            self.task()

    def zero_Program(self):
        key = self.service.Box(self.cc.AP_Widget, "库程序重置提示", "是否重置库程序")
        if key:
            self.service.delete_folder_contents_in_thread("Program\\",self)
            self.Box = QMessageBox()
            self.Box.setWindowTitle("库程序重置提示")
            self.Box.setText("库程序已重置")
            self.Box.setIcon(QMessageBox.Information)
            self.Box.exec_()
            self.task()

    def reset_user(self):
        key = self.service.Box(self.cc.AP_Widget, "用户注销提示", "是否注销此账户")
        if key:
            key2 = self.service.Box(self.cc.AP_Widget, "用户注销提示", "注销后将丢失全部用户数据 是否继续注销")
            if key2:
                self.service.write_json(self.path_user_json, "User", "name", "")
                self.service.write_json(self.path_user_json, "User", "level", "1")
                self.service.write_json(self.path_user_json, "User", "exp", "0")
                self.service.write_json(self.path_user_json, "User", "max exp", "100")
                self.service.write_json(self.path_user_json, "User", "key", "")
                self.service.write_json(self.path_user_json, "User", "image", "")
                self.service.write_json(self.path_user_json, "User", "date", "")
                self.service.write_json(self.path_user_json, "User", "birthday", "2000-01-01")

                self.service.write_json(self.path_user_json, "Data", "pos", "")
                self.service.write_json(self.path_user_json, "Data", "active", "")
                self.service.write_json(self.path_user_json, "Data", "message board", "")

                self.service.write_json(self.path_user_json, "Task", "day1", "")
                self.service.write_json(self.path_user_json, "Task", "run", "")
                self.service.write_json(self.path_user_json, "Task", "replace", "")
                self.service.write_json(self.path_user_json, "Task", "day sun 2", "0")
                self.service.write_json(self.path_user_json, "Task", "day sun 7", "0")
                self.service.write_json(self.path_user_json, "Task", "day sun 14", "0")
                self.service.write_json(self.path_user_json, "Task", "day sun 30", "0")

                self.service.write_json(self.path_system_json, "User", "state", "False")

                self.Box = QMessageBox()
                self.Box.setWindowTitle("账户提示")
                self.Box.setText("注销完成")
                self.Box.setIcon(QMessageBox.Information)
                self.Box.exec_()
                sys.exit()

    def reset_data(self):
        key = self.service.Box(self.cc.AP_Widget, "数据重置提示", "是否重置全部数据")
        if key:
            key2 = self.service.Box(self.cc.AP_Widget, "数据重置提示", "重置后将丢失全部数据 是否继续注销")
            if key2:
                self.service.delete_folder_contents_in_thread2("Program\\")
                self.service.delete_folder_contents_in_thread2("Program\\")
                self.service.write_json(self.path_user_json, "User", "name", "")
                self.service.write_json(self.path_user_json, "User", "level", "1")
                self.service.write_json(self.path_user_json, "User", "exp", "0")
                self.service.write_json(self.path_user_json, "User", "max exp", "100")
                self.service.write_json(self.path_user_json, "User", "key", "")
                self.service.write_json(self.path_user_json, "User", "image", "")
                self.service.write_json(self.path_user_json, "User", "date", "")
                self.service.write_json(self.path_user_json, "User", "birthday", "2000-01-01")

                self.service.write_json(self.path_user_json, "Data", "pos", "")
                self.service.write_json(self.path_user_json, "Data", "active", "")
                self.service.write_json(self.path_user_json, "Data", "message board", "")

                self.service.write_json(self.path_user_json, "Task", "day1", "")
                self.service.write_json(self.path_user_json, "Task", "run", "")
                self.service.write_json(self.path_user_json, "Task", "replace", "")
                self.service.write_json(self.path_user_json, "Task", "day sun 2", "0")
                self.service.write_json(self.path_user_json, "Task", "day sun 7", "0")
                self.service.write_json(self.path_user_json, "Task", "day sun 14", "0")
                self.service.write_json(self.path_user_json, "Task", "day sun 30", "0")

                self.service.write_json(self.path_system_json, "User", "state", "False")

                self.Box = QMessageBox()
                self.Box.setWindowTitle("数据重置提示")
                self.Box.setText("数据已重置")
                self.Box.setIcon(QMessageBox.Information)
                self.Box.exec_()
                sys.exit()

    def exp_user_data(self):
        key = self.service.Box(self.cc.AP_Widget, "用户备份提示", "是否导出用户备份")
        if key:
            self.service.copy_file_to_desktop("Data/User/user.json")
            self.Box = QMessageBox()
            self.Box.setWindowTitle("用户备份提示")
            self.Box.setText("用户备份已导出至桌面")
            self.Box.setIcon(QMessageBox.Information)
            self.Box.exec_()

    def import_user_data(self):
        key = self.service.Box(self.cc.AP_Widget, "导入用户提示", "是否导入用户备份 这将替换掉当前用户")
        if key:
            file, sift = QFileDialog.getOpenFileName(self.cc.AP_Widget,
                                                     '导入备份', os.path.join(os.path.expanduser("~"), "Desktop")
                                                      , 'JSON Files (*.json)')
            if file != "":
                self.service.replace_file_to_folder(file,"Data/User")
                self.Box = QMessageBox()
                self.Box.setWindowTitle("用户备份提示")
                self.Box.setText("用户备份已导出至桌面 重启后应用备份")
                self.Box.setIcon(QMessageBox.Information)
                self.Box.exec_()
                sys.exit()


    # 主窗口
    def CC13(self):
        # 初始化窗口
        self.Main.setMinimumSize(1390, 890)
        self.Main.setMaximumSize(1390, 890)

        self.app.setWindowIcon(QIcon('Data/AP3.png'))

        self.Main.setWindowTitle("STD Artificial Python 3")
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("STD Artificial Python 3")  # 告诉windows pyqt设置的winlco

        #绑定按钮
        self.cc.EXIT_Button.clicked.connect(self.app.quit)
        self.cc.Center_Button.clicked.connect(self.Center)
        self.cc.Account_Button.clicked.connect(self.Account)
        self.cc.Set_Button.clicked.connect(self.Set)
        self.cc.run_Button.clicked.connect(self.run)

        # 绑定任务按钮
        self.cc.exp_1_1.clicked.connect(self.task_button1)
        self.cc.exp_2_2.clicked.connect(self.task_button2)
        # 绑定连续任务按钮
        self.cc.exp_3_3.clicked.connect(self.task_button_2)
        self.cc.exp_4_4.clicked.connect(self.task_button_7)
        self.cc.exp_5_5.clicked.connect(self.task_button_14)
        self.cc.exp_6_6.clicked.connect(self.task_button_30)

        # 绑定账户设置
        self.cc.user1_Button.clicked.connect(lambda :self.change_input(1))
        self.cc.user3_Button_2.clicked.connect(lambda: self.change_input(2))
        self.cc.key_Button.clicked.connect(lambda: self.change_input(3))
        self.cc.task2_Button.clicked.connect(lambda: self.change_input(4))

        self.cc.user2_Button.clicked.connect(self.user_image)
        self.cc.user2_Button_2.clicked.connect(self.import_image)
        self.cc.key2_Button.clicked.connect(self.none_key)
        self.cc.task_Button.clicked.connect(self.none_task)
        self.cc.exp_Button.clicked.connect(lambda :self.exp(1))
        self.cc.exp2_Button.clicked.connect(lambda: self.exp(2))
        self.cc.exp3_Button.clicked.connect(lambda: self.exp(3))

        self.cc.library_Button.clicked.connect(self.import_Program)
        self.cc.library2_Button.clicked.connect(self.import_Program)
        self.cc.library3_Button.clicked.connect(lambda: self.service.open_in_explorer("Program/"))
        self.cc.library4_Button.clicked.connect(lambda: self.service.open_in_explorer("Program/"))
        self.cc.library5_Button.clicked.connect(self.zero_Program)
        self.cc.library6_Button.clicked.connect(self.zero_Program)
        self.cc.user4_Button.clicked.connect(self.reset_user)
        self.cc.data2_Button.clicked.connect(self.reset_data)
        self.cc.data_Button.clicked.connect(self.exp_user_data)
        self.cc.data_Button_2.clicked.connect(self.import_user_data)

        # 初始化流布局
        self.init_flow_layout_1()
        self.init_flow_layout_2()

        self.Welcome()

        # 更新位置
        self.xy_pos()

        # 保存最后活跃
        self.active()

        # 激活任务
        self.task()

        # 显示窗口
        self.Main.show()

        # 当窗口关闭后会退出程序
        sys.exit(self.app.exec_())


if __name__ == '__main__':
    m = CC()
    m.CC13()
