# -*- coding: utf-8 -*-
# ****************************************************
# Author: xiong421
# Create: 2025/5/4 18:05
# Filename: public.py
# Description: 
# ***************************************************
# 界面尺寸控制
import os
import sys
from dxGame import *

PACKAGE_PATH = get_real_path()
HELP_LINES = 17  # 根据实际帮助信息行数调整
HOT_SOFT_KEY = False  # False允许,True全局禁止其他软件快捷键
LAST_TRIGGER_TIME = 0  # 上次触发时间
DEBOUNCE_TIME = 0.5  # 防抖时间0.5秒
