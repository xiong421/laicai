# -*- coding: utf-8 -*-
# ****************************************************
# Author: xiong421
# Create: 2025/5/4 17:54
# Filename: core.py
# Description: 
# ***************************************************

import time
from functools import partial
import sys
import ctypes
import os
from queue import Queue
import threading
from textwrap import dedent
from threading import Lock

import tkinter as tk
from tkinter import ttk
import tkinter
import keyboard
from colorama import Fore, Back, Style, init

from dxGame import *
import cv2,numpy as np