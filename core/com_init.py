import core.com_ini as com_ini
import tkinter as tk


class com_init:
    def __init__(self):
        self.root.option_add("*Font", ("微软雅黑"))

        self.shared_vars = {
            "gui": {
                "tk_zxic_type": tk.IntVar(
                    value=com_ini.ini_read("settings", "tk_zxic_type")
                ),
                "tk_up_way": tk.IntVar(value=com_ini.ini_read("settings", "tk_up_way")),
                "tk_sound_enabled": tk.IntVar(
                    value=com_ini.ini_read("settings", "tk_sound_enabled", 1)
                ),
            },
            "var": {
                "instance": self,
                "root": self.root,
                "app_index": self.app_index,
                "debug": self.debug,
                "settings": self.settings,
                "style": self.style,
                "A_ScriptDir": self.A_ScriptDir,
                "test": None,
            },
            "script": {
                # "target_username": com_ini.ini_read("zm", "target_username"),
                # "username": com_ini.ini_read("zm", "username"),
                # "target_password": com_ini.ini_read("zm", "target_password"),
                # "password": com_ini.ini_read("zm", "password"),
                "bin_path_default": self.A_ScriptDir / "UpgradeFile",
                "bin_path": com_ini.ini_read("settings", "bin_path", "D:\\CRT_tmp"),
                "downver_count": int(com_ini.ini_read("settings", "downver_count", 4)),
            },
            "serial": {
                "station_com_ports": [
                    i.strip()
                    for i in com_ini.ini_read("settings", "station_com_ports").split(
                        ","
                    )
                    if i.strip()
                ],
                "encoding": str(com_ini.ini_read("com", "encoding", "utf-8")),
                "baudrate": int(com_ini.ini_read("com", "baudrate", 115200)),
                "timeout": int(com_ini.ini_read("com", "timeout", 1)),
                "stopbits": float(com_ini.ini_read("com", "stopbits", 1)),
                "bytesize": int(com_ini.ini_read("com", "bytesize", 8)),
                "parity": com_ini.ini_read("com", "parity", "N"),
            },
        }

        combobox_vars = ["target_username", "username", "target_password", "password"]
        for i in combobox_vars:
            value = com_ini.ini_read("zm", i)
            processed_value = value.split(";") if value != "" else ""
            self.shared_vars["script"][i] = (
                "" if processed_value == "" else [j.strip() for j in processed_value]
            )

        ini_bin_path = com_ini.ini_read("settings", "bin_path", "default")
        if ini_bin_path == "" or ini_bin_path == "default":
            self.shared_vars["script"]["bin_path"] = self.shared_vars["script"][
                "bin_path_default"
            ]
        else:
            self.shared_vars["script"]["bin_path"] = ini_bin_path

        ch_files_str = com_ini.ini_read("settings", "ch_filenames", "")
        ch_filenames = (
            [i.strip() for i in ch_files_str.split(",") if i.strip()]
            if ch_files_str
            else []
        )
        len_ch_files = len(ch_filenames)
        self.shared_vars["ch_dic"] = {
            "ch_filenames": ch_filenames,
            "ch_paths": [self.A_ScriptDir / ch_file for ch_file in ch_filenames],
            "ch_last_modified_time": {},
            "ch_codes": [None] * len_ch_files,
            "ch_parsed_codes": [None] * len_ch_files,
            "ch_fn_names": [None] * len_ch_files,
            "ch_flattened_fn_names": [],
            "ch_namespace": {"self": self},
            "ch_prefix": "sp_",
            "ch_settings": {},
        }

        self.match_strs = [
            i.strip()
            for i in com_ini.ini_read("settings", "match_strs").split(",")
            if i.strip()
        ]

        self.tk_station_count = tk.IntVar(
            value=com_ini.ini_read("settings", "tk_station_count")
        )

        self.saved_theme = com_ini.ini_read("settings", "theme")
        self.saved_theme_mult = com_ini.ini_read("settings", "theme_mult")
