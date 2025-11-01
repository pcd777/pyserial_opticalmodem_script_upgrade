# from tkinter import ttk
import ttkbootstrap as ttk

from core.settings import Settings


class Style:
    def __init__(self):
        self.settings = Settings()

        self.style = ttk.Style()

        # auto
        self.auto_up_colors = [
            "第0项",
            self.settings.color_group[21],
            self.settings.color_group[10],
            self.settings.color_group[18],
            self.settings.color_group[0],
            self.settings.color_group[5],
            self.settings.color_group[3],
        ]

        self.style.configure("My_1.TCheckbutton", background=self.auto_up_colors[1])
        self.style.configure("My_1.TButton", background=self.auto_up_colors[1])
        self.style.configure("My_2.TCheckbutton", background=self.auto_up_colors[2])
        self.style.configure("My_2.TButton", background=self.auto_up_colors[2])
        self.style.configure("My_3.TCheckbutton", background=self.auto_up_colors[3])
        self.style.configure("My_3.TButton", background=self.auto_up_colors[3])
        self.style.configure("My_4.TCheckbutton", background=self.auto_up_colors[4])
        self.style.configure("My_4.TButton", background=self.auto_up_colors[4])

        self.style.configure("Enter.TCheckbutton", background=self.auto_up_colors[5])

        self.style.configure("My_5.TCheckbutton", background=self.auto_up_colors[6])
        self.style.configure("My_5.TButton", background=self.auto_up_colors[6])
        # cm113z
        self.style.configure(
            "cm113z_light_blue.TButton",
            foreground="blue",
            background=self.settings.color_light_blue,
        )
        self.style.map("cm113z_light_blue.TButton", background=[("active", "blue")])
        self.style.configure(
            "cm113z_light_yellow.TButton",
            foreground="orange",
            background=self.settings.color_light_yellow,
        )
        self.style.map("cm113z_light_yellow.TButton", background=[("active", "orange")])
