# version 1.1.0

import tkinter as tk
# from tkinter import ttk
import ttkbootstrap as ttk
import ttkbootstrap.constants as bscon
from tkinter import messagebox
from pathlib import Path
import sys, subprocess

import core.com_ini as com_ini
from core.com_init import com_init
from core.SerialGui import SerialGui
from core.com_parse import Parse
from core.com_gui_tools import AppTools, SharedDict
from core.com_menu import ComMenu
from core.settings import Settings

# from core.style import Style
from core.json_manager import loadSettings

A_ScriptFullPath = Path(__file__).resolve()
A_ScriptDir = A_ScriptFullPath.parent


class App(com_init, AppTools):
    def __init__(self, root, app_index, debug):
        self.root = root
        self.app_index = app_index
        self.debug = debug
        if app_index == 1:
            self.root.title("serial助手")
        elif app_index == 2:
            self.root.title("serial助手 - 多工位")
        self.set_icon()
        self.settings = Settings()
        self.A_ScriptDir = A_ScriptDir
        # root.state("iconic")
        self.style = ttk.Style()
        # Style.__init__(self)
        AppTools.__init__(self)

        com_init.__init__(self)
        self.sd = SharedDict(self.shared_vars)

        self.delayed_task = DelayedTask(self)

        """ Menu """
        self.menubar = tk.Menu(self.root)
        self.root.config(menu=self.menubar)

        if app_index == 2:
            station_menu = tk.Menu(self.menubar, tearoff=0)
            self.menubar.add_cascade(label="工位", menu=station_menu)
            for i in range(1, 9):
                station_menu.add_radiobutton(
                    label=f"{i}个工位",
                    value=i,
                    variable=self.tk_station_count,
                    command=self.update_station_frames,
                )
        self.com_menu = ComMenu(self.sd, self.menubar)
        self.com_menu.addmenu()

        """ script """
        self.fm_script_select = ttk.Frame(self.root)
        self.fm_script_select.pack(fill=tk.BOTH)

        # * theme
        fm_theme = ttk.Frame(self.fm_script_select)
        fm_theme.pack(side=tk.LEFT, padx=5)

        theme_box = ttk.Combobox(
            fm_theme, width=9, state="readonly", values=self.style.theme_names()
        )
        theme_box.pack()
        theme_box.bind(
            "<<ComboboxSelected>>", lambda event: self.change_theme(theme_box.get())
        )

        if self.app_index == 1:
            theme_box.set(self.saved_theme)
            self.change_theme(theme_box.get())
        else:
            theme_box.set(self.saved_theme_mult)
            self.change_theme(theme_box.get())

        # * radio_zxic
        fm_zxic = ttk.Frame(self.fm_script_select, borderwidth=2, relief="groove")
        fm_zxic.pack(side=tk.LEFT, padx=5)

        dic_zxic = {1: "127_128", 2: "127s_128s"}
        for value, text in dic_zxic.items():
            ttk.Radiobutton(
                fm_zxic,
                text=text,
                variable=self.sd.get("gui.tk_zxic_type"),
                value=value,
                command=lambda: com_ini.ini_set(
                    "settings",
                    "tk_zxic_type",
                    str(self.sd.get("gui.tk_zxic_type").get()),
                ),
            ).pack(side=tk.LEFT, padx=5)

        # * 升级方式
        fm_up_way = ttk.Frame(self.fm_script_select, borderwidth=2, relief="groove")
        fm_up_way.pack(side=tk.LEFT, padx=5)

        self.up_way = {0: "只发回车", 1: "急救升级", 2: "中文脚本"}
        if self.app_index == 2:
            if 1 in self.up_way:
                del self.up_way[0]

        for value, text in self.up_way.items():
            ttk.Radiobutton(
                fm_up_way,
                text=text,
                variable=self.sd.get("gui.tk_up_way"),
                value=value,
                command=lambda: com_ini.ini_set(
                    "settings", "tk_up_way", str(self.sd.get("gui.tk_up_way").get())
                ),
            ).pack(side=tk.LEFT, padx=(10, 0))
            # if value == 1:
            #     self.normal_match_box = ttk.Combobox(
            #         fm_up_way,
            #         values=self.match_strs,
            #         width=6,
            #     )
            #     self.normal_match_box.set(
            #         com_ini.ini_read("settings", "select_normal_match", "eth0")
            #     )
            #     self.normal_match_box.pack(side=tk.LEFT)
            #     self.normal_match_box.bind(
            #         "<<ComboboxSelected>>",
            #         lambda event: com_ini.ini_set(
            #             "settings", "select_normal_match", self.normal_match_box.get()
            #         ),
            #     )

        # 加载剩余gui
        # self.g_ch(fm_up_way)
        # * match
        self.ch_match_box = ttk.Combobox(
            fm_up_way,
            values=self.match_strs,
            width=6,
        )
        self.ch_match_box.set(com_ini.ini_read("settings", "select_ch_match"))
        self.ch_match_box.pack(
            side=tk.LEFT,
        )
        self.ch_match_box.bind(
            "<<ComboboxSelected>>",
            lambda event: com_ini.ini_set(
                "settings", "select_ch_match", self.ch_match_box.get()
            ),
        )
        # * 函数列表
        self.ch_funcs_width = 10
        self.ch_funcs_box = ttk.Combobox(
            fm_up_way,
            state="readonly",
            width=self.ch_funcs_width,
        )
        self.ch_funcs_box.configure(height=15)  # 显示15个项目
        self.ch_funcs_box.pack(side=tk.LEFT, padx=(5, 0))
        # 绑定事件以调整和恢复 Combobox 的宽度
        self.ch_funcs_box.bind(
            "<Button-1>", lambda event: self.adjust_combobox_width(self.ch_funcs_box)
        )
        self.ch_funcs_box.bind("<<ComboboxSelected>>", self.restore_combobox_width)

        # self.ch_funcs_box = tk.OptionMenu(frame, None, *self.ch_codes)
        # self.ch_funcs_box.pack(side=tk.LEFT, padx=5)

        # * 运行
        if self.app_index == 1:
            ttk.Button(
                fm_up_way,
                text="运行",
                command=lambda: self.A_sub_class.th_auto_ch(),
                # style="My_3.TButton",
            ).pack(side=tk.LEFT, padx=(5, 0))
        # * 编辑
        self.edit_menu = tk.Menu(self.root, tearoff=0)
        self.edit_menu.add_command(label="重载", command=lambda: self.parse.parse_file(True))
        self.edit_menu.add_separator()
        for i in self.sd.get("ch_dic.ch_filenames"):
            self.edit_menu.add_command(
                label=i, command=lambda f=i: subprocess.Popen(["notepad.exe", f])
            )
        ttk.Button(
            fm_up_way,
            text="编辑",
            command=lambda: self.edit_menu.post(
                self.root.winfo_pointerx(), self.root.winfo_pointery()
            ),
            bootstyle=bscon.INFO,
            # style="My_5.TButton",
        ).pack(side=tk.LEFT, padx=(5, 0))

        """ 共享变量 """
        # self.shared_vars["gui"]["normal_match_box"] = self.normal_match_box
        self.shared_vars["gui"]["ch_match_box"] = self.ch_match_box
        self.shared_vars["gui"]["ch_funcs_box"] = self.ch_funcs_box

        """ 主容器 Frame """
        self.main_container = ttk.Frame(self.root)
        self.main_container.pack(fill=tk.BOTH, expand=True)
        # 设置主容器的第一行可以扩展
        self.main_container.rowconfigure(0, weight=1)

        """ SerialGui """
        # 初始创建子Frame
        self.sub_frames = []
        self.sub_classes = []

        if self.app_index == 1:
            self.tk_station_count.set(1)

        self.update_station_frames()

        """ Sizegrip """
        ttk.Sizegrip(self.sub_classes[-1].main_frame).pack(
            after=self.sub_classes[-1].status_bar_last, side=tk.LEFT, fill=tk.Y
        )

        """ debug """
        if self.debug == 1:
            # self.com_menu.show_settings_gui()
            # self.root.attributes("-alpha", 0.8)
            pass
        else:
            self.A_sub_class.toggle_console_visibility(0)
            self.root.attributes("-alpha", com_ini.ini_read("settings", "alpha", 1))

    def update_station_frames(self):
        # 清理
        for c in self.sub_classes:
            c.close_serial_port()
        self.sub_classes = []

        for frame in self.sub_frames:
            # print(frame)
            frame.destroy()
        for col in range(len(self.sub_frames)):
            self.main_container.grid_columnconfigure(col, weight=0)
        self.sub_frames = []

        # 重新添加
        tk_station_count = self.tk_station_count.get()
        for index in range(tk_station_count):
            self.main_container.columnconfigure(index, weight=1)
            sub_frame = ttk.Frame(self.main_container)
            sub_frame.grid(row=0, column=index, sticky="nsew")
            self.sub_frames.append(sub_frame)

            self.sub_classes.append(SerialGui(self.sd, sub_frame, index))

        for c in self.sub_classes:
            c.get_statusbox_bg()

        # 用来显示的类
        self.A_sub_class = self.sub_classes[0]
        self.sd.set(self.A_sub_class, "var.A_sub_class")
        self.A_sub_class.outputbox_append_NoEnter("这是显示实时操作的实例")

        """ 解析 """
        self.parse = Parse(
            self.shared_vars["ch_dic"], self.A_sub_class, self.sd, self.ch_funcs_box
        )
        self.shared_vars["ch_dic"]["parse"] = self.parse
        self.parse.parse_file(True)

        # 保存
        com_ini.ini_set("settings", "tk_station_count", tk_station_count)

        # 帮助
        self.A_sub_class.outputbox_append(f"""
建议最低工作分辨率: 1040x705

解释器路径: {sys.executable}

显示: 将串口的输出写入文本框;  日志: 将串口的输出写入串口号.log文件;

固件文件夹路径: {self.sd.get('script.bin_path')}, 用来发送Xmodem和菜单里的快捷'更换固件', 应设置与TFTP服务的路径相同

底部栏显示 1: 函数执行状态, 2: 失败原因, 3: 是否自动 (1为监控输出,匹配到对应字符时运行函数, 0为不监控) , 4: 等待字符的等待进度

输出框与状态框的比例可调整
""")

    def update_sub_share_vars(self):
        for i in self.sub_classes:
            i.update_shared_vars()

    def set_icon(self):
        try:
            if app_index == 1:
                self.root.iconbitmap(A_ScriptDir / ".icon/E.ico")
            else:
                self.root.iconbitmap(A_ScriptDir / ".icon/M.ico")
        except:
            pass

    def change_theme(self, theme):
        """更改应用程序的主题。"""
        self.style.theme_use(theme)
        self.delayed_task.schedule_task(theme)


