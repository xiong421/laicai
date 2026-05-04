# -*- coding: utf-8 -*-
# ****************************************************
# Author: xiong421
# Create: 2025/5/4 19:38
# Filename: task.py
# Description: 
# ***************************************************
import os

import cv2

from core import *
from public import *

LC_VERSION = "0.0.9"
# region 初始化配置
def init_config(print_output):
    try:
        config_path = os.path.join(get_real_path(), "config.ini")
        gl_info.config = ConfigHandler(path=config_path)
        if os.path.exists(config_path):
            gl_info.config.读取本地配置文件()
        # 如果配置key不存在则添加
        if gl_info.config.get("全局配置", {}).get("图片路径") is None:
            gl_info.config.添加("全局配置", "图片路径", "image")
        if gl_info.config.get("全局配置", {}).get("单点矩形误差") is None:
            gl_info.config.添加("全局配置", "单点矩形误差", 5)
        if gl_info.config.get("全局配置", {}).get("默认格式") is None:
            gl_info.config.添加("全局配置", "默认格式", "大漠")
        if gl_info.config.get("全局配置", {}).get("找图默认偏色") is None:
            gl_info.config.添加("全局配置", "找图默认偏色", "030303")
        if gl_info.config.get("全局配置", {}).get("找图默认相似度") is None:
            gl_info.config.添加("全局配置", "找图默认相似度", 0.9)
        if gl_info.config.get("全局配置", {}).get("找色默认偏色") is None:
            gl_info.config.添加("全局配置", "找色默认偏色", "030303")
        if gl_info.config.get("全局配置", {}).get("找色默认相似度") is None:
            gl_info.config.添加("全局配置", "找色默认相似度", 1.0)
        if gl_info.config.get("全局配置", {}).get("自动生成多点找色数量") is None:
            gl_info.config.添加("全局配置", "自动生成多点找色数量", 10)
        # 生成默认模板模式，如果大漠模板不存在则创建
        if not gl_info.config.get("大漠"):
            gl_info.config.添加("大漠", "偏色连接符", "-")
            gl_info.config.添加("大漠", "多点找色连接符", "|")
            gl_info.config.添加("大漠", "找图", '[{x1}, {y1}, {x2}, {y2}, "{name}","{delta_color}", {sim}, 0]')
            gl_info.config.添加("大漠", "多点找色", '[{x1}, {y1}, {x2}, {y2}, "{first_color}", "{offset_color}", {sim}, 0]')
            gl_info.config.添加("大漠", "极限范围多点找色", '[{x1}, {y1}, {x2}, {y2}, "{first_color}", "{offset_color}", {sim}, 0]')
            gl_info.config.添加("大漠", "范围找色", '[{x1}, {y1}, {x2}, {y2}, "{color}", {sim}, 0]')
            gl_info.config.添加("大漠", "单点比色", '[{x1}, {y1}, "{color}", {sim}]')
        if not gl_info.config.get("autogo"):
            gl_info.config.添加("autogo", "偏色连接符", "-")
            gl_info.config.添加("autogo", "多点找色连接符", ",")
            gl_info.config.添加("autogo", "找图", '{x1}, {y1}, {x2}, {y2}, "&{name}", true, 1.0, {sim}')
            gl_info.config.添加("autogo", "多点找色", '{x1}, {y1}, {x2}, {y2}, "{first_color}, {offset_color}", {sim}, 0')
            gl_info.config.添加("autogo", "极限范围多点找色", '{x1}, {y1}, {x2}, {y2}, "{first_color}, {offset_color}", {sim}, 0')
            gl_info.config.添加("autogo", "范围找色", '{x1}, {y1}, {x2}, {y2}, "{color}", {sim}, 0')
            gl_info.config.添加("autogo", "单点比色", '{x1}, {y1}, "{color}", {sim}')
        gl_info.config.写入本地配置文件()
        return True
    except Exception as e:
        print_output(f"初始化配置文件失败 {e}")


# endregion
# region 初始化dx
def init_dx(print_output):
    gl_info.dx = DX()
    gl_info.hwnd = user32.GetDesktopWindow()
    gl_info.desk_hwnd = gl_info.hwnd




# endregion
# region 注册快捷键
def reg_hotkey(register_hotkey, print_output):
    # 注册示例快捷键
    register_hotkey('ctrl+b', lambda: get_hwnd(print_output))  # 获取句柄
    register_hotkey('ctrl+m', lambda: get_adb(print_output))  # 安卓模式
    register_hotkey('ctrl+1', lambda: capture_screen(print_output))  # 截图功能
    register_hotkey('ctrl+2', lambda: test_find_image_colors(print_output))  # 测试找图找色
    register_hotkey('ctrl+3', lambda: open_config(print_output))  # 打开配置文件
    register_hotkey('ctrl+4', lambda: reload_config(print_output))  # 重新加载配置文件到内存


# endregion
# region 获取句柄
def get_hwnd(print_output):
    hwnd = gl_info.dx.GetMousePointWindow()
    gl_info.hwnd = hwnd
    title = gl_info.dx.GetWindowTitle(hwnd)
    class_ = gl_info.dx.GetWindowClass(hwnd)
    rect = gl_info.dx.GetWindowRect(hwnd)
    size = rect[2] - rect[0], rect[3] - rect[1]
    size2 = gl_info.dx.GetClientSize(hwnd)

    print_output(f"当前窗口句柄：{hwnd},标题:{title},类名:{class_},窗口大小:{size},客户区大小:{size2}")
    gl_info.dx.SetClipboard(f'"{class_}","{title}"')


# endregion
# region 安卓模式
def get_adb(print_output):
    gl_info.dx.screenshot = ADBCapture(print_output)


# endregion
# region 截图功能
def capture_screen(print_output):
    if gl_info.screen_type:
        return
    gl_info.screen_type = True
    screenshot = gl_info.config.get("全局配置", {}).get("截图模式")
    if screenshot == -1: # dxgi
        gl_info.dx.screenshot = DXGI(gl_info.hwnd)

    elif screenshot == 0: # gdi 前台模式
        gl_info.dx.screenshot = Display_gdi(gl_info.hwnd, mode=0)

    elif screenshot == 1: # gdi 后台模式
        gl_info.dx.screenshot = Display_gdi(gl_info.hwnd, mode=1)

    elif screenshot == 2: # gdi 窗口模式
        gl_info.dx.screenshot = Display_gdi(gl_info.hwnd, mode=2)
    else:
        print_output("截图模式错误")
        return
    gl_info.left_top = 0,0
    try:
        screen = gl_info.dx.Capture()
    except Exception as e:
        print_output(f"截图失败 {e},请按ctrl+b绑定句柄")
        return
    if screen is None:
        print_output("截图失败")
        return
    ScreenshotApp(screen)


