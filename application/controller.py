# -*- coding: utf-8 -*-
# ****************************************************
# Author: xiong421
# Create: 2025/5/4 17:54
# Filename: application.py
# Description:
# ***************************************************
from core import *
from public import *
from task_list.task import *


# region 用于跨平台ANSI支持
init()
# endregion
# region 全局消息队列
output_queue = Queue()
hotkey_lock = Lock()


# endregion

# region check_admin 检查管理员权限
def check_admin():
    """检查管理员权限"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False


# endregion
# region exit_program 退出程序
def exit_program():
    """退出程序"""
    print("\n程序已退出")
    os._exit(0)


# endregion
# region clear_output_area 清空输出区域
def clear_output_area():
    """清空输出区域"""
    # 移动到输出区域起始位置
    sys.stdout.write(f"\x1b[{HELP_LINES + 1};1H")
    # 清除从光标到屏幕末尾的内容
    sys.stdout.write("\x1b[J")
    sys.stdout.flush()


#  endregion
# region print_output 向输出区域添加内容
def print_output(*args, color=Fore.GREEN):
    """
    向输出区域添加内容
    print(Fore.RED + "红色文字" + Style.RESET_ALL)
    print(Back.GREEN + "绿色背景" + Style.RESET_ALL)
    print(Fore.YELLOW + Back.BLUE + "黄字蓝底" + Style.RESET_ALL)
    """
    content = "".join(map(str, args))
    content = color + str(content) + Style.RESET_ALL
    output_queue.put(content)


# endregion
# region refresh_ui 刷新界面线程
def refresh_ui():
    """刷新界面线程"""
    try:
        while True:
            if not output_queue.empty():
                clear_output_area()

                # 获取并打印队列中的所有内容
                sys.stdout.write(f"\x1b[{HELP_LINES + 1};1H")
                while not output_queue.empty():
                    line = output_queue.get()
                    print(line)

                sys.stdout.flush()
            time.sleep(0.1)
    except Exception as e:
        print_output(f"刷新界面线程异常,请重启 {e}")


# endregion
# region register_hotkey 注册全局快捷键
def register_hotkey(hotkey, callback):
    """注册全局快捷键，带防抖和互斥处理"""

    def wrapped_callback():
        global LAST_TRIGGER_TIME
        current_time = time.time()
        # 如果距离上次触发时间太短，则跳过
        if current_time - LAST_TRIGGER_TIME < DEBOUNCE_TIME:
            return

        # 如果已经有回调在执行，则跳过
        if not hotkey_lock.acquire(blocking=False):
            return

        try:
            LAST_TRIGGER_TIME = current_time
            # 执行回调函数
            callback()
        finally:
            # 确保锁被释放
            hotkey_lock.release()

    """注册全局快捷键"""
    keyboard.add_hotkey(
        hotkey,
        wrapped_callback,
        suppress=HOT_SOFT_KEY  # 禁用默认的快捷键处理
    )


# endregion
# region show_help 显示静态帮助信息
def show_help():
    # * - {Fore.GREEN}Ctrl+m{Style.RESET_ALL} : 手机模式,自动连接
    """显示静态帮助信息"""
    help_text = dedent(f""" {'*' * 12} <<来财{LC_VERSION}>>使用说明 群982685331:{'*' * 12}
    * 已注册快捷键：
    * - {Fore.GREEN}Ctrl+b{Style.RESET_ALL} : 绑定句柄,鼠标所在位置窗口
    
    * - {Fore.GREEN}Ctrl+1{Style.RESET_ALL} : 进入截图模式,以下快捷键立即生效
                    0 {Fore.GREEN}↑↓←→{Style.RESET_ALL} 可以微调鼠标
                    1.{Fore.GREEN}esc{Style.RESET_ALL}或{Fore.GREEN}右键{Style.RESET_ALL} 退出
                    2.{Fore.GREEN}长按左键{Style.RESET_ALL}拖动画框,可用于截图范围 or 多点找色范围
                    3.{Fore.GREEN}ctrl+s{Style.RESET_ALL}根据如下规则保存并复制到粘贴板
                        3.1 找图格式            有画框,无红点,生成找图格式并保存图片,支持多个画框
                        3.2 多点找色            有画框,且有2个红点及以上且在画框内
                        3.3 范围找色            有画框,且只有一个红点且在画框内
                        3.4 极限范围多点找色    无画框,且有2个红点及以上,(相当于多点比色) 
                        3.5 单点比色            无画框,且只有1个红点
                        3.6 格式错误            不符合以上规则
                    4.{Fore.GREEN}单击左键{Style.RESET_ALL},可绘制红点,将应用 多点找色|范围找色|极限范围多点找色|单点比色,
                    5.{Fore.GREEN}ctrl+e{Style.RESET_ALL},重命名图片,调色,当画框后,在按ctrl+e,弹出输入框
                    6.{Fore.GREEN}ctrl+z{Style.RESET_ALL},自动生成多点找色-轮廓模式,当画框后,在按ctrl+z,自动生成多点找色
                    7.{Fore.GREEN}ctrl+x{Style.RESET_ALL},自动生成多点找色-亮度模式,当画框后,在按ctrl+x,自动生成多点找色
                    
    * - {Fore.GREEN}Ctrl+2{Style.RESET_ALL} : 测试找图找色,测试结果以dxGame为主
            {Fore.GREEN}esc{Style.RESET_ALL}或{Fore.GREEN}右键{Style.RESET_ALL} 退出
    * - {Fore.GREEN}Ctrl+3{Style.RESET_ALL} : 打开配置文件
    * - {Fore.GREEN}Ctrl+4{Style.RESET_ALL} : 重新载入配置
    * - {Fore.GREEN}Ctrl+Shift+Q{Style.RESET_ALL} : 退出程序
    *
    * 特性说明：
    * 1. 需要管理员权限运行
    * 2. 下方为实时输出区域
    {'*' * 40}
    """)
    print(Fore.WHITE + help_text + Style.RESET_ALL)


# endregion
# region main 主函数
def main():
    # 检查管理员权限
    if not check_admin():
        print("请以管理员权限运行此程序！")
        time.sleep(3)
        return

    def func(login_message: str):
        if login_message != "sf23424sdfsf@123":
            print("登录失败！", login_message)
            return
        # 显示帮助信息
        show_help()
        # 启动界面刷新线程
        threading.Thread(target=refresh_ui, daemon=True).start()

        # 初始化配置
        init_config(print_output)
        # 初始化截图
        init_dx(print_output)
        # 注册快捷键
        reg_hotkey(register_hotkey, print_output)
        # 注册退出快捷键
        register_hotkey('ctrl+shift+q', exit_program)

    # 主循环保持运行,创建tk窗口并隐藏
    root = tk.Tk()
    # gl_info.root = root
    # root.withdraw()
    #
    # url = "http://", "139.159.200.241", ":40001", "/verify"
    # token = "sdfsd234234", "@45642121sf"
    # try:
    #     LoginWin("".join(url), "".join(token), func, root)
    #     root.mainloop()
    # except Exception as e:
    #     print_output(f"登录窗口异常,请重启 {e}")
    func("sf23424sdfsf@123")
    root.withdraw()
    root.mainloop()
# endregion
