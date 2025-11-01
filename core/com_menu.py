import tkinter as tk
import ttkbootstrap as ttk
from tkinter import filedialog
import os, shutil
from pathlib import Path

import core.com_ini as com_ini


class zmGui:
    def __init__(self):
        self.zm_keys = ["target_username", "username", "target_password", "password"]

        # *主frame
        fm_zm = ttk.Frame(self.root_zm)
        fm_zm.pack(expand=True, fill=tk.X)

        # *输入框frame =========================
        fm_1 = ttk.Frame(fm_zm)
        fm_1.pack(padx=5, pady=5)


        labels = ["账号匹配:", "账号:", "密码匹配:", "密码:"]
        combobox_vars = [f"script.{i}" for i in self.zm_keys]
        combobox_values = self.settings.zm_known
        self.zm_comboboxes = []

        for i, (label_text, var_name, values) in enumerate(
            zip(labels, combobox_vars, combobox_values)
        ):
            ttk.Label(fm_1, text=label_text).pack(side=tk.LEFT, padx=5)
            combobox = ttk.Combobox(fm_1, width=12, values=values)
            combobox.pack(side=tk.LEFT, padx=5)
            if var_value := self.sd.get(var_name):
                if len(var_value) > 1:
                    combobox.insert(0, ";".join(map(str, var_value)))
                else:
                    combobox.insert(0, var_value[0])
            self.zm_comboboxes.append(combobox)

        def save():
            """保存"""
            for i, (var_name, combobox) in enumerate(
                zip(combobox_vars, self.zm_comboboxes)
            ):
                value = combobox.get()
                processed_value = value.split(";") if value != "" else ""
                self.sd.set(
                    (
                        ""
                        if processed_value == ""
                        else [j.strip() for j in processed_value]
                    ),
                    var_name,
                )

            status_msg = "所有实例账密已更改:"
            for var_name in combobox_vars:
                status_msg += f" >{str(self.sd.get(var_name))}"
            self.sd.get("var.A_sub_class").statusbox_append(status_msg, "green")

            try:
                for key, combobox in zip(self.zm_keys, self.zm_comboboxes):
                    raw_value = combobox.get()
                    com_ini.ini_set("zm", key, raw_value)
                self.sd.get("var.A_sub_class").statusbox_append("账密已保存", "green")
            except Exception as e:
                self.sd.get("var.A_sub_class").statusbox_append(
                    f"账密保存至文件失败: {e}", "red"
                )

        ttk.Button(fm_1, text="更改", command=lambda: save()).pack(side=tk.LEFT)

        # *表格 ===========================
        fm_2 = ttk.Frame(fm_zm)
        fm_2.pack(padx=5, pady=5)

        ttk.Label(fm_2, text="双击以填充, 点击 '更改' 以保存", bootstyle="info").pack(pady=3)

        columns = ("loginmatch", "login", "pswdmatch", "pswd")
        column_widths = (100, 150, 80, 120)
        Lv = ttk.Treeview(
            fm_2,
            columns=columns,
            show="",
            height=len(self.settings.zm),
        )

        # 使用循环定义列
        # for col, width in zip(columns, column_widths):
        #     Lv.column(col, width=width)
        for col in columns:
            Lv.column(col)

        # 插入数据
        for item in self.settings.zm:
            Lv.insert("", "end", values=item)
        Lv.pack()

        def on_item_click(event):
            # 获取当前选中的项
            selected_items = Lv.selection()
            if selected_items:
                selected_item = selected_items[0]
                # 获取该项的值
                item_values = Lv.item(selected_item, "values")
                # 使用循环添加到 Entry
                for entry, value in zip(self.zm_comboboxes, item_values):
                    entry.delete(0, tk.END)
                    entry.insert(0, value)
            else:
                print("没有选中的项")

        # 绑定事件
        Lv.bind("<Double-1>", on_item_click)

        # * 更改bin文件路径 ===========================
        fm_3 = ttk.Frame(fm_zm)
        fm_3.pack(padx=5, pady=5, expand=True, fill=tk.X)
        fm_3_1 = ttk.Frame(fm_3)
        fm_3_1.pack(expand=True, fill=tk.X)

        ttk.Label(fm_3_1, text="zxic bin文件夹路径:").pack(side=tk.LEFT, padx=5)
        gbin_path = ttk.Entry(fm_3_1)
        gbin_path.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
        gbin_path.insert(0, self.sd.get("script.bin_path"))

        def change_bin_path():
            """更改bin文件夹路径"""
            folder_selected = filedialog.askdirectory()
            if folder_selected:
                self.sd.set(str(Path(folder_selected)), "script.bin_path")
                gbin_path.delete(0, tk.END)
                gbin_path.insert(0, self.sd.get("script.bin_path"))
                com_ini.ini_set("settings", "bin_path", self.sd.get("script.bin_path"))
            # 激活窗口
            self.root_zm.focus_force()

        ttk.Button(fm_3_1, text="更改", command=lambda: change_bin_path()).pack(
            side=tk.LEFT, padx=5
        )

        # *  ===========================
        fm_4 = ttk.Frame(fm_zm)
        fm_4.pack(padx=5, pady=5,expand=True, fill=tk.X)

        ttk.Label(fm_4, text="downver尝试次数:").pack(side=tk.LEFT, padx=5)
        spinbox = ttk.Spinbox(fm_4, from_=1, to=10, width=5)
        spinbox.pack(side=tk.LEFT, padx=5, pady=5)
        spinbox.set(self.sd.get("script.downver_count"))

        def save_spinbox():
            self.sd.set(int(spinbox.get()), "script.downver_count")
            com_ini.ini_set("settings", "downver_count", str(spinbox.get()))

        ttk.Button(fm_4, text="更改", command=lambda: save_spinbox()).pack(
            side=tk.LEFT, padx=5
        )

        # *  ===========================
        fm_sound = ttk.Frame(fm_zm)
        fm_sound.pack(side=tk.LEFT, padx=5, pady=5)

        # def save_sound_setting():
        #     # print(f"sound {self.sd.get('gui.tk_sound_enabled').get()}")
        #     sound_status = 1 - self.sd.get("gui.tk_sound_enabled").get()
        #     self.sd.get("gui.tk_sound_enabled").set(sound_status)
        #     com_ini.ini_set(
        #         "settings", "tk_sound_enabled", str(sound_status)
        #     )

        # print(f"sound {self.sd.get('gui.tk_sound_enabled').get()}")
        # ttk.Checkbutton(
        #     fm_sound,
        #     text="使用声音",
        #     variable=self.sd.get("gui.tk_sound_enabled"),
        #     onvalue=0,
        #     offvalue=1,
        #     command=save_sound_setting
        # ).pack(padx=5)

        # dic_sound = {1: "开启声音", 0: "关闭声音"}
        # for value, text in dic_sound.items():
        #     ttk.Radiobutton(
        #         fm_sound,
        #         text=text,
        #         variable=self.sd.get("gui.tk_sound_enabled"),
        #         value=value,
        #         command=lambda: com_ini.ini_set(
        #             "settings",
        #             "tk_sound_enabled",
        #             str(self.sd.get("gui.tk_sound_enabled").get()),
        #         ),
        #     ).pack(padx=5)
        if self.sd.get("var", "debug") == 1:
            # *  ===========================
            fm_debug = ttk.Frame(fm_zm)
            fm_debug.pack(padx=5, pady=5, expand=True, fill=tk.X)

            # 定义常用的 ttkbootstrap 按钮样式
            button_styles = [
                "primary", "secondary", "success", "info", "warning", "danger",
                "light", "dark", "outline-primary", "outline-secondary",
                "outline-success", "outline-info", "outline-warning", "outline-danger",
                "outline-light", "outline-dark"
            ]

            # 为每种样式创建按钮
            for style in button_styles:
                btn = ttk.Button(
                    fm_debug,
                    text=style,
                    bootstyle=style,
                    # 这里简单打印按钮样式，可根据需求修改
                    command=lambda s=style: print(f"Clicked {s} button")
                )
                btn.pack(side=tk.LEFT, padx=2, pady=2)

            fm_debug2 = ttk.Frame(fm_zm)
            fm_debug2.pack(padx=5, pady=5, expand=True, fill=tk.X)

            # 过滤出支持的标签样式，去除 outline- 开头的样式
            supported_label_styles = [style for style in button_styles if not style.startswith("outline-")]

            # 为每种支持的样式创建标签
            for style in supported_label_styles:
                lbl = ttk.Label(
                    fm_debug2,
                    text=f"{style}",
                    bootstyle=style
                )
                lbl.pack(side=tk.LEFT, padx=2, pady=2)