#  endregion
# region 测试找图找色
def test_find_image_colors(print_output):
    if gl_info.screen_type:
        return
    gl_info.screen_type = True
    try:
        dx = gl_info.dx
        dx.SetPath(PACKAGE_PATH)
        dx.screenshot.set_hwnd(gl_info.desk_hwnd)  # 恢复桌面窗口,方便截图
        img = gl_info.dx.Capture()
        dx.screenshot.set_hwnd(gl_info.hwnd)
        if gl_info.ms:
            ms = eval(gl_info.ms)
            try:
                res, x, y = for_ms(dx, [ms])
                print_output(f"测试结果:{res},{x},{y}")

                # todo 后续这里画框显示,并闪烁,方便调试
                class ScreenshotApp(tkinter.Toplevel):  # 子窗口
                    def __init__(self, mv_img):
                        super().__init__()
                        self.capture = mv_img  # 截图
                        self.tk_image = None  # tk图片
                        self.canvas = None  # 画布
                        self.setup_ui()

                    def setup_ui(self):
                        # 设置无边框全屏窗口
                        self.attributes("-fullscreen", True)
                        self.overrideredirect(True)  # 隐藏标题栏和底部
                        self.focus_force()  # 强制焦点
                        # self.root.attributes("-alpha", 0.3)  # 半透明背景
                        self.attributes("-topmost", True)  # 强制置顶

                        # 创建画布
                        self.canvas = tk.Canvas(self, cursor="cross")
                        self.canvas.pack(fill=tk.BOTH, expand=True)
                        self.bind("<Button-1>", self.cancel, add=True)  # 按下左键取消
                        self.bind("<Button-3>", self.cancel, add=True)  # 右键取消
                        self.bind("<Escape>", self.cancel, add=True)  # 按下Esc取消

                        # 截图并显示
                        img_bytes = MiniOpenCV.to_ppm_bytes(self.capture)
                        self.tk_image = tk.PhotoImage(data=img_bytes, format="ppm")
                        self.canvas.create_image(0, 0, image=self.tk_image, anchor=tk.NW)
                        x1, y1, x2, y2 = get_ms_rect(gl_info.ms)
                        self.draw_location(x1, y1, x2, y2)

                    def draw_location(self, x1, y1, x2=None, y2=None):
                        if x2 is None or y2 is None:
                            x2 = x1 + 10
                            y2 = y1 + 10
                        # 加上桌面句柄偏移
                        x1, y1, x2, y2 = x1 + gl_info.left_top[0], y1 + gl_info.left_top[1], x2 + gl_info.left_top[0], y2 + gl_info.left_top[1]
                        # 画框
                        rect_id = self.canvas.create_rectangle(x1, y1, x1, y1, outline="red", width=5)
                        self.canvas.coords(rect_id, x1, y1, x2, y2)
                        # 画点
                        _x, _y = x + gl_info.left_top[0], y + gl_info.left_top[1]
                        self.canvas.create_oval(_x - 5, _y - 5, _x + 5, _y + 5, fill="green", outline="green", width=5)
                        # 画提示文字 绘制提示文字在框的左上角or右上角
                        if x1 < self.canvas.winfo_width() // 2:
                            _x = x2 + 10
                            _y = y1
                        else:
                            _x = x1 - 10
                            _y = y1
                        self.canvas.create_text(_x, _y, text=f"{x, y}", fill="#ff4826", tags="location", anchor=tk.W,
                                                font=('Verdana', 9, 'bold'))

                    def cancel(self, event=None):
                        cancel_window(self)

                    def run(self):
                        self.mainloop()

                ScreenshotApp(img)
            except Exception as e:
                print_output(f"测试失败:错误代码:{e}")
        else:
            print_output("未设置ms")
        dx.screenshot.set_hwnd(gl_info.desk_hwnd)  # 恢复桌面窗口,方便截图
    except Exception as e:
        print_output(f"测试失败:{e}")


# endregion
# region 打开配置文件
def open_config(print_output):
    config_path = os.path.join(PACKAGE_PATH, "config.ini")
    os.system(f"start {config_path}")


# endregion
# region 重新载入配置文件
def reload_config(print_output):
    if init_config(print_output):
        print_output("配置文件已重新载入")


# endregion
# region 数组颜色转rgb
def color_to_rgb(capture, x, y) -> str:
    """
    将颜色数组转换为RGB格式
    """
    img = capture.get_memoryview()
    if x >= capture.shape[1] or y >= capture.shape[0]:
        color = "{:02X}{:02X}{:02X}".format(0, 0, 0)
        return color

    b, g, r = img[y, x, 0], img[y, x, 1], img[y, x, 2]
    # 转十六进制
    color = "{:02X}{:02X}{:02X}".format(r, g, b)
    return color


# endregion
# region 判断colors多点颜色坐标是否在指定范围rect内
def is_color_in_rect(colors, rect) -> int:
    """
    判断colors多点颜色坐标是否在指定范围rect内
    """
    x1, y1, x2, y2 = rect
    for _x, _y, _ in colors:
        if x1 <= _x <= x2 and y1 <= _y <= y2:
            continue
        else:
            return 0  # 啥都不是
    if len(colors) == 1:
        return 1  # 范围找色
    else:
        return 2  # 多点找色


# endregion

# region 使用模板解析生成格式
def generate_model(type_: str, **kwargs) -> str:
    # 获取默认格式
    model_name = gl_info.config["全局配置"]["默认格式"]
    model_pic = gl_info.config[model_name]["找图"]
    model_find_multi_color = gl_info.config[model_name]["多点找色"]
    model_find_multi_color_limit = gl_info.config[model_name]["极限范围多点找色"]
    model_find_color = gl_info.config[model_name]["范围找色"]
    model_cmp_color = gl_info.config[model_name]["单点比色"]
    # 准备eval的局部变量，包括kwargs中的所有参数
    eval_locals = kwargs.copy()

    # 选择模板
    if type_ == "找图":
        template = model_pic
    elif type_ == "多点找色":
        template = model_find_multi_color
    elif type_ == "多点找色极限范围":
        template = model_find_multi_color_limit
    elif type_ == "范围找色":
        template = model_find_color
    elif type_ == "单点比色":
        template = model_cmp_color
    else:
        raise ValueError("格式错误")

    # 替换 {} 中的变量，其他部分（如 []）保持不变
    try:
        # 方法1：使用 format_map（推荐，直接传入字典）
        ms_name = template.format_map(eval_locals)
        return ms_name
        # 方法2：或者使用 format（如果 kwargs 的 key 是合法的 Python 变量名）
        # ms_name = template.format(**kwargs)
    except KeyError as e:
        raise ValueError(f"模板变量 {e} 未提供") from e


# endregion
# region 生成找图格式
def generate_find_format(rect, name) -> str:
    x1, y1, x2, y2 = rect[:4]
    delta_color = gl_info.config["全局配置"]["找图默认偏色"]
    sim = gl_info.config["全局配置"]["找图默认相似度"]
    gl_info.ms = f'[{x1}, {y1}, {x2 + 1}, {y2 + 1}, "{name}","{delta_color}", {sim}, 0]'
    ms_name = generate_model(type_="找图", x1=x1, y1=y1, x2=x2, y2=y2, name=name, delta_color=delta_color, sim=sim)
    set_ms(ms_name)
    return ms_name


