import subprocess

import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

# 定义包含两条命令的列表
commands = ["windres app.rc -O coff -o app.res", "gcc run.c app.res -o run.exe"]

for command in commands:
    try:
        # 执行当前命令
        result = subprocess.run(
            command, shell=True, check=True, capture_output=True, text=True
        )
        print(f"{command} 命令执行成功，输出如下：")
        print(result.stdout)
    except subprocess.CalledProcessError as e:
        print(f"{command} 命令执行失败，错误信息如下：{e.stderr}")
        break  # 若有命令失败，停止后续命令的执行
    except Exception as e:
        print(f"执行 {command} 时出现错误: {e}")
        break  # 若有其他错误，停止后续命令的执行
else:
    print("两条命令均执行成功。")