class DelayedTask:
    def __init__(self, instance):
        self.instance = instance
        self.root = instance.root
        self.after_id = None

    def delayed_task(self, theme):
        """延时后要执行的任务"""
        for c in self.instance.sub_classes:
            c.get_statusbox_bg()

        if self.instance.app_index == 1:
            com_ini.ini_set("settings", "theme", str(theme))
        else:
            com_ini.ini_set("settings", "theme_mult", str(theme))

    def schedule_task(self, arg):
        """安排延时任务，若已有任务则取消并重新计时"""
        # 若已有正在计时的任务，取消该任务
        if self.after_id:
            self.root.after_cancel(self.after_id)

        # 创建新的延时任务，1 秒后执行 delayed_task 方法
        self.after_id = self.root.after(1000, self.delayed_task, arg)


if __name__ == "__main__":
    app_index = 2
    debug = int(com_ini.ini_read("settings", "debug", 0))
    # print(debug)
    if debug != 1:
        if len(sys.argv) > 1:
            try:
                # 尝试将第一个参数转换为整数
                app_index = int(sys.argv[1])
            except ValueError:
                input("命令行参数必须是整数，改为使用默认值 1。")
                app_index = 1
        else:
            # 创建临时 tkinter 窗口
            temp_root = tk.Tk()
            temp_root.withdraw()  # 隐藏临时窗口

            choice = messagebox.askyesno(
                "选择 App Index", "是否选择 App Index 为？（是：1，否：2）"
            )
            app_index = 1 if choice else 2

            temp_root.destroy()  # 销毁临时窗口

    try:
        import setproctitle

        if app_index == 1:
            setproctitle.setproctitle("serial助手")
        elif app_index == 2:
            setproctitle.setproctitle("serial助手 - 多工位")
    except Exception:
        pass

    # root = tk.Tk()
    root = ttk.Window()
    app = App(root, app_index, debug)

    if app_index == 1:
        loadSettings(A_ScriptDir / "configs/settings.json", app)
    else:
        loadSettings(A_ScriptDir / "configs/settings_mult.json", app)

    root.mainloop()