class ComMenu(zmGui):
    def __init__(self, sd, menubar):
        self.sd = sd
        self.menubar = menubar

        self.root = self.sd.get("var", "root")
        self.app_index = self.sd.get("var", "app_index")
        self.settings = self.sd.get("var", "settings")
        self.style = self.sd.get("var", "style")

        # self.root_zm = tk.Tk()
        self.root_zm = tk.Toplevel(self.root)
        self.root_zm.title("设置")
        zmGui.__init__(self)

        # # 更新窗口以获取准确的尺寸信息
        # self.root_zm.update_idletasks()
        # # 获取主窗口的位置和尺寸
        # main_x = self.root.winfo_x()
        # main_y = self.root.winfo_y()
        # main_width = self.root.winfo_width()
        # main_height = self.root.winfo_height()
        # # 获取设置窗口的尺寸
        # settings_width = self.root_zm.winfo_width()
        # settings_height = self.root_zm.winfo_height()
        # # 计算设置窗口的居中位置
        # x = main_x + (main_width - settings_width) // 2
        # y = main_y + (main_height - settings_height) // 2
        # # 设置设置窗口的位置
        # self.root_zm.geometry(f"+{x}+{y}")

        self.root_zm.protocol("WM_DELETE_WINDOW", self.close_settings_gui)
        self.root_zm.withdraw()
        # self.root_zm.mainloop()

    def addmenu(self):
        settings_menu = ttk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="设置", menu=settings_menu)

        settings_menu.add_command(
            label="设置", command=lambda: self.show_settings_gui()
        )
        settings_menu.add_command(
            label="打开配置文件(修改或需重启)",
            command=lambda: os.startfile(com_ini.config_file),
        )
        settings_menu.add_separator()
        settings_menu.add_command(
            label="更换固件",
            command=lambda: self.change_file_bin(self.sd.get("script.bin_path")),
        )
        settings_menu.add_command(
            label="打开固件文件夹",
            command=lambda: os.startfile(self.sd.get("script.bin_path")),
        )
        settings_menu.add_separator()
        settings_menu.add_command(
            label="打开程序文件夹",
            command=lambda: os.startfile(self.sd.get("var.A_ScriptDir")),
        )

        # * ==================
        style_menu = ttk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="外观", menu=style_menu)

        theme_menu = ttk.Menu(style_menu, tearoff=0)
        # style_menu.add_cascade(label="主题 ", menu=theme_menu)
        # for i in self.style.theme_names():
        #     theme_menu.add_command(
        #         label=f"{i}",
        #         command=lambda theme=i: self.sd.get("var", "instance").change_theme(theme),
        #     )

        trans_menu = ttk.Menu(style_menu, tearoff=0)
        style_menu.add_cascade(label="透明度 ", menu=trans_menu)
        for i in [f"{i:.1f}" for i in (1.0 - j * 0.1 for j in range(6))]:
            trans_menu.add_command(
                label=f"{float(i)*100:.0f}%", command=lambda alpha=i: [self.root.wm_attributes("-alpha", alpha), com_ini.ini_set("settings", "alpha", alpha)]
            )

    # def change_theme(self, theme):
    #     """更改应用程序的主题。"""
    #     self.style.theme_use(theme)
    #     if self.app_index == 1:
    #         com_ini.ini_set("settings", "theme", str(theme))
    #     else:
    #         com_ini.ini_set("settings", "theme_mult", str(theme))

    # def set_transparency(self, alpha):
    #     """设置窗口透明度，alpha 范围从 0.0 (完全透明) 到 1.0 (完全不透明)"""
    #     self.root.wm_attributes("-alpha", alpha)

    def change_file_bin(self, dst_folder):
        """更换固件"""
        A_sub_class = self.sd.get("var.A_sub_class")
        
        A_sub_class.statusbar_set(1, "选择中……", bootstyle="primary")
        # 打开文件夹选择对话框
        folder_selected = filedialog.askdirectory()
        if not folder_selected:
            A_sub_class.statusbar_set(1, "已取消选择", bootstyle="primary")

        # 定义要查找的文件名关键词
        file_names = ["uboot", "uboot_uart", "UPGRADE"]
        copied_files = set()  # 使用集合记录已复制的文件

        # 先删除目标文件夹中包含 file_names 的文件
        for name in file_names:
            for file in os.listdir(dst_folder):
                file_path = os.path.join(dst_folder, file)
                if (
                    os.path.isfile(file_path)
                    and name in file
                    and file.endswith(".bin")
                ):
                    try:
                        os.remove(file_path)
                        A_sub_class.statusbox_append(
                            f"已删除文件: {file}", "green"
                        )
                    except Exception as e:
                        A_sub_class.statusbox_append(
                            f"删除 {file} 失败: {e}", "red"
                        )

        A_sub_class.statusbox_append()

        for name in file_names:
            for file in os.listdir(folder_selected):
                file_path = os.path.join(folder_selected, file)
                if (
                    os.path.isfile(file_path)
                    and name in file
                    and file.endswith(".bin")
                ):
                    if file not in copied_files:
                        src_file = file_path
                        dst_file = os.path.join(dst_folder, file)
                        try:
                            shutil.copy2(src_file, dst_file)
                            copied_files.add(file)
                            A_sub_class.statusbox_append(
                                f"已复制文件: {file}", "green"
                            )
                        except Exception as e:
                            A_sub_class.statusbox_append(
                                f"复制 {file} 失败: {e}", "red"
                            )

        if copied_files:
            A_sub_class.statusbar_set(1, "已复制", bootstyle="primary")
            # 获取选择文件夹的名称
            folder_name = os.path.basename(folder_selected)
            # 构建 .name 文件
            name_file_path = os.path.join(dst_folder, f"{folder_name}.name")
            try:
                with open(name_file_path, "w") as f:
                    pass
                A_sub_class.statusbox_append(
                    f"已创建.name文件: {folder_name}.name", "green"
                )
            except Exception as e:
                A_sub_class.statusbox_append(
                    f"创建 {folder_name}.name 文件失败: {e}", "red"
                )
            # 复制完成后打开目标文件夹
            os.startfile(dst_folder)
        else:
            A_sub_class.statusbar_set(
                1, "未找到可复制的文件", bootstyle="primary"
            )

    def show_settings_gui(self):
        self.root_zm.deiconify()  # 显示窗口
        self.root_zm.focus_force()

    def close_settings_gui(self):
        self.root_zm.withdraw()  # 隐藏窗口而非销毁