# endregion
# region 生成多点找色
def generate_find_multi_color(colors, rect) -> str:
    x1, y1, x2, y2 = rect[:4]
    x, y, first_color = colors[0]
    # 生成模板格式
    ps_color = gl_info.config["全局配置"]["找色默认偏色"]
    model_name = gl_info.config["全局配置"]["默认格式"]
    ps_connector = gl_info.config[model_name]["偏色连接符"]
    multi_connector = gl_info.config[model_name]["多点找色连接符"]

    if ps_color:
        first_color = f"{first_color}{ps_connector}{ps_color}"
        offset_color = ""
        for _x, _y, color in colors[1:]:
            offset_color += f"{_x - x}{multi_connector}{_y - y}{multi_connector}{color}{ps_connector}{ps_color},"
    else:
        first_color = f"{first_color}"
        offset_color = ""
        for _x, _y, color in colors[1:]:
            offset_color += f"{_x - x}{multi_connector}{_y - y}{multi_connector}{color},"
    offset_color = offset_color[:-1]  # 删除最后一个逗号
    sim = gl_info.config["全局配置"]["找色默认相似度"]

    ms_name = generate_model(type_="多点找色", x1=x1, y1=y1, x2=x2, y2=y2, first_color=first_color,
                             offset_color=offset_color, sim=sim)
    set_ms(ms_name)
    # 生成默认找图格式
    ps_connector = "-"
    multi_connector = "|"
    if ps_color:
        first_color = f"{first_color}{ps_connector}{ps_color}"
        offset_color = ""
        for _x, _y, color in colors[1:]:
            offset_color += f"{_x - x}{multi_connector}{_y - y}{multi_connector}{color}{ps_connector}{ps_color},"
    else:
        first_color = f"{first_color}"
        offset_color = ""
        for _x, _y, color in colors[1:]:
            offset_color += f"{_x - x}|{_y - y}|{color},"
    offset_color = offset_color[:-1]  # 删除最后一个逗号
    gl_info.ms = f'[{x1}, {y1}, {x2}, {y2}, "{first_color}", "{offset_color}", {sim}, 0]'
    return ms_name


# endregion
# region 生成极限范围多点找色
def generate_find_multi_color_limit(colors) -> str:
    x, y, first_color = colors[0]
    x1, y1, x2, y2 = x, y, x, y
    ps_color = gl_info.config["全局配置"]["找色默认偏色"]
    model_name = gl_info.config["全局配置"]["默认格式"]
    ps_connector = gl_info.config[model_name]["偏色连接符"]
    multi_connector = gl_info.config[model_name]["多点找色连接符"]
    if ps_color:
        first_color = f"{first_color}{ps_connector}{ps_color}"
        offset_color = ""
        for _x, _y, color in colors[1:]:
            offset_color += f"{_x - x}{multi_connector}{_y - y}{multi_connector}{color}{ps_connector}{ps_color},"
            if _x < x1:
                x1 = _x
            if _x > x2:
                x2 = _x
            if _y < y1:
                y1 = _y
            if _y > y2:
                y2 = _y
    else:
        first_color = f"{first_color}"
        offset_color = ""
        for _x, _y, color in colors[1:]:
            offset_color += f"{_x - x}{multi_connector}{_y - y}{multi_connector}{color},"
            if _x < x1:
                x1 = _x
            if _x > x2:
                x2 = _x
            if _y < y1:
                y1 = _y
            if _y > y2:
                y2 = _y

    offset_color = offset_color[:-1]  # 删除最后一个逗号
    sim = gl_info.config["全局配置"]["找色默认相似度"]

    ms_name = generate_model(type_="多点找色极限范围", x1=x1, y1=y1, x2=x2, y2=y2, first_color=first_color,
                             offset_color=offset_color, sim=sim)
    set_ms(ms_name)
    # 生成默认多点找色格式
    ps_connector = "-"
    multi_connector = "|"
    if ps_color:
        first_color = f"{first_color}{ps_connector}{ps_color}"
        offset_color = ""
        for _x, _y, color in colors[1:]:
            offset_color += f"{_x - x}{multi_connector}{_y - y}{multi_connector}{color}{ps_connector}{ps_color},"
            if _x < x1:
                x1 = _x
            if _x > x2:
                x2 = _x
            if _y < y1:
                y1 = _y
            if _y > y2:
                y2 = _y
    else:
        first_color = f"{first_color}"
        offset_color = ""
        for _x, _y, color in colors[1:]:
            offset_color += f"{_x - x}{multi_connector}{_y - y}{multi_connector}{color},"
            if _x < x1:
                x1 = _x
            if _x > x2:
                x2 = _x
            if _y < y1:
                y1 = _y
            if _y > y2:
                y2 = _y
    offset_color = offset_color[:-1]  # 删除最后一个逗号
    gl_info.ms = f'[{x1}, {y1}, {x2 + 1}, {y2 + 1}, "{first_color}", "{offset_color}", {sim}, 0]'
    return ms_name


# endregion
# region 生成范围找色
def generate_find_color(colors, rect) -> str:
    x1, y1, x2, y2 = rect[:4]
    x, y, color = colors[0]
    ps_color = gl_info.config["全局配置"]["找色默认偏色"]
    model_name = gl_info.config["全局配置"]["默认格式"]
    ps_connector = gl_info.config[model_name]["偏色连接符"]
    if ps_color:
        color = f"{color}{ps_connector}{ps_color}"
    sim = gl_info.config["全局配置"]["找色默认相似度"]

    ms_name = generate_model(type_="范围找色", x1=x1, y1=y1, x2=x2, y2=y2, color=color, sim=sim)
    set_ms(ms_name)
    # 生成默认范围找色格式
    ps_connector = "-"
    if ps_color:
        color = f"{color}{ps_connector}{ps_color}"
    gl_info.ms = f'[{x1}, {y1}, {x2}, {y2}, "{color}", {sim}, 0]'
    return ms_name


# endregion
# region 生成单点比色
def generate_cmp_color(colors) -> str:
    x1, y1, color = colors[0]
    ps_color = gl_info.config["全局配置"]["找色默认偏色"]
    sim = gl_info.config["全局配置"]["找色默认相似度"]
    model_name = gl_info.config["全局配置"]["默认格式"]
    ps_connector = gl_info.config[model_name]["偏色连接符"]
    if ps_color:
        color = f"{color}{ps_connector}{ps_color}"
    ms_name = generate_model(type_="单点比色", x1=x1, y1=y1, color=color, sim=sim)
    set_ms(ms_name)
    # 生成默认单点比色格式
    ps_connector = "-"
    if ps_color:
        color = f"{color}{ps_connector}{ps_color}"
    gl_info.ms = f'[{x1}, {y1}, "{color}", {sim}]'
    return ms_name


# endregion
# region 接收ms特征
def set_ms(ms):
    gl_info.dx.SetClipboard(str(ms))


# endregion
# region 从ms获取x1,y1,x2,y2
def get_ms_rect(ms):
    try:
        ms_list = eval(ms)
    except Exception as e:
        return 0, 0, 0, 0
    if type(ms_list[2]) == int:
        return ms_list[0], ms_list[1], ms_list[2], ms_list[3]
    return ms_list[0], ms_list[1], None, None


