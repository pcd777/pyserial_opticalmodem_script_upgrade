import json, sys
from pathlib import Path


class Json_manager:
    def __init__(self, json_filePath):
        # json文件路径
        self.json_filePath = Path(json_filePath)
        # 默认设置
        self.default_settings = {
            "window_position": (100, 100),
            "window_size": (800, 650),
            "window_state": "normal",  # 默认窗口状态为常规状态
            # 其他设置项...    
        }
        # 加载设置到变量
        self.settings_json = self.load_settings()

    def load_settings(self):
        """加载设置"""
        if not self.json_filePath.exists():
            self.save_settings(self.default_settings)
            return self.default_settings
        else:
            with open(self.json_filePath, "r", encoding="utf-8") as file:
                settings = json.load(file)
            return settings

    def save_settings(self, settings):
        """保存设置"""
        try:
            with open(self.json_filePath, "w", encoding="utf-8") as file:
                json.dump(settings, file, indent=4)
        except Exception as e:
            print(f"Error saving settings: {e}")

    def update_settings(self, **kwargs):
        """更新设置并保存"""
        self.settings_json.update(kwargs)
        self.save_settings(self.settings_json)


def loadSettings(json_filePath, instance, app_index=None, G=None):
    """加载设置"""
    json_manager = Json_manager(json_filePath)
    settings_json = json_manager.settings_json
    root = instance.root

    # 设置窗口位置和大小
    root.geometry(
        f"{settings_json['window_size'][0]}x{settings_json['window_size'][1]}+{settings_json['window_position'][0]}+{settings_json['window_position'][1]}"
    )
    # 设置窗口状态
    root.state(settings_json["window_state"])

    # 绑定关闭事件
    def on_closing(root):
        # 在窗口关闭时保存设置
        window_position = root.winfo_x(), root.winfo_y()
        window_size = root.winfo_width(), root.winfo_height() + 20
        window_state = root.state()

        if window_state == "zoomed":
            json_manager.update_settings(
                window_state=window_state,
            )
        elif window_state == "normal":
            json_manager.update_settings(
                window_state=window_state,
                window_position=window_position,
                window_size=window_size,
            )
        # if app_index == 1:
        # tab
        # notebook = root.notebook
        # selected_tab = notebook.select()
        # tab = notebook.tab(selected_tab, "text")
        # com_ini.ini_set("settings", "tab_index", tab)

        #     com_ini.ini_set(
        #         "settings",
        #         "scrolledtext_hight",
        #         str(
        #             math.floor(
        #                 G.output_area.winfo_height()
        #                 / G.settings.font_output_area.metrics("linespace")
        #             )
        #         ),
        #     )

        for c in instance.sub_classes:
            c.close_serial_port()
        root.destroy()
        sys.exit()

    root.protocol("WM_DELETE_WINDOW", lambda: on_closing(root))

if __name__ == "__main__":
    import os
    import tkinter as tk
    from tkinter import ttk

    class WindowSettingsApp:
        def __init__(self, root):
            self.root = root
            self.root.title("窗口设置示例")

    filepath_abs = Path(__file__).resolve()
    dirpath_abs = filepath_abs.parent

    # root
    root = tk.Tk()
    # app
    app = WindowSettingsApp(root)
    # json文件路径
    json_filePath = dirpath_abs / "settings.json"
    # 设置类
    json_manager = Json_manager(json_filePath)
    settings_json = json_manager.settings_json

    # 绑定关闭事件
    def on_closing(root):
        # 在窗口关闭时保存设置
        window_position = root.winfo_x(), root.winfo_y()
        window_size = root.winfo_width(), root.winfo_height()
        window_state = root.state()
        if window_state == "iconic":
            window_state = "normal"
        if window_state == "zoomed":
            json_manager.update_settings(
                window_state=window_state,
            )
        elif window_state == "normal":
            json_manager.update_settings(
                window_position=window_position,
                window_size=window_size,
                window_state=window_state,
            )
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", lambda: on_closing(root))
    # 设置窗口位置和大小
    root.geometry(
        f"{settings_json['window_size'][0]}x{settings_json['window_size'][1]}+{settings_json['window_position'][0]}+{settings_json['window_position'][1]}"
    )
    # 设置窗口状态
    root.state(settings_json["window_state"])

    # 运行
    root.mainloop()