# # *更改后(不)关闭
# frame_exit = tk.Frame(frame)
# frame_exit.pack()
# self.var_mm_exit = tk.IntVar(value=0)
# ttk.Radiobutton(
#     frame_exit,
#     text="更改后关闭",
#     variable=self.var_mm_exit,
#     value=0,
# ).pack(side=tk.LEFT, padx=5)
# ttk.Radiobutton(
#     frame_exit,
#     text="更改后不关闭",
#     variable=self.var_mm_exit,
#     value=1,
# ).pack(side=tk.LEFT, padx=5)

# # *串口frame
# frame_3 = tk.Frame(frame)
# frame_3.pack(padx=5, pady=5)
# ttk.Label(frame_3, text="更改后必须重新打开串口").grid(row=0, column=1,columnspan=2)

# ttk.Label(frame_3, text="波特率:").grid(row=1, column=1)
# baudrate = [380400, 230400, 115200, 57600, 38400, 19200, 14400, 9600, 4800, 2400, 1200, 600, 300]
# baudrate_bobox = ttk.Combobox(frame_3, state="readonly", values=baudrate)
# baudrate_bobox.grid(row=1, column=2,pady=5)
# baudrate_bobox.set(self.baudrate)

# ttk.Label(frame_3, text="超时:").grid(row=2, column=1)
# timeout=[None,1,3,5]
# timeout_bobox =ttk.Combobox(frame_3,values=timeout)
# timeout_bobox.grid(row=2, column=2,pady=5)
# timeout_bobox.set(self.timeout)