# endregion
# region tk画布图像处理
class ScreenshotApp(tkinter.Toplevel):  # 子窗口
    def __init__(self, mv_img, print_=print):
        super().__init__()
        self.print = print_
        self.capture = mv_img  # 截图
        self.tk_image = None  # tk图片
        self.canvas = None  # 画布
        self.img_fdj_tk = None  # 放大镜
        self.fdj_step = 10  # 放大镜步长,表示取半径为10的图像,并放大10倍
        self.file_name_entry = None  # 文件名输入框
        self.start_x = -1  # 鼠标位置x
        self.start_y = -1  # 鼠标位置y
        self.rect = []  # 画框记录
        # self.root.overrideredirect(True) # 彻底移除窗口标题栏和边框，防止残留装饰元素影响视觉
        self.rectangles = []  # 多个 画框记录
        self.last_rect = []  # 最后一个画框记录
        self.last_fdj_pos = [-1, -1]  # 放大镜最后的位置
        self.colors = []  # 多个 颜色记录
        self.ts_img = None
        self.ts_img_cv = None
        self.setup_ui()

    def setup_ui(self):
        # 设置无边框全屏窗口
        self.attributes("-fullscreen", True)
        self.focus_force()  # 强制焦点
        self.overrideredirect(True)  # 隐藏标题栏和底部
        # self.root.attributes("-alpha", 0.3)  # 半透明背景
        self.attributes("-topmost", True)  # 强制置顶

        # 创建画布
        self.canvas = tk.Canvas(self, cursor="cross")
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # 绑定事件
        self.canvas.bind("<ButtonPress-1>", self.start_rect)  # 按下左键开始画框
        self.canvas.bind("<B1-Motion>", self.draw_rect)  # 拖动画框
        self.canvas.bind("<ButtonRelease-1>", self.end_rect)  # 释放左键结束画框
        self.canvas.bind("<Motion>", self.draw_location)  # 鼠标移动绘制

        self.bind("<Control-e>", self.edit_img_name)  # 编辑图片名称 ctrl+e
        self.bind("<Control-z>", self.auto_canny_generate_points)  # 在方框内 自动生成多点找色 轮廓检测模式,按边缘检测强连接
        self.bind("<Control-x>", self.auto_range_generate_points)  # 在方框内 自动生成多点找色 文字检测模式,按亮度超过128
        # 绑定方向键
        self.bind("<Up>", lambda e: self.move_cursor(0, -1))
        self.bind("<Down>", lambda e: self.move_cursor(0, 1))
        self.bind("<Left>", lambda e: self.move_cursor(-1, 0))
        self.bind("<Right>", lambda e: self.move_cursor(1, 0))
        # 字库生成

        # 完成操作:保存,取消
        self.bind("<Control-s>", self.save, add=True)  # 按下Ctrl+S保存
        self.bind("<Escape>", self.cancel, add=True)  # 按下Esc取消
        self.bind("<Button-3>", self.cancel, add=True)  # 右键取消

        # 截图并显示
        img_bytes = MiniOpenCV.to_ppm_bytes(self.capture)
        self.tk_image = tk.PhotoImage(data=img_bytes, format="ppm")
        self.canvas.create_image(0, 0, image=self.tk_image, anchor=tk.NW)
        # 绘制一次鼠标移动
        x, y = self.winfo_pointerx(), self.winfo_pointery()  # 获取当前鼠标位置（或使用默认位置）
        # 构造并发送Motion事件
        self.canvas.event_generate(
            "<Motion>",
            warp=True,
            x=x - self.winfo_rootx(),
            y=y - self.winfo_rooty()
        )

    def start_rect(self, event):
        self.start_x = event.x
        self.start_y = event.y
        self.rect = self.canvas.create_rectangle(
            self.start_x, self.start_y,
            self.start_x, self.start_y,
            outline="red", width=2
        )

    def draw_rect(self, event):

        self.canvas.coords(self.rect,
                           self.start_x, self.start_y,
                           event.x, event.y
                           )
        self.last_rect = [  # 相对坐标,便于写代码
            # 原始的坐标,便于裁剪保存
            min(self.start_x, event.x),
            min(self.start_y, event.y),
            max(self.start_x, event.x),
            max(self.start_y, event.y)
        ]
        self.draw_location(event)

    def end_rect(self, event):
        x1, y1 = self.start_x - gl_info.left_top[0], self.start_y - gl_info.left_top[1]
        x2, y2 = event.x - gl_info.left_top[0], event.y - gl_info.left_top[1]
        self.rectangles.append((
            # 相对坐标,便于写代码
            min(x1, x2),
            min(y1, y2),
            max(x1, x2),
            max(y1, y2),
            # 原始的坐标,便于裁剪保存
            min(self.start_x, event.x),
            min(self.start_y, event.y),
            max(self.start_x, event.x),
            max(self.start_y, event.y),

        ))
        self.start_x, self.start_y = -1, -1

    # region 移动绘制
    def draw_location(self, event):
        """
        1.绘制分两部分
            1.1 当前所在位置为中心放大
            1.2 起点
                终点
                大小
                颜色
                相对坐标
                抓图状态按键指引
                ↑ ← ↓ → 移动选框
                Shift+↑ ← ↓ → 移动调整框大小
                Enter or ctrl+s键选取
                Esc or 右键取消
        :param event:
        :return:
        """
        mv_img = self.capture.get_memoryview()
        # 如果鼠标不在屏幕内,则返回
        if event.x < 0 or event.y < 0 or event.x > self.canvas.winfo_width() or event.y > self.canvas.winfo_height():
            return
        self.canvas.delete("location")  # 删除所有标记为 color_text 的项
        pos_fdj, pos_bjk, pos_color_rgb, pos_color, pos_color_bgr, pos_rect, pos_image_loc, pos_desc_text = self.get_adjusted_position(event)
        # 绘制放大镜
        img_bytes = self.draw_fdj(event)
        self.img_fdj_tk = tk.PhotoImage(data=img_bytes, format="ppm")
        self.canvas.create_image(*pos_fdj, image=self.img_fdj_tk, anchor=tk.NW, tags="location")
        color = color_to_rgb(self.capture, event.x, event.y)
        # 绘制背景框
        self.canvas.create_rectangle(*pos_bjk, fill="#1B1E1C", outline="", tags="location")
        # 绘制坐标位置和颜色十六进制字符串，格式 x1,y1,"ffffff"
        self.canvas.create_text(*pos_color_rgb, text=f"{event.x - gl_info.left_top[0]}, {event.y - gl_info.left_top[1]}, {color}", fill="#ff4826", tags="location", anchor=tk.W,
                                font=('Verdana', 9, 'bold'))
        # 绘制坐标颜色点
        self.canvas.create_oval(*pos_color, fill=f"#{color}", outline=f"#{color}", width=5, tags="location")
        # 绘制坐标位置和颜色十六进制字符串，格式 x1,y1,[b,g,r],bgr格式为0-255
        if event.y >= mv_img.shape[0] or event.x >= mv_img.shape[1]:
            b,g,r = 0,0,0
        else:
            b, g, r = mv_img[event.y, event.x, 0], mv_img[event.y, event.x, 1], mv_img[event.y, event.x, 2]
        self.canvas.create_text(*pos_color_bgr, text=f"{event.x - gl_info.left_top[0]}, {event.y - gl_info.left_top[1]}, {b, g, r}", fill="#ff4826", tags="location", anchor=tk.W,
                                font=('Verdana', 9, 'bold'))
        # 绘制最后一个方框的范围坐标到左上角x1,y1,x2,y2

        if self.last_rect:
            x1, y1, x2, y2 = self.last_rect
        else:
            x1, y1, x2, y2 = 0, 0, 0, 0
        self.canvas.create_text(*pos_rect, text=f"{x1, y1, x2 - x1, y2 - y1}", fill="#ff4826", tags="location", anchor=tk.W,
                                font=('Verdana', 9, 'bold'))
        # 图片名称位置
        gl_info.edit_file_loc = pos_image_loc
        # 绘制说明文字
        self.canvas.create_text(*pos_desc_text, text=f"按住左键拖动画框\n左键点击取颜色点\nesc或右键取消\nctrl+e编辑图片名称\nctrl+s保存特征格式", fill="#000000", tags="location", anchor=tk.W,
                                font=('Verdana', 9, 'bold'))

    # endregion
    # region 保存
    def save(self, event=None):
        try:
            # 保存截图和坐标
            # 判断image文件夹是否存在，不存在则一路创建
            dir_image_name = gl_info.config["全局配置"].get("图片路径", "")
            dir_set_path = gl_info.config["全局配置"].get("SetPath", "") # 只跟显示的特征字符串有关,把上面的路径给缩短成相对路径
            # 如果dir_image_name是相对路径,则拼接成绝对路径
            if not os.path.isabs(dir_image_name):
                image_dir = PACKAGE_PATH + f"/{dir_image_name}"  # 相对路径,则拼接成绝对路径
            elif not dir_image_name:
                image_dir = PACKAGE_PATH  # 没有路径,则默认使用当前目录
            else:
                image_dir = dir_image_name # 绝对路径,则直接使用
            if not os.path.exists(image_dir):
                os.makedirs(image_dir, exist_ok=True)
            rect = []
            # 过滤掉太小的截图范围,转成单点颜色
            if self.rectangles:
                for i, (x1, y1, x2, y2, x3, y3, x4, y4) in enumerate(self.rectangles):
                    # 过滤掉太小的截图
                    if x2 - x1 < 0 or y2 - y1 < 0:
                        continue
                    # 框太小则认为是多点找色
                    if x2 - x1 < 4 and y2 - y1 < 4:
                        color = color_to_rgb(self.capture, x3, y3)
                        self.colors.append([x1, y1, color])
                        continue
                    rect.append([x1, y1, x2, y2])
            # 3.1 找图格式            有画框,无红点,则保存图片,支持多张图片
            if rect and not self.colors:
                if self.ts_img_cv is not None:
                    name = ""
                    if self.file_name_entry:
                        name = self.file_name_entry.get()
                        if name:
                            if len(self.rectangles) > 1:
                                name = f"{name}"
                    if not name:
                        name = time.strftime("%H%M%S")
                    abs_file = f"{image_dir}/{name}.bmp"
                    hz = os.path.splitext(abs_file)[1]
                    success, encoded_img = cv2.imencode(hz, self.ts_img_cv)
                    if success:
                        encoded_img.tofile(abs_file)  # 支持中文路径
                else:
                    for i, (x1, y1, x2, y2, x3, y3, x4, y4) in enumerate(self.rectangles):
                        name = ""
                        if self.file_name_entry:
                            name = self.file_name_entry.get()
                            if name:
                                if len(self.rectangles) > 1:
                                    name = f"{name}_{i}"
                        if not name:
                            name = time.strftime("%Y%m%d_%H%M%S" + f"_{i}")
                        abs_file = f"{image_dir}/{name}.bmp"
                        MiniOpenCV.imwrite(abs_file, self.capture[y3:y4, x3:x4])
                        # 计算dir_set_path相对于image_dir的路径
                        rel_path = os.path.relpath(image_dir,dir_set_path)
                        if rel_path == ".":
                            tz_name = f"{name}.bmp"
                        else:
                            tz_name = f"{rel_path}/{name}.bmp"

                        ms_name = generate_find_format([x1, y1, x2, y2], tz_name)
                        self.print("找图格式:", ms_name)
            elif len(rect) == 1 and self.colors:
                res = is_color_in_rect(self.colors, rect[0])
                # 3.2 多点找色            有画框,且有2个红点及以上且在画框内 则保存
                if res == 2:
                    ms_name = generate_find_multi_color(self.colors, rect[0][:4])
                    self.print("多点找色:", ms_name)
                # 3.3 范围找色            有画框,且只有一个红点且在画框内 则保存
                elif res == 1:
                    ms_name = generate_find_color(self.colors, rect[0][:4])
                    self.print("范围找色:", ms_name)
                else:
                    self.print(f"多点找色 格式错误 rect={rect},colors={self.colors}")
            # 3.4 极限范围多点找色    无画框,且有2个红点及以上,(相当于多点比色)
            elif not rect and len(self.colors) > 1:
                ms_name = generate_find_multi_color_limit(self.colors)
                self.print("极限范围多点找色:", ms_name)
            # 3.5 单点比色            无画框,且只有1个红点
            elif not rect and len(self.colors) == 1:
                ms_name = generate_cmp_color(self.colors)
                self.print("单点比色:", ms_name)
            else:
                self.print(f"未知格式错误 rect={rect},colors={self.colors}")
        except ValueError as e:
            self.print(f"{e}")
        except Exception as e:
            self.print(f"保存失败:{e}")
        self.cancel()

    # endregion
    # region 放大镜
    def draw_fdj(self, event=None):
        step = self.fdj_step  # 取半径为10个像素并放大10倍
        h, w = self.capture.shape[:2]
        x1, y1 = event.x, event.y  # 当前鼠标坐标
        # 获取坐标为中心x1,y1的图像半径为step,并放大到10倍,比如step是10,则放大到 (10+1+10)*10
        start_x, start_y, end_x, end_y = x1 - step, y1 - step, x1 + step, y1 + step
        if start_x < 0:
            end_x = end_x - start_x
            start_x = 0
        if start_y < 0:
            end_y = end_y - start_y
            start_y = 0
        if end_x > w:
            start_x = start_x - (end_x - w)
            end_x = w
        if end_y > h:
            start_y = start_y - (end_y - h)
            end_y = h

        img = self.capture[start_y:end_y + 1, start_x:end_x + 1].copy()
        res = is_points_red_or_green(img, step, step)
        # 在中心点绘制一个包裹的方框,如果周围是偏红色则绘制黄色,否则绘制红色
        img_fdj = MiniOpenCV.resize(img, fx=step, fy=step)
        x1, y1, x2, y2 = step * step - step // 2, step * step - step // 2, step * step + step // 2, step * step + step // 2
        MiniOpenCV.rectangle(img_fdj, [x1, y1, x2, y2], color=(0, 255, 0) if res else (0, 0, 255))  # 中心点绘制红色框or黄色框
        img_bytes = MiniOpenCV.to_ppm_bytes(img_fdj)
        return img_bytes

    # endregion
    # region 编辑图片名称
    def edit_img_name(self, event=None):
        if getattr(self, "file_name_entry"):
            return

        def __tk_frame_main(parent):
            # style = ttk.Style()
            # style.configure('DarkGray.TFrame', background='#121212')
            # frame = ttk.Frame(parent,style='DarkGray.TFrame')
            frame = tk.Frame(parent)
            frame.place(x=0, y=0, width=600, height=500)
            return frame

        def __on_h_change(parent, value):
            if not self.rectangles:
                return
            if not self.allow_callback:
                return
            self.allow_callback = False  # 临时禁止回调
            value = int(value)
            # 如果是hsv，则不能超过180
            # 左滑块不能大于右滑块的值
            if parent is self.h_slider_left:
                if self.__hsv_rgb_radio_var.get() == 1 and value > 180:
                    self.h_slider_left.set(180)
                    value = 180
                if value > self.h_slider_right.get():
                    self.h_slider_left.set(self.h_slider_right.get())
            elif parent is self.h_slider_right:
                if self.__hsv_rgb_radio_var.get() == 1 and value > 180:
                    self.h_slider_right.set(180)
                    value = 180
                if value < self.h_slider_left.get():
                    self.h_slider_right.set(self.h_slider_left.get())

            elif parent is self.s_slider_left:
                if value > self.s_slider_right.get():
                    self.s_slider_left.set(self.s_slider_right.get())
            elif parent is self.s_slider_right:
                if value < self.s_slider_left.get():
                    self.s_slider_right.set(self.s_slider_left.get())

            elif parent is self.v_slider_left:
                if value > self.v_slider_right.get():
                    self.v_slider_left.set(self.v_slider_right.get())
            elif parent is self.v_slider_right:
                if value < self.v_slider_left.get():
                    self.v_slider_right.set(self.v_slider_left.get())

            elif parent is self.ezh_slider_left:
                if value > self.ezh_slider_right.get():
                    self.ezh_slider_left.set(self.ezh_slider_right.get())
            elif parent is self.ezh_slider_right:
                if value < self.ezh_slider_left.get():
                    self.ezh_slider_right.set(self.ezh_slider_left.get())
            else:
                raise ValueError(f"未知的滑块:{parent}")
            self.allow_callback = True
            # 开始设置颜色
            x1, y1, x2, y2 = self.last_rect[:4]
            cv_image = np.array(self.capture.get_memoryview()[y1:y2, x1:x2], dtype=np.uint8)
            hsv_rgb_type = self.__hsv_rgb_radio_var.get()
            self.canvas.delete("ts_img")
            # 1.设置hsv/rgb过滤
            if hsv_rgb_type in [1, 2]:
                if hsv_rgb_type == 1:
                    image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)
                else:
                    image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
                # 遮罩过滤
                h1, s1, v1, h2, s2, v2 = self.h_slider_left.get(), self.s_slider_left.get(), self.v_slider_left.get(), self.h_slider_right.get(), self.s_slider_right.get(), self.v_slider_right.get()
                self.line_hsv_rgb.delete(0, tk.END)
                self.line_hsv_rgb.insert(0, f"{h1},{s1},{v1},{h2},{s2},{v2}")
                mask = cv2.inRange(image, (h1, s1, v1), (h2, s2, v2))
                hsv_image = cv2.bitwise_and(image, image, mask=mask)
                self.ts_img_cv = cv2.cvtColor(hsv_image, cv2.COLOR_HSV2BGR if hsv_rgb_type == 1 else cv2.COLOR_RGB2BGR)


                # 保存图片
            else:
                self.ts_img_cv = cv_image
            # 2.设置二值化过滤
            if self.ezh_check_int.get():
                if len(self.ts_img_cv.shape) == 3:
                    self.ts_img_cv = cv2.cvtColor(self.ts_img_cv, cv2.COLOR_BGR2GRAY)
                self.ts_img_cv = cv2.inRange(self.ts_img_cv, self.ezh_slider_left.get(), self.ezh_slider_right.get())
                self.ts_img_cv = cv2.cvtColor(self.ts_img_cv,cv2.COLOR_GRAY2BGR)

            # 绘制调色图
            mv_image = dxpyd.ManagedMemoryView(shape=self.ts_img_cv.shape, new_mv=self.ts_img_cv.view())
            ppm_image_bytes = MiniOpenCV.to_ppm_bytes(mv_image)
            self.ts_img = tk.PhotoImage(data=ppm_image_bytes, format="ppm")
            self.canvas.create_image(x1, y1, image=self.ts_img, anchor=tk.NW, tags="ts_img")

        def set_hsv():
            if self.__hsv_rgb_radio_var.get() == 0:
                self.line_hsv_rgb.grid_forget()
                self.combo_hsv_rgb.grid_forget()

            elif self.__hsv_rgb_radio_var.get() == 1:
                value1 = self.h_slider_left.get()
                value2 = self.h_slider_right.get()
                if value1 > 180:
                    self.h_slider_left.set(180)
                if value2 > 180:
                    self.h_slider_right.set(180)
                self.line_hsv_rgb.grid_forget()
                self.combo_hsv_rgb_show()
            else:
                self.line_hsv_rgb_show()
                self.combo_hsv_rgb.grid_forget()


        def set_input_text(event):
            class HSV颜色范围:
                保留所有颜色 = [[0, 0, 0], [180, 255, 255]]
                保留黑色 = [[0, 0, 0], [180, 255, 46]]
                保留灰色 = [[0, 0, 46], [180, 43, 220]]
                保留白色 = [[0, 0, 221], [180, 30, 255]]
                保留红色1 = [[0, 43, 46], [10, 255, 255]]
                保留红色2 = [[156, 43, 46], [180, 255, 255]]
                保留橙色 = [[11, 43, 46], [25, 255, 255]]
                保留黄色 = [[26, 0, 0], [34, 255, 255]]
                保留绿色 = [[35, 43, 46], [77, 255, 255]]
                保留青色 = [[78, 43, 46], [99, 255, 255]]
                保留蓝色 = [[100, 43, 46], [124, 255, 255]]
                保留紫色 = [[125, 43, 46], [155, 255, 255]]
            # 1. 获取触发事件的 Combobox 对象
            combo_box = event.widget

            # 2. 直接获取当前选中的值
            selected_value = combo_box.get()

            value = getattr(HSV颜色范围,selected_value)
            if value:
                value = f"{value[0][0]},{value[0][1]},{value[0][2]},{value[1][0]},{value[1][1]},{value[1][2]}"
                self.line_hsv_rgb.delete(0, tk.END)
                self.line_hsv_rgb.insert(0, value)
        def button_yy(): # 应用
            value = self.line_hsv_rgb.get()
            if not value:
                return
            try:
                h1, s1, v1, h2, s2, v2 = value.split(",")
                h1, s1, v1, h2, s2, v2 = int(h1), int(s1), int(v1), int(h2), int(s2), int(v2)
            except Exception as e:
                try:
                    rgb,ps = value.split("-")
                    r1 = int(rgb[0:2], 16)
                    g1 = int(rgb[2:4], 16)
                    b1 = int(rgb[4:6], 16)
                    r2 = int(ps[0:2], 16)
                    g2 = int(ps[2:4], 16)
                    b2 = int(ps[4:6], 16)
                    h1 = max(0,r1-r2)
                    h2 = min(255,r1+r2)
                    s1 = max(0,g1-g2)
                    s2 = min(255,g1+g2)
                    v1 = max(0,b1-b2)
                    v2 = min(255,b1+b2)
                except Exception as e:
                    self.cancel()
                    tkinter.messagebox.showerror("错误", f"输入格式错误:{e},只支持(h1,s1,v1,h2,s2,v2) 或 ffffff-000000")
                    return
            # self.line_hsv_rgb.delete(0, tk.END)
            # self.line_hsv_rgb.insert(0, f"{h1},{s1},{v1},{h2},{s2},{v2}")
            self.allow_callback = False
            self.h_slider_left.set(h1)
            self.h_slider_right.set(h2)
            self.s_slider_left.set(s1)
            self.s_slider_right.set(s2)
            self.v_slider_left.set(v1)
            self.allow_callback = True
            self.v_slider_right.set(v2)

        # 开始调色
        self.allow_callback = False  # 不允许滑块回调
        self.tk_frame_main = __tk_frame_main(self)        # 创建布局
        i = 0
        # 1.添加标题,输入框,保存按钮
        self.__image_label = ttk.Label(self.tk_frame_main, text="文件名：")
        self.__image_label.grid(row=i, column=0, padx=5, pady=5)  # 第0行第0列
        self.file_name_entry = tk.Entry(self.tk_frame_main)
        self.file_name_entry.grid(row=i, column=1, padx=5, pady=5)  # 第0行第1列
        self.file_save_button = ttk.Button(self.tk_frame_main, text="保存", command=self.save)
        self.file_save_button.grid(row=i, column=2, padx=5, pady=5)  # 第0行第2列
        i += 1
        # 2. 创建多个单选按钮,共享变量（用于互斥控制)
        self.__hsv_rgb_radio_var = tk.IntVar(value=0)  # 默认选中第一个选项
        options = [
            ("不选", 0),
            ("HSV", 1),
            ("RGB", 2)
        ]
        for text, value in options:         # 动态创建单选框
            rb = tk.Radiobutton(
                self.tk_frame_main,
                text=text,
                variable=self.__hsv_rgb_radio_var,  # 绑定到同一个变量
                value=value,  # 每个选项的独立值
                command=set_hsv  # 可选回调
            )
            rb.grid(row=i, column=value, padx=5, pady=5)  # 第2行第0列
        i += 1
        # 3. 创建标签,输入框,显示滑块值,创建下拉框,用于常见HSV颜色过滤,创建应用按钮
        hsv_rgb_i = i
        self.label_hsv_rgb = ttk.Label(self.tk_frame_main, text="HSV/RGB：")
        self.label_hsv_rgb.grid(row=i, column=0, padx=5, pady=5)  # 第2行第0列
        self.line_hsv_rgb = tk.Entry(self.tk_frame_main)
        # self.line_hsv_rgb.grid(row=i, column=1, padx=5, pady=5)  # 第2行第1列
        self.line_hsv_rgb_show = lambda :self.line_hsv_rgb.grid(row=hsv_rgb_i, column=1, padx=5, pady=5)
        self.combo_hsv_rgb = ttk.Combobox(
            self.tk_frame_main,
            values=["保留所有颜色", "保留黑色", "保留灰色", "保留白色", "保留红色1", "保留红色2", "保留橙色", "保留黄色", "保留绿色", "保留青色", "保留蓝色", "保留紫色"],  # 下拉选项列表
            state="readonly",  # 禁止手动输入
            height=12,  # 下拉列表显示的行数（部分系统生效）
            width=17
            # 绑定到同一个变量
        )
        self.combo_hsv_rgb.bind("<<ComboboxSelected>>", set_input_text)
        # self.combo_hsv_rgb.grid(row=i, column=1, padx=5, pady=5)  # 第2行第1列
        self.combo_hsv_rgb_show = lambda :self.combo_hsv_rgb.grid(row=hsv_rgb_i, column=1, padx=5, pady=5)
        self.button_yy_hsv_rgb = ttk.Button(self.tk_frame_main, text="应用", command=button_yy)         # 应用按钮,并绑定槽函数
        self.button_yy_hsv_rgb.grid(row=i, column=2, padx=5, pady=5)  # 第2行第2列
        i += 1
        # 4.添加label，左滑块，右滑块
        self.label_h = ttk.Label(self.tk_frame_main, text="H/R：")
        self.label_h.grid(row=i, column=0, padx=5, pady=5)  # 第1行第0列
        self.h_slider_left = tk.Scale(self.tk_frame_main, from_=0, to=255, orient=tk.HORIZONTAL, command=lambda value: __on_h_change(self.h_slider_left, value))
        self.h_slider_left.grid(row=i, column=1, padx=5, pady=5)  # 第1行第1列
        self.h_slider_right = tk.Scale(self.tk_frame_main, from_=0, to=255, orient=tk.HORIZONTAL, command=lambda value: __on_h_change(self.h_slider_right, value))
        self.h_slider_right.grid(row=i, column=2, padx=5, pady=5)  # 第1行第1列
        self.h_slider_right.set(180 if self.__hsv_rgb_radio_var.get() == 1 else 255)
        i += 1
        # 5.添加label，左滑块，右滑块
        self.label_s = ttk.Label(self.tk_frame_main, text="S/G：")
        self.label_s.grid(row=i, column=0, padx=5, pady=5)  # 第1行第0列
        self.s_slider_left = tk.Scale(self.tk_frame_main, from_=0, to=255, orient=tk.HORIZONTAL, command=lambda value: __on_h_change(self.s_slider_left, value))
        self.s_slider_left.grid(row=i, column=1, padx=5, pady=5)  # 第1行第1列
        self.s_slider_right = tk.Scale(self.tk_frame_main, from_=0, to=255, orient=tk.HORIZONTAL, command=lambda value: __on_h_change(self.s_slider_right, value))
        self.s_slider_right.grid(row=i, column=2, padx=5, pady=5)  # 第1行第1列
        self.s_slider_right.set(255)
        i += 1
        # 6.添加label，左滑块，右滑块
        self.label_v = ttk.Label(self.tk_frame_main, text="V/B：")
        self.label_v.grid(row=i, column=0, padx=5, pady=5)  # 第1行第0列
        self.v_slider_left = tk.Scale(self.tk_frame_main, from_=0, to=255, orient=tk.HORIZONTAL, command=lambda value: __on_h_change(self.v_slider_left, value))
        self.v_slider_left.grid(row=i, column=1, padx=5, pady=5)  # 第1行第1列
        self.v_slider_right = tk.Scale(self.tk_frame_main, from_=0, to=255, orient=tk.HORIZONTAL, command=lambda value: __on_h_change(self.v_slider_right, value))
        self.v_slider_right.grid(row=i, column=2, padx=5, pady=5)  # 第1行第1列
        self.v_slider_right.set(255)
        i += 1
        # 7. 添加二值化滑块,先添加多选框,在添加左右滑块
        self.ezh_check_int = tk.IntVar(value=0)
        self.ezh_check_button = tk.Checkbutton(self.tk_frame_main, text="二值化", variable=self.ezh_check_int,command=set_hsv)
        self.ezh_check_button.grid(row=i, column=0, padx=5, pady=5)  # 第1行第0列
        self.ezh_slider_left = tk.Scale(self.tk_frame_main, from_=0, to=255, orient=tk.HORIZONTAL, command=lambda value: __on_h_change(self.ezh_slider_left, value))
        self.ezh_slider_left.grid(row=i, column=1, padx=5, pady=5)  # 第1行第1列
        self.ezh_slider_right = tk.Scale(self.tk_frame_main, from_=0, to=255, orient=tk.HORIZONTAL, command=lambda value: __on_h_change(self.ezh_slider_right, value))
        self.ezh_slider_right.grid(row=i, column=2, padx=5, pady=5)  # 第1行第1列
        self.ezh_slider_left.set(1)
        self.ezh_slider_right.set(255)
        i += 1
        self.allow_callback = True

        self.canvas.create_window(event.x, event.y, window=self.tk_frame_main, anchor=tk.W)

    # endregion
    # region 根据当前鼠标位置,返回调整后的位置,避免鼠标靠近边缘时,被遮挡
    def get_adjusted_position(self, event):
        """
        1.左边先是放大镜，(step+1+step) *step
        2.背景框
        3.坐标位置,
        4.坐标颜色,在2偏移
        5.方框范围 x1,y1,x2,y2
        6.图片名称(默认隐藏),ctrl+e才出现,保留位置
        7.说明文字

        :param event:
        :return:
        """
        start_x, start_y = 20, 20  # 左上角距离屏幕左边和上边的距离
        left_x, left_y = 10, 10  # 背景框开始位置,避免太贴近背景框
        step = self.fdj_step
        h = (step + 1 + step) * step
        w = h * 2
        y = start_y
        # 第一次,则默认左上角,除非鼠标位置在右上角,并记录最后一次位置,下次使用这个位置
        if self.last_fdj_pos[0] == -1:
            x1, y1, x2, y2 = start_x, start_y, start_x + w, start_y + h
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                x = self.canvas.winfo_width() - w - start_x
            else:
                x = start_x
            self.last_fdj_pos = [x, y]
        else:
            x1, y1, x2, y2 = self.last_fdj_pos[0], self.last_fdj_pos[1], self.last_fdj_pos[0] + w, self.last_fdj_pos[1] + h
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                # 如果在左上角
                if start_x <= event.x <= start_x + w:
                    x = self.canvas.winfo_width() - w - start_x
                else:
                    x = start_x
            else:
                x, y = x1, y1
            self.last_fdj_pos = [x, y]

        pos_fdj = self.last_fdj_pos
        pos_bjk = [pos_fdj[0] + h, y, pos_fdj[0] + w, pos_fdj[1] + h]
        pos_color_rgb = [pos_bjk[0] + left_x, pos_bjk[1] + left_y]
        pos_color = [pos_color_rgb[0] + 150, pos_color_rgb[1] - 5, pos_color_rgb[0] + 150 + 10, pos_color_rgb[1] + 5]
        pos_color_bgr = [pos_color_rgb[0], pos_color[1] + 30]
        pos_rect = [pos_color_bgr[0], pos_color_bgr[1] + 30]
        pos_image_loc = [pos_color_rgb[0], pos_rect[1] + 30]
        pos_desc_text = [pos_color_rgb[0], pos_image_loc[1] + 60]
        result = [
            pos_fdj,  # 放大镜 起始位置
            pos_bjk,  # 背景框 范围
            pos_color_rgb,  # 坐标位置和颜色字符串 起始位置,00-ff
            pos_color,  # 颜色点 范围
            pos_color_bgr,  # 坐标位置和颜色字符串 起始位置,0-255
            pos_rect,  # 画框x1,y1,x2,y2 起始位置
            pos_image_loc,  # 图片名称 起始位置
            pos_desc_text  # 说明文字 起始位置
        ]
        return result

    # endregion
    # region 方向键调整鼠标位置
    def move_cursor(self, dx, dy):
        Pydirectinput.moveRel(dx, dy)

    # endregion
    # region 自动生成多点找色
    def __auto_generate_multi_color(self, flag=0):
        # 删除

        self.canvas.delete("auto_multi")

        if self.rectangles:
            rect = []
            for i, (x1, y1, x2, y2, x3, y3, x4, y4) in enumerate(self.rectangles):
                # 过滤掉太小的截图
                if x2 - x1 < 0 or y2 - y1 < 0:
                    continue
                # 框太小则认为是多点找色
                if x2 - x1 < 4 and y2 - y1 < 4:
                    continue
                rect.append([x1, y1, x2, y2, x3, y3, x4, y4])

            if rect:
                for _x1, _y1, _x2, _y2, _x3, _y3, _x4, _y4 in rect:
                    image = self.capture[_y1:_y2, _x1:_x2]
                    gray = MiniOpenCV.cvtColor(image, MiniOpenCV.COLOR_BGR2GRAY)
                    if flag == 0:
                        low_threshold, high_threshold = 50, 150
                        mv_edges_custom = dxpyd.MiNiNumPy.Canny(gray, low_threshold, high_threshold)
                    elif flag == 1:
                        mv_edges_custom = MiniOpenCV.inRange(gray, 128, 255)
                    else:
                        raise ValueError("自动生成多点找色 flag错误")
                    points = dxpyd.MiNiNumPy.get_edge_points(image, mv_edges_custom, gl_info.config["全局配置"]["自动生成多点找色数量"])
                    # 在画布上绘制
                    for y, x, b, g, r in points:
                        x1, y1, x2, y2 = _x1 + x - 0, _y1 + y - 0, _x1 + x + 1, _y1 + y + 1
                        x3, y3, x4, y4 = _x3 + x - 0, _y3 + y - 0, _x3 + x + 1, _y3 + y + 1
                        self.canvas.create_oval(x3, y3, x4, y4, fill=f"#ff0000", outline=f"#ff0000", width=5, tags="auto_multi")
                        self.rectangles.append([x1, y1, x2, y2, x3, y3, x4, y4])
                # 刷新画布
                self.canvas.update()

    # region 自动边缘检测生成坐标点,边缘检测
    def auto_canny_generate_points(self, event=None):
        self.__auto_generate_multi_color(0)

    # endregion
    # region 自动边缘检测生成坐标点,亮度检测
    def auto_range_generate_points(self, event=None):
        self.__auto_generate_multi_color(1)

    # endregion
    # region 取消
    def cancel(self, event=None):
        cancel_window(self)

    # endregion
    # region 运行主程序
    def run(self):
        self.mainloop()
    # endregion


