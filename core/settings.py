from tkinter import font
import tkinter.font as tkfont
from pathlib import Path

import core.com_ini as com_ini

class Settings:
    def __init__(self):
        self.font1 = "Lucida Console"
        self.font2 = "微软雅黑"
        self.font3 = "黑体"

        # self.font_default_size = tkfont.Font(family="微软雅黑",size=13)
        self.font_output_area = tkfont.Font(family=self.font1, size=12)
        self.font_status_area = tkfont.Font(family=self.font2, size=11)
        self.font_status_bar = tkfont.Font(family=self.font2, size=14, weight="bold")

        # *** 声音
        sound_dir = Path(com_ini.current_dir_path) / ".sounds"
        self.sound_success = sound_dir / "success.wav"
        self.sound_info = sound_dir / "info.wav"
        self.sound_fail = sound_dir / "fail.wav"

        # *** 颜色
        self.color_light_yellow = "#eedb91"
        self.color_purple = "#7272FF"
        self.color_light_blue = "#91eeee"
        self.color_success = "#90EE90"
        self.color_red = "red"

        # 颜色组
        self.color_group = [
            "#EE9191",
            "#EEA391",
            "#EEB691",
            "#EEC991",
            "#EEDB91",
            "#EEEE91",
            "#DBEE91",
            "#C9EE91",
            "#B6EE91",
            "#A3EE91",
            "#91EE91",
            "#91EEA3",
            "#91EEB6",
            "#91EEC9",
            "#91EEDB",
            "#91EEEE",
            "#91DBEE",
            "#91C9EE",
            "#91B6EE",
            "#91A3EE",
            "#9191EE",
            "#A391EE",
            "#B691EE",
            "#C991EE",
            "#DB91EE",
            "#EE91EE",
            "#EE91DB",
            "#EE91C9",
            "#EE91B6",
            "#EE91A3",
        ]

        # * 所有已知账密
        self.zm_known = [
            ["Login:", "UserName:"],
            ["cmiot", "root", "admin", "telecomadmin", "CMCCAdmin"],
            ["PassWord:", "Password:", "Please input uboot password:"],
            [
                "Iot@10086",
                "UM@Pon521",
                "1234",
                "nE7jA%5m",
                "system",
                "root~!@#$%",
                "admin~!@#$%",
                "admin!@#$%",
                "9K&53#@3pg",
                "3qr%^&BHJ$",
                "aDm8H%MdA",
                "s2@We3%Dc#",
            ],
        ]
        # * 预设账密组合
        self.zm = [
            ["Login:", "cmiot", "Password:", "Iot@10086"],
            ["UserName:", "root", "PassWord:", "UM@Pon521"],
            [
                "Login: ; UserName:",
                "cmiot ; root",
                "Password: ; PassWord:",
                "Iot@10086 ; UM@Pon521",
            ],
            ["", "", "password:", "admin!@#$%"],
            ["UserName:", "admin", "PassWord:", "1234"],
            ["UserName:", "telecomadmin", "Password:", "nE7jA%5m"],
            ["UserName:", "admin", "Password:", "1234"],
            ["Login:", "telecomadmin", "Password:", "nE7jA%5m"],
        ]

        self.nand_erase_127_128 = [
            "nand erase 0x04a00000 0x00400000",
            "nand erase 0x05600000 0x00200000",
            "nand erase 0x04e00000 0x00800000",
            "nand erase 0x04400000 0x00600000",
            "nand erase 0x05c00000 0x00200000",
        ]
        self.nand_erase_127s_128s = [
            "nand erase 0x09c00000 0x00400000",
            "nand erase 0x0a000000 0x01000000",
            "nand erase 0x04200000 0x00600000",
        ]

        self.serial_ip = [
            "192.168.1.100",
            "192.168.1.101",
            "192.168.1.102",
            "192.168.1.103",
            "192.168.1.104",
            "192.168.1.105",
            "192.168.1.106",
            "192.168.1.107",
            "192.168.1.108",
        ]

        self.serial_command = [
            "downver boot",
            "reset",
            "downver version",
            "nand erase.chip",
        ]
        self.serial_command2 = [
            "x",
            "g",
            "setenv serverip 192.168.1.100",
            "setenv serverip 192.168.1.101",
            "setenv serverip 192.168.1.102",
            "setenv serverip 192.168.1.103",
            "flash 0 80020000 2000000",
            "flash 0 0x80020000 0x2000000",
        ]
        self.telnet_command = [
            "cat /proc/version",
            "sismac 2 2182",
            "sidbg 2 BoardControl vt fxs 0 0",
            "sidbg 2 BoardControl vt stop 0 0",
        ]
        self.serial_command_combobox = []
        self.serial_command_combobox.extend(self.serial_command)
        self.serial_command_combobox.append("")
        self.serial_command_combobox.extend(self.serial_command2)
        self.serial_command_combobox.append("")
        self.serial_command_combobox.extend(self.telnet_command)
        self.serial_command_combobox.append("")
        self.serial_command_combobox.extend(self.zm_known[1])
        self.serial_command_combobox.append("")
        self.serial_command_combobox.extend(self.zm_known[3])
        self.serial_command_combobox.append("")
        self.serial_command_combobox.extend(self.nand_erase_127_128)
        self.serial_command_combobox.append("")
        self.serial_command_combobox.extend(self.nand_erase_127s_128s)