# ttk.Label(frame_3, text="停止位:").grid(row=3, column=1)
# stopbits=[1,1.5,2]
# stopbits_bobox=ttk.Combobox(frame_3, state="readonly",values=stopbits)
# stopbits_bobox.grid(row=3, column=2,pady=5)
# stopbits_bobox.set(self.stopbits)

# ttk.Label(frame_3, text="数据位:").grid(row=4, column=1)
# bytesize=[5,6,7,8]
# bytesize_bobox=ttk.Combobox(frame_3, state="readonly",values=bytesize)
# bytesize_bobox.grid(row=4, column=2,pady=5)
# bytesize_bobox.set(self.bytesize)

# ttk.Label(frame_3, text="校验位:").grid(row=5, column=1)
# parity=['N', 'E', 'O', 'M', 'S']
# parity_bobox=ttk.Combobox(frame_3, state="readonly",values=parity)
# parity_bobox.grid(row=5, column=2,pady=5)
# parity_bobox.set(self.parity)

# def save_comSettings():
#     """保存串口设置"""
#     self.baudrate = int(baudrate_bobox.get())
#     self.timeout = int(timeout_bobox.get())
#     self.stopbits = float(stopbits_bobox.get())
#     self.bytesize = int(bytesize_bobox.get())
#     self.parity = parity_bobox.get()
#     try:
#         com_ini.ini_set("com", "baudrate", str(self.baudrate))
#         com_ini.ini_set("com", "timeout", str(self.timeout))
#         com_ini.ini_set("com", "stopbits", str(self.stopbits))
#         com_ini.ini_set("com", "bytesize", str(self.bytesize))
#         com_ini.ini_set("com", "parity", self.parity)

#         if self.app_index==1:
#             self.statusbox_append(f"保存串口设置成功", "green")
#         self.close_settings_gui()
#     except Exception as e:
#         if self.app_index==1:
#             self.statusbox_append(f"保存串口设置失败: {e}")

# ttk.Button(frame_3, text="更改", command=lambda: save_comSettings()).grid(
#     row=6, column=2, pady=5
# )