# endregion
# region ADB截图
class ADBCapture:
    def __init__(self,print_output):
        print_output("ADB截图初始化完成")
        self.print_output = print_output

    def Capture(self, x1=None,y1=None,x2=None,y2=None,file=None):
        try:
            file_path = capture_screenshot()
            img = cv2.imdecode(np.fromfile(file_path, dtype=np.uint8), -1)
            img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
            mv_image = dxpyd.ManagedMemoryView(shape=img.shape, new_mv=img.view())
            # mv_image = img.view()
            gl_info.left_top = 0, 0
            self.print_output("截图完成")
            return mv_image
        except ValueError as e:
            self.print_output(e)
        except Exception as e:
            self.print_output(e)
# endregion
# region get_device_name
def get_device_name(adb_path):
    """
    获取设备名称
    :param adb_path: ADB文件所在目录
    :return: 设备名称
    """
    devices = subprocess.run(
        [adb_path, "devices"],
        stdout=subprocess.PIPE,
        creationflags=subprocess.CREATE_NO_WINDOW
    )
    devices = devices.stdout.decode("utf-8")
    devices = devices.split("\n")
    devices = [x.split("\t")[0] for x in devices if x]
    if len(devices) == 0:
        raise ValueError("未找到设备")
    return devices[1].strip()
# region ADB类操作
def capture_screenshot(adb_path=None, output_path="screenshot.png"):
    """
    使用本地ADB截取设备屏幕
    :param adb_path: ADB文件所在目录
    :param output_path: 截图保存路径
    """
    if adb_path is None:
        adb_path = os.path.join(PACKAGE_PATH,"ADB/adb.exe")

    # 步骤1: 确保ADB服务器启动
    # subprocess.run([adb_path, "start-server"], creationflags=subprocess.CREATE_NO_WINDOW)
    # 获取设备默认第一个名称
    name = get_device_name(adb_path)
    # 步骤2: 截屏到设备临时文件
    temp_file = "/sdcard/screen_temp.png"
    subprocess.run(
        [adb_path, "-s",name,"exec-out", "screencap -p > " + temp_file],
        shell=True,
        check=True,
        creationflags=subprocess.CREATE_NO_WINDOW
    )

    # 步骤3: 拉取截图到本地
    subprocess.run(
        [adb_path, "-s",name,"pull", temp_file, output_path],
        check=True,
        creationflags=subprocess.CREATE_NO_WINDOW
    )

    # # 步骤4: 清理设备临时文件
    # subprocess.run(
    #     [adb_path, "-s",name,"shell", "rm", temp_file],
    #     creationflags=subprocess.CREATE_NO_WINDOW
    # )
    return output_path


# endregion
# region 设置中心点的四周为红色or绿色
def is_points_red_or_green(capture, x, y):
    img = capture.get_memoryview()
    def func(_x, _y):
        _B, _G, _R = img[_y, _x, 0], img[_y, _x, 1], img[_y, _x, 2]
        # 直接比较（公式1）
        if _R > _B and _R > _G:
            return 1
        # 比例法（公式2）
        total = int(_B) + int(_G) + int(_R)
        if total == 0:
            return 0  # 黑色或无效像素
        red_ratio = int(_R) / total
        return 1 if red_ratio > 0.4 else 0  # 阈值可调

    # 四周四个角的点的颜色有2个及以上是红色则返回真
    res1 = func(x - 1, y - 1)
    res2 = func(x - 1, y + 1)
    res3 = func(x + 1, y - 1)
    res4 = func(x + 1, y + 1)
    # 四周为绿色
    if (res1 + res2 + res3 + res4) >= 2:
        return True


# endregion
# region 取消窗口
def cancel_window(self):
    self.destroy()
    gl_info.screen_type = False
# endregion
