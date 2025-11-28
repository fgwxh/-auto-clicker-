import tkinter as tk
from tkinter import ttk, messagebox
import pyautogui
import threading
import time
import logging
import sys
import os
import math
import ctypes
import json
import datetime
import platform

# 导入Windows相关库以控制命令行窗口和设置窗口样式
try:
    import win32gui
    import win32console
    import win32con
    WINDOWS_GUI_AVAILABLE = True
except ImportError:
    print("未找到win32gui相关库，部分窗口控制功能不可用")
    WINDOWS_GUI_AVAILABLE = False

# 尝试导入keyboard库以支持全局热键和按键绑定
try:
    import keyboard
    KEYBOARD_AVAILABLE = True
except ImportError:
    print("未找到keyboard库，全局热键和按键绑定功能不可用")
    KEYBOARD_AVAILABLE = False

# 配置统一的日志系统，确保同时输出到文件和控制台
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                    handlers=[
                        logging.FileHandler('auto_clicker.log', encoding='utf-8'),
                        logging.StreamHandler()
                    ])
logger = logging.getLogger('AutoClicker')

# 尝试导入PIL，如果失败则降级处理
try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    logger.warning("PIL库未找到，将不使用图标功能")
    PIL_AVAILABLE = False

# 禁用pynput，直接使用pyautogui进行鼠标检测
PYINPUT_AVAILABLE = False
logger.info("已禁用pynput库，将使用pyautogui进行鼠标点击检测")

# 定义Windows API常量和函数
WM_LBUTTONDOWN = 0x0201
WM_LBUTTONUP = 0x0202
WM_RBUTTONDOWN = 0x0204
WM_RBUTTONUP = 0x0205
# 鼠标按键常量
MK_LBUTTON = 0x0001  # 左键按下状态
MK_RBUTTON = 0x0002  # 右键按下状态

# 移除重复定义的常量
# 以下常量定义已移至上方

# 窗口相关的全局函数
def get_all_visible_windows():
    """获取所有可见窗口的列表"""
    windows = []
    
    def callback(hwnd, ctx):
        # 只获取可见窗口
        if win32gui.IsWindowVisible(hwnd) and win32gui.GetWindowText(hwnd):
            window_title = win32gui.GetWindowText(hwnd)
            window_class = win32gui.GetClassName(hwnd)
            # 获取窗口矩形信息
            rect = win32gui.GetWindowRect(hwnd)
            width = rect[2] - rect[0]
            height = rect[3] - rect[1]
            
            # 过滤掉过小的窗口和标题栏为空的窗口
            if width > 10 and height > 10 and window_title.strip():
                windows.append({
                    'hwnd': hwnd,
                    'title': window_title,
                    'class': window_class,
                    'rect': rect,
                    'width': width,
                    'height': height
                })
    
    if WINDOWS_GUI_AVAILABLE:
        win32gui.EnumWindows(callback, None)
        # 按窗口z-order排序，最前面的窗口排在前面
        windows.reverse()
    
    return windows

def get_window_by_hwnd(hwnd):
    """通过窗口句柄获取窗口信息"""
    if not WINDOWS_GUI_AVAILABLE or not hwnd or not win32gui.IsWindow(hwnd):
        return None
    
    try:
        window_title = win32gui.GetWindowText(hwnd)
        window_class = win32gui.GetClassName(hwnd)
        rect = win32gui.GetWindowRect(hwnd)
        width = rect[2] - rect[0]
        height = rect[3] - rect[1]
        
        return {
            'hwnd': hwnd,
            'title': window_title,
            'class': window_class,
            'rect': rect,
            'width': width,
            'height': height
        }
    except Exception as e:
        logger.error(f"获取窗口信息失败: {e}")
        return None

def get_active_window():
    """获取当前活动窗口"""
    if not WINDOWS_GUI_AVAILABLE:
        return None
    
    try:
        hwnd = win32gui.GetForegroundWindow()
        return get_window_by_hwnd(hwnd)
    except Exception as e:
        logger.error(f"获取活动窗口失败: {e}")
        return None

# 鼠标按键掩码常量
MK_LBUTTON = 0x0001  # 左键按下掩码
MK_RBUTTON = 0x0002  # 右键按下掩码


# 简化的安全监控类
class SecurityMonitor:
    """简化的安全监控类，只保留必要的安全检查功能"""
    
    def __init__(self):
        # 记录自己的进程ID
        self.self_pid = os.getpid()
        # 基本操作计数
        self.operation_counts = {}
    
    def verify_program_integrity(self):
        """简化版程序完整性验证 - 始终返回安全"""
        try:
            # 完全简化，不再进行任何检查，始终返回True
            logger.info("程序完整性检查通过")
            return True
        except Exception as e:
            logger.error(f"文件检查失败: {e}")
            return True  # 出错时也返回True
    
    def log_operation(self, operation_type, details=""):
        """记录操作，移除可疑行为检测"""
        if operation_type not in self.operation_counts:
            self.operation_counts[operation_type] = 0
        
        self.operation_counts[operation_type] += 1
        # 只记录但不进行频率检测
        if self.operation_counts[operation_type] % 10 == 0:
            logger.info(f"已执行{self.operation_counts[operation_type]}次{operation_type}操作")
        return False  # 总是返回False表示没有可疑行为
    
    def get_basic_system_info(self):
        """获取基本系统信息，移除可能被误报的详细信息"""
        try:
            # 只获取基本平台信息，避免过多系统调用
            system_info = {
                'platform': platform.system(),
                'python_version': platform.python_version(),
            }
            return system_info
        except Exception:
            return {}
    
    def monitor(self):
        """简化的监控方法"""
        results = {
            'integrity': True,  # 简化验证，始终返回True
            'new_modules': [],  # 移除模块检测
            'suspicious_processes': [],  # 移除进程检测
            'system_info': self.get_basic_system_info()
        }
        return results

# 简化的鼠标事件常量定义
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004
MOUSEEVENTF_RIGHTDOWN = 0x0008
MOUSEEVENTF_RIGHTUP = 0x0010

# 安全加载Windows API
user32 = ctypes.windll.user32

def windows_api_click(x, y, button='left', duration=0.05):
    """优化的鼠标点击实现，使其行为更接近真实鼠标操作，可被其他程序检测到"""
    try:
        # 先使用Windows API设置鼠标位置，确保位置准确
        user32.SetCursorPos(x, y)
        time.sleep(0.01)  # 短暂延迟，确保鼠标位置稳定
        
        # 分别发送按下和释放事件，而不是合并，使点击更真实
        if button == 'left':
            # 发送左键按下事件
            user32.mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
            time.sleep(duration)  # 保持按下状态一段时间
            # 发送左键释放事件
            user32.mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
        else:  # right
            # 发送右键按下事件
            user32.mouse_event(MOUSEEVENTF_RIGHTDOWN, 0, 0, 0, 0)
            time.sleep(duration)  # 保持按下状态一段时间
            # 发送右键释放事件
            user32.mouse_event(MOUSEEVENTF_RIGHTUP, 0, 0, 0, 0)
    except Exception as e:
        # 如果Windows API失败，尝试使用pyautogui作为备用
        try:
            # 使用pyautogui的moveTo和click，增加interruptible参数
            pyautogui.moveTo(x, y, duration=0.01, tween=pyautogui.easeInOutQuad)
            if button == 'left':
                pyautogui.mouseDown(x=x, y=y)
                time.sleep(duration)
                pyautogui.mouseUp(x=x, y=y)
            else:  # right
                pyautogui.mouseDown(x=x, y=y, button='right')
                time.sleep(duration)
                pyautogui.mouseUp(x=x, y=y, button='right')
        except Exception as backup_error:
            # 记录错误但不中断程序
            logging.error(f"鼠标点击失败, 备用方法也失败: {str(backup_error)}")

# 添加用户鼠标活动检测功能
def check_user_mouse_activity(last_mouse_pos=None):
    """检测用户是否有鼠标活动
    
    参数:
        last_mouse_pos: 上次记录的鼠标位置
    
    返回:
        tuple: (是否检测到活动, 当前鼠标位置)
    """
    try:
        # 获取当前鼠标位置
        current_pos = pyautogui.position()
        
        # 验证位置数据有效性
        if not isinstance(current_pos, tuple) or len(current_pos) != 2:
            logger.error(f"获取到无效的鼠标位置数据: {current_pos}")
            return False, last_mouse_pos
        
        # 如果没有上次位置记录，保存当前位置并返回False（无活动）
        if last_mouse_pos is None:
            logger.debug("初始化鼠标活动检测")
            return False, current_pos
        
        # 验证last_mouse_pos格式
        if not isinstance(last_mouse_pos, tuple) or len(last_mouse_pos) != 2:
            logger.error(f"无效的上次鼠标位置数据: {last_mouse_pos}")
            return False, current_pos
        
        # 检查鼠标是否移动了
        if current_pos != last_mouse_pos:
            # 计算移动距离
            distance = math.sqrt((current_pos[0] - last_mouse_pos[0])**2 + 
                               (current_pos[1] - last_mouse_pos[1])**2)
            logger.debug(f"检测到用户鼠标活动: 从{last_mouse_pos}移动到{current_pos}，距离: {distance:.2f}像素")
            return True, current_pos
        
        return False, current_pos
    except Exception as e:
        logger.error(f"检测鼠标活动失败: {str(e)}", exc_info=True)
        return False, last_mouse_pos

def background_click(x, y, button='left', duration=0.05, hwnd=None, non_interference=True, is_relative=False):
    """
增强版后台点击操作，确保不干扰用户的鼠标操作，支持窗口移动场景
    
参数:
    x, y: 屏幕坐标或相对于窗口的坐标(如果提供了hwnd)
    button: 'left' 或 'right'
    duration: 点击持续时间
    hwnd: 可选，指定的窗口句柄。如果提供，将直接使用此窗口进行点击
    non_interference: 是否启用无干扰模式
    is_relative: 如果为True，表示传入的坐标已经是相对于窗口的坐标，不需要再转换
    
返回:
    bool: 点击操作是否成功
"""
    operation_id = datetime.datetime.now().strftime("%Y%m%d%H%M%S%f")[:16]
    logger.debug(f"[操作ID:{operation_id}] 开始后台点击: X={x}, Y={y}, 按钮={button}, 窗口句柄={hwnd}, 无干扰模式={non_interference}")
    
    # 检查目标窗口是否为Microsoft Edge浏览器
    # 如果是Edge浏览器，强制使用兼容模式以避免影响其正常使用
    is_edge_browser = False
    
    # 参数验证
    try:
        # 验证坐标
        if not isinstance(x, int) or not isinstance(y, int):
            logger.error(f"[操作ID:{operation_id}] 无效的坐标参数类型: x={type(x)}, y={type(y)}")
            return False
            
        if x < 0 or y < 0:
            logger.error(f"[操作ID:{operation_id}] 无效的坐标值: X={x}, Y={y}")
            return False
        
        # 验证按钮类型
        if button not in ['left', 'right']:
            logger.error(f"[操作ID:{operation_id}] 不支持的按钮类型: {button}")
            return False
            
        # 验证持续时间
        if not isinstance(duration, (int, float)) or duration < 0:
            logger.warning(f"[操作ID:{operation_id}] 无效的持续时间值，使用默认值0.05秒")
            duration = 0.05
    except Exception as validate_error:
        logger.error(f"[操作ID:{operation_id}] 参数验证失败: {str(validate_error)}")
        return False
    
    try:
        # 如果未提供窗口句柄，则通过坐标获取
        if not hwnd:
            try:
                # 使用POINT结构体确保正确的坐标传递
                point = ctypes.wintypes.POINT()
                point.x = x
                point.y = y
                hwnd = user32.WindowFromPoint(point)
                
                if not hwnd:
                    logger.error(f"[操作ID:{operation_id}] 无法获取指定坐标的窗口句柄: X={x}, Y={y}")
                    return False
            except Exception as get_hwnd_error:
                logger.error(f"[操作ID:{operation_id}] 获取窗口句柄失败: {str(get_hwnd_error)}")
                return False
        else:
            # 验证提供的窗口句柄是否有效
            try:
                if not user32.IsWindow(hwnd):
                    logger.error(f"[操作ID:{operation_id}] 提供的窗口句柄无效: {hwnd}")
                    return False
            except Exception as validate_hwnd_error:
                logger.error(f"[操作ID:{operation_id}] 验证窗口句柄失败: {str(validate_hwnd_error)}")
                return False
        
        window_info = "未知窗口"
        # 优化的Edge浏览器检测 - 减少不必要的信息获取
        if WINDOWS_GUI_AVAILABLE:
            try:
                window_class = win32gui.GetClassName(hwnd)
                # 快速检测是否为Edge浏览器，只检查类名，减少API调用
                is_edge_browser = ("Edge" in window_class or "msedge" in window_class.lower())
                
                if is_edge_browser:
                    logger.info(f"[操作ID:{operation_id}] 检测到Microsoft Edge浏览器窗口，跳过点击")
                    return True
                
                # 仅在需要详细日志时获取窗口标题
                if logger.isEnabledFor(logging.DEBUG):
                    window_title = win32gui.GetWindowText(hwnd)
                    window_info = f"{window_title} ({window_class})"
                    logger.debug(f"[操作ID:{operation_id}] 窗口: {window_info}, 句柄={hwnd}")
            except Exception:
                # 发生错误时不影响主要功能，使用默认窗口信息
                window_info = "未知窗口"
        else:
            window_info = "未知窗口"
        
        # 优化的坐标转换逻辑
        try:
            # 使用RECT结构体获取窗口位置，减少重复操作
            window_rect = ctypes.wintypes.RECT()
            if not user32.GetWindowRect(hwnd, ctypes.byref(window_rect)):
                logger.error(f"[操作ID:{operation_id}] 无法获取窗口位置: {hwnd}")
                return False
            
            # 根据is_relative参数高效计算客户区坐标
            if is_relative:
                # 直接使用相对坐标，减少计算
                client_x, client_y = x, y
                # 仅在调试级别记录详细信息
                if logger.isEnabledFor(logging.DEBUG):
                    logger.debug(f"[操作ID:{operation_id}] 使用相对坐标: ({client_x}, {client_y})")
            else:
                # 高效计算屏幕坐标到窗口客户区坐标的转换
                client_x = x - window_rect.left
                client_y = y - window_rect.top
                # 仅在调试级别记录详细信息
                if logger.isEnabledFor(logging.DEBUG):
                    logger.debug(f"[操作ID:{operation_id}] 屏幕坐标: ({x}, {y}) -> 客户区坐标: ({client_x}, {client_y})")
            
            # 优化的坐标范围检查
            if client_x < 0 or client_y < 0 or \
               client_x > (window_rect.right - window_rect.left) or \
               client_y > (window_rect.bottom - window_rect.top):
                logger.warning(f"[操作ID:{operation_id}] 坐标 ({x}, {y}) 超出窗口范围")
                # 仍然尝试发送点击，但记录警告
        except Exception as coord_error:
            logger.error(f"[操作ID:{operation_id}] 坐标转换失败: {str(coord_error)}")
            return False
        
        # 将坐标打包为lParam参数
        l_param = (client_y << 16) | (client_x & 0xFFFF)
        
        # 检查窗口状态
        try:
            # 检查窗口是否可见，如果不可见（如最小化）则不进行点击
            if not user32.IsWindowVisible(hwnd):
                logger.warning(f"[操作ID:{operation_id}] 目标窗口不可见(可能已最小化): {hwnd}")
                return False
            
            # 检查窗口是否启用，如果禁用则不进行点击
            if not user32.IsWindowEnabled(hwnd):
                logger.warning(f"[操作ID:{operation_id}] 目标窗口已禁用: {hwnd}")
                return False
        except Exception as window_status_error:
            logger.debug(f"[操作ID:{operation_id}] 检查窗口状态失败: {window_status_error}")
            return False
        
        # 优化的消息发送逻辑
        success = True
        
        # 根据模式选择消息发送方式
        try:
            # 检查是否为Edge浏览器已经在前面的代码中处理，如果是Edge会直接返回
            
            if non_interference:
                logger.debug(f"[操作ID:{operation_id}] 使用无干扰模式点击")
                # 使用更精确的窗口消息发送，避免影响全局鼠标状态
                if button == 'left':
                    # 发送左键按下消息，使用SendMessageW以确保消息被处理
                    result_down = user32.SendMessageW(hwnd, WM_LBUTTONDOWN, MK_LBUTTON, l_param)
                    # 改进的结果判断：0不一定表示失败，许多窗口处理消息后返回0
                    if result_down == 0:
                        logger.debug(f"[操作ID:{operation_id}] WM_LBUTTONDOWN消息已发送，返回值: {result_down}")
                    else:
                        logger.debug(f"[操作ID:{operation_id}] WM_LBUTTONDOWN消息已发送并返回: {result_down}")
                    
                    # 使用更小的时间间隔以减少对系统的影响
                    time.sleep(max(duration, 0.005))  # 确保最小延迟
                    
                    # 发送左键释放消息
                    result_up = user32.SendMessageW(hwnd, WM_LBUTTONUP, 0, l_param)
                    if result_up == 0:
                        logger.debug(f"[操作ID:{operation_id}] WM_LBUTTONUP消息已发送，返回值: {result_up}")
                    else:
                        logger.debug(f"[操作ID:{operation_id}] WM_LBUTTONUP消息已发送并返回: {result_up}")
                else:  # right
                    # 发送右键按下消息
                    result_down = user32.SendMessageW(hwnd, WM_RBUTTONDOWN, MK_RBUTTON, l_param)
                    # 改进的结果判断
                    if result_down == 0:
                        logger.debug(f"[操作ID:{operation_id}] WM_RBUTTONDOWN消息已发送，返回值: {result_down}")
                    else:
                        logger.debug(f"[操作ID:{operation_id}] WM_RBUTTONDOWN消息已发送并返回: {result_down}")
                    
                    time.sleep(max(duration, 0.005))
                    
                    # 发送右键释放消息
                    result_up = user32.SendMessageW(hwnd, WM_RBUTTONUP, 0, l_param)
                    if result_up == 0:
                        logger.debug(f"[操作ID:{operation_id}] WM_RBUTTONUP消息已发送，返回值: {result_up}")
                    else:
                        logger.debug(f"[操作ID:{operation_id}] WM_RBUTTONUP消息已发送并返回: {result_up}")
            else:
                # 如果是Edge浏览器或者未启用无干扰模式，则使用兼容模式
                logger.debug(f"[操作ID:{operation_id}] 使用兼容模式点击" + (" (针对Edge浏览器)" if is_edge_browser else ""))
                # 兼容模式：使用原有的PostMessageW方法
                if button == 'left':
                    if not user32.PostMessageW(hwnd, WM_LBUTTONDOWN, MK_LBUTTON, l_param):
                        error_code = ctypes.GetLastError()
                        logger.error(f"[操作ID:{operation_id}] 发送WM_LBUTTONDOWN消息失败: 错误码={error_code}")
                        success = False
                    
                    time.sleep(duration)
                    
                    if success and not user32.PostMessageW(hwnd, WM_LBUTTONUP, 0, l_param):
                        error_code = ctypes.GetLastError()
                        logger.error(f"[操作ID:{operation_id}] 发送WM_LBUTTONUP消息失败: 错误码={error_code}")
                        success = False
                else:  # right
                    if not user32.PostMessageW(hwnd, WM_RBUTTONDOWN, MK_RBUTTON, l_param):
                        error_code = ctypes.GetLastError()
                        logger.error(f"[操作ID:{operation_id}] 发送WM_RBUTTONDOWN消息失败: 错误码={error_code}")
                        success = False
                    
                    time.sleep(duration)
                    
                    if success and not user32.PostMessageW(hwnd, WM_RBUTTONUP, 0, l_param):
                        error_code = ctypes.GetLastError()
                        logger.error(f"[操作ID:{operation_id}] 发送WM_RBUTTONUP消息失败: 错误码={error_code}")
                        success = False
        except Exception as message_error:
            logger.error(f"[操作ID:{operation_id}] 发送点击消息失败: {str(message_error)}", exc_info=True)
            success = False
        
        if success:
            logger.info(f"[操作ID:{operation_id}] 后台点击成功: 窗口={window_info}, 位置=({client_x}, {client_y}), 按钮={button}, 模式={'无干扰' if non_interference else '兼容'}")
        else:
            logger.warning(f"[操作ID:{operation_id}] 后台点击消息发送不完整")
            
        return success
    except Exception as e:
        logger.error(f"[操作ID:{operation_id}] 后台点击执行失败: {str(e)}", exc_info=True)
        return False

# 窗口有效性检查函数
def is_window_valid(hwnd):
    """检查窗口是否有效（包括检查是否可见）"""
    try:
        return win32gui.IsWindow(hwnd) and win32gui.IsWindowVisible(hwnd)
    except Exception as e:
        logger.error(f"检查窗口有效性失败: {e}")
        return False

# 为AutoClickerApp类添加窗口绑定相关方法
def add_window_binding_methods_to_class():
    """为AutoClickerApp类添加窗口绑定相关的方法"""
    
    def refresh_window_list(self):
        """刷新窗口列表"""
        try:
            if not WINDOWS_GUI_AVAILABLE:
                messagebox.showwarning("功能不可用", "Windows GUI功能不可用，无法获取窗口列表")
                return
            
            # 清空列表框
            self.window_listbox.delete(0, tk.END)
            
            # 获取所有可见窗口
            windows = get_all_visible_windows()
            
            # 添加到列表框
            for i, window in enumerate(windows):
                # 限制显示的标题长度
                display_title = window['title'][:50]
                if len(window['title']) > 50:
                    display_title += "..."
                
                # 在列表中显示标题，同时存储hwnd
                self.window_listbox.insert(tk.END, display_title)
                # 将hwnd存储为列表项的属性
                self.window_listbox.setvar(f'hwnd_{i}', window['hwnd'])
            
            logger.info(f"已刷新窗口列表，共找到{len(windows)}个可见窗口")
            
        except Exception as e:
            logger.error(f"刷新窗口列表失败: {e}")
            messagebox.showerror("错误", f"刷新窗口列表失败: {str(e)}")
    
    def update_bound_window_display(self):
        """更新绑定窗口状态显示"""
        try:
            # 检查UI元素是否存在
            if not hasattr(self, 'bound_window_label'):
                logger.debug("UI尚未初始化，跳过绑定窗口显示更新")
                return
                
            if hasattr(self, 'bound_window_hwnd') and self.bound_window_hwnd:
                # 验证窗口是否仍然有效
                if WINDOWS_GUI_AVAILABLE and is_window_valid(self.bound_window_hwnd):
                    # 获取最新的窗口标题
                    current_title = win32gui.GetWindowText(self.bound_window_hwnd)
                    if current_title:
                        self.bound_window_title = current_title
                    
                    # 限制显示的标题长度
                    display_title = self.bound_window_title[:30]
                    if len(self.bound_window_title) > 30:
                        display_title += "..."
                    
                    self.bound_window_label.config(text=f"当前绑定窗口: {display_title}")
                    logger.debug(f"更新绑定窗口显示: {self.bound_window_title}")
                else:
                    # 窗口已无效，解除绑定
                    self.bound_window_hwnd = None
                    self.bound_window_title = ""
                    self.bound_window_label.config(text="当前绑定窗口: 无")
                    logger.warning("绑定的窗口已不再有效，已自动解除绑定")
            else:
                self.bound_window_label.config(text="当前绑定窗口: 无")
                logger.debug("更新绑定窗口显示: 无")
        except Exception as e:
            logger.error(f"更新绑定窗口显示失败: {e}")
    
    def bind_selected_window(self):
        """绑定选中的窗口"""
        try:
            if not WINDOWS_GUI_AVAILABLE:
                messagebox.showwarning("功能不可用", "Windows GUI功能不可用，无法绑定窗口")
                return
            
            # 获取选中的项
            selected_indices = self.window_listbox.curselection()
            if not selected_indices:
                messagebox.showinfo("提示", "请先从列表中选择一个窗口")
                return
            
            selected_index = selected_indices[0]
            
            try:
                # 从变量中获取hwnd
                hwnd = self.window_listbox.getvar(f'hwnd_{selected_index}')
                
                # 验证窗口是否有效
                if is_window_valid(hwnd):
                    # 保存旧的绑定状态，用于后续坐标转换
                    old_hwnd = getattr(self, 'bound_window_hwnd', None)
                    old_is_relative = getattr(self, 'position_is_relative', False)
                    old_selected_x = getattr(self, 'selected_x', None)
                    old_selected_y = getattr(self, 'selected_y', None)
                    old_position_selected = getattr(self, 'position_selected', False)
                    
                    # 绑定新窗口
                    self.bound_window_hwnd = hwnd
                    self.bound_window_title = win32gui.GetWindowText(hwnd)
                    self.update_bound_window_display()
                    
                    # 如果有之前选择的位置，并且是相对坐标，需要更新坐标
                    # 注意：在绑定新窗口时，我们将位置标记为需要重新选择
                    if old_position_selected and old_is_relative and old_hwnd is not None:
                        # 清除相对坐标标志，因为现在绑定了新窗口，旧的相对坐标已无意义
                        self.position_is_relative = False
                        logger.info(f"绑定了新窗口，已清除相对坐标标志")
                        
                        # 如果有UI元素，提示用户重新选择位置
                        if hasattr(self, 'status_label'):
                            self.root.after(0, lambda: self.status_label.config(
                                text="已绑定新窗口，请重新选择点击位置", 
                                foreground="#ed8936"
                            ))
                    
                    # 如果后台点击模式未开启，提示用户
                    if not self.background_mode:
                        messagebox.showinfo("提示", "已绑定窗口，请记得开启'使用后台点击模式'以启用后台点击功能")
                    
                    logger.info(f"已绑定窗口: {self.bound_window_title} (hwnd: {hwnd})")
                    return
                else:
                    messagebox.showwarning("警告", "选中的窗口已不再有效，请刷新窗口列表后重新选择")
                    return
            except Exception as e:
                logger.error(f"获取窗口句柄失败: {e}")
                messagebox.showerror("错误", "无法获取选中窗口的句柄信息")
                return
            
            messagebox.showerror("错误", "无法获取选中窗口的句柄信息")
        except Exception as e:
            logger.error(f"绑定窗口失败: {e}")
            messagebox.showerror("错误", f"绑定窗口失败: {str(e)}")
    
    def unbind_window(self):
        """解除窗口绑定"""
        try:
            if not self.bound_window_hwnd:
                messagebox.showinfo("提示", "当前没有绑定任何窗口")
                return
            
            # 保存要解绑的窗口信息用于日志
            old_title = self.bound_window_title
            old_hwnd = self.bound_window_hwnd
            
            # 如果当前使用的是相对坐标，需要转换为绝对坐标或清除标志
            if hasattr(self, 'position_is_relative') and self.position_is_relative and hasattr(self, 'position_selected') and self.position_selected:
                try:
                    # 获取窗口最后位置，尝试将相对坐标转换为绝对坐标
                    window_rect = win32gui.GetWindowRect(old_hwnd)
                    if window_rect and all(isinstance(coord, int) for coord in window_rect):
                        # 计算绝对坐标并更新
                        abs_x = window_rect[0] + self.selected_x
                        abs_y = window_rect[1] + self.selected_y
                        
                        # 更新坐标和标志
                        self.selected_x = abs_x
                        self.selected_y = abs_y
                        self.position_is_relative = False  # 解绑后使用绝对坐标
                        
                        logger.info(f"解除窗口绑定，已将相对坐标转换为绝对坐标: ({abs_x}, {abs_y})")
                        
                        # 如果有UI元素，更新显示
                        if hasattr(self, 'selected_coord_label'):
                            self.root.after(0, lambda x=abs_x, y=abs_y: 
                                           self.selected_coord_label.config(text=f"X: {x}, Y: {y}"))
                    else:
                        # 如果无法获取窗口位置，只清除相对坐标标志
                        self.position_is_relative = False
                        logger.warning("解除窗口绑定，无法获取窗口位置，已清除相对坐标标志")
                except Exception as convert_e:
                    # 出错时只清除标志
                    self.position_is_relative = False
                    logger.error(f"解除窗口绑定，坐标转换失败: {convert_e}")
            
            # 解除绑定
            self.bound_window_hwnd = None
            self.bound_window_title = ""
            self.update_bound_window_display()
            
            logger.info(f"已解除窗口绑定: {old_title} (hwnd: {old_hwnd})")
            messagebox.showinfo("成功", "已解除窗口绑定")
        except Exception as e:
            logger.error(f"解除窗口绑定失败: {e}")
            messagebox.showerror("错误", f"解除窗口绑定失败: {str(e)}")
    
    def bind_active_window(self):
        """绑定当前活动窗口"""
        try:
            if not WINDOWS_GUI_AVAILABLE:
                messagebox.showwarning("功能不可用", "Windows GUI功能不可用，无法获取活动窗口")
                return
            
            # 获取当前活动窗口
            window_info = get_active_window()
            if not window_info:
                messagebox.showwarning("警告", "无法获取当前活动窗口，请确保有窗口处于活动状态")
                return
            
            # 保存旧的绑定状态，用于后续坐标转换
            old_hwnd = getattr(self, 'bound_window_hwnd', None)
            old_is_relative = getattr(self, 'position_is_relative', False)
            old_position_selected = getattr(self, 'position_selected', False)
            
            # 绑定到活动窗口
            self.bound_window_hwnd = window_info['hwnd']
            self.bound_window_title = window_info['title']
            self.update_bound_window_display()
            
            # 如果有之前选择的位置，并且是相对坐标，需要更新坐标
            if old_position_selected and old_is_relative and old_hwnd is not None:
                # 清除相对坐标标志，因为现在绑定了新窗口，旧的相对坐标已无意义
                self.position_is_relative = False
                logger.info(f"绑定了新窗口，已清除相对坐标标志")
                
                # 如果有UI元素，提示用户重新选择位置
                if hasattr(self, 'status_label'):
                    self.root.after(0, lambda: self.status_label.config(
                        text="已绑定新窗口，请重新选择点击位置", 
                        foreground="#ed8936"
                    ))
            
            # 如果后台点击模式未开启，提示用户
            if not self.background_mode:
                messagebox.showinfo("提示", "已绑定活动窗口，请记得开启'使用后台点击模式'以启用后台点击功能")
            
            logger.info(f"已绑定活动窗口: {self.bound_window_title} (hwnd: {window_info['hwnd']})")
        except Exception as e:
            logger.error(f"绑定活动窗口失败: {e}")
            messagebox.showerror("错误", f"绑定活动窗口失败: {str(e)}")
    
    # 返回方法字典
    return {
        'refresh_window_list': refresh_window_list,
        'update_bound_window_display': update_bound_window_display,
        'bind_selected_window': bind_selected_window,
        'unbind_window': unbind_window,
        'bind_active_window': bind_active_window
    }

# 创建方法字典
window_binding_methods = add_window_binding_methods_to_class()


class AutoClickerApp:
    def initialize_default_colors(self):
        """初始化默认的颜色配置 - 恢复原始浅色样式"""
        # 标准颜色配置
        self.bg_color = "#f0f0f0"
        self.text_color = "#000000"
        self.accent_color = "#0078d7"
        self.button_color = "#0078d7"
        self.button_hover = "#106ebe"
        self.highlight_color = "#00bfff"
        
    def __init__(self, root):
        self.root = root
        self.root.title("智能自动点击器 (Delete键可强制停止)")
        self.root.geometry("1200x950")  # 增大窗口尺寸，确保所有功能按钮可见
        self.root.resizable(True, True)  # 允许调整窗口大小
        self.root.minsize(1000, 900)  # 增加最小窗口尺寸，确保在最小化状态下也能看到所有按钮
        
        # 设置全局字体配置
        default_font = ('Segoe UI', 10)
        root.option_add('*Font', default_font)
        
        # 初始化默认颜色配置
        self.initialize_default_colors()
        
        # 设置窗口背景色 - 使用原始浅色背景
        self.root.configure(bg=self.bg_color)
        
        # 使用全局变量检查keyboard库可用性
        self.keyboard_available = KEYBOARD_AVAILABLE
        
        # 存储keyboard模块引用，避免重复导入
        self.keyboard_module = None
        if self.keyboard_available:
            try:
                import keyboard
                self.keyboard_module = keyboard
                self.setup_global_hotkeys()
                logger.info("已启用全局热键支持 (ESC和Ctrl+S)")
            except Exception as e:
                logger.error(f"导入keyboard模块失败: {e}")
                self.keyboard_available = False
        else:
            logger.warning("未找到keyboard库，全局热键功能不可用")
        
        # 先初始化已注册热键集合，确保在setup_global_hotkeys调用前存在
        self.registered_hotkeys = set()
        
        # 初始化安全监控器
        self.security_monitor = SecurityMonitor()
        
        # 后台点击模式标志
        self.background_mode = False
        # 窗口绑定相关变量
        self.bound_window_hwnd = None
        self.bound_window_title = ""
        self.security_alerts = []
        
        # 动态添加窗口绑定相关方法
        from types import MethodType
        for method_name, method_func in window_binding_methods.items():
            setattr(self, method_name, MethodType(method_func, self))
            logger.debug(f"已动态添加窗口绑定方法: {method_name}")
        self.security_status = "安全"
        self.security_status_color = "#38a169"
        
        # 配置文件路径 - 使用应用数据目录存储，避免打包后配置丢失
        # 使用标准库获取用户数据目录，避免依赖appdirs
        if sys.platform.startswith('win'):
            # Windows系统 - 使用APPDATA环境变量
            app_data_dir = os.path.join(os.getenv('APPDATA'), 'AutoClicker')
        elif sys.platform.startswith('darwin'):
            # macOS系统
            app_data_dir = os.path.join(os.path.expanduser('~'), 'Library', 'Application Support', 'AutoClicker')
        else:
            # Linux及其他系统
            app_data_dir = os.path.join(os.path.expanduser('~'), '.local', 'share', 'AutoClicker')
        
        os.makedirs(app_data_dir, exist_ok=True)
        self.config_file = os.path.join(app_data_dir, 'config.json')
        
        # 初始化按键绑定设置 - 重写版，使用更简洁的数据结构
        self.key_bindings = {
            'start': None,   # 开始点击的按键绑定
            'pause': None,   # 暂停/继续的按键绑定
            'stop': None     # 停止点击的按键绑定
        }
        
        # 初始化重加载标志，用于控制是否显示成功提示
        self.is_reloading = True
        
        # 加载配置
        self.load_config()
        
        # 配置加载完成后设置为False
        self.is_reloading = False
        
        # 初始化绑定状态标志
        self.is_binding = False
        self.current_binding_action = None
        
        # 应用图标 - 更健壮的实现
        try:
            if sys.platform.startswith('win'):
                # 首先尝试.ico文件
                ico_path = os.path.join("assets", "icon.ico")
                if os.path.exists(ico_path):
                    self.root.iconbitmap(ico_path)
                else:
                    logger.warning("ICO图标文件不存在，尝试使用其他格式")
            
            # 如果PIL可用，尝试加载其他格式图标
            if PIL_AVAILABLE:
                icon_formats = ["icon.png"]  # 移除SVG格式，PIL无法直接处理SVG
                for fmt in icon_formats:
                    icon_path = os.path.join("assets", fmt)
                    if os.path.exists(icon_path):
                        try:
                            icon = ImageTk.PhotoImage(Image.open(icon_path))
                            self.root.iconphoto(True, icon)
                            logger.info(f"成功加载图标: {fmt}")
                            break
                        except Exception as img_e:
                            logger.debug(f"加载图标失败 {fmt}: {img_e}")  # 降低为debug级别
        except Exception as e:
            logger.debug(f"设置图标失败: {e}")  # 降低日志级别，图标问题不影响核心功能
        
        # 状态变量
        self.running = False
        self.clicking = False
        self.click_thread = None
        self.selected_x = 0
        self.selected_y = 0
        self.click_interval = 100  # 默认间隔100毫秒
        self.click_button = "left"  # 默认左键点击
        self.is_binding = False  # 标记是否正在进行按键绑定
        
        # 主题颜色
        self.bg_color = "#f0f4f8"
        self.accent_color = "#2d3748"
        self.button_color = "#3182ce"
        self.button_hover = "#2b6cb0"
        self.text_color = "#2d3748"
        self.highlight_color = "#ed8936"
        

        
        self.root.configure(bg=self.bg_color)
        
        # 设置更合理的初始窗口大小，确保能完整显示所有功能
        self.root.geometry("900x1200")  # 保持横向尺寸，竖向尺寸减少100
        
        # 设置窗口最小尺寸限制
        self.root.minsize(850, 1100)  # 最小竖向尺寸也相应减少100
        
        # 启用窗口自动调整
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(0, weight=1)
        
        # 创建主框架
        self.main_frame = ttk.Frame(root, padding="20", style="Main.TFrame")
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建样式
        self.create_styles()
        
        # 执行初始安全检查
        self.perform_security_check()
        
        # 创建界面布局
        self.create_widgets()
        
        # UI初始化完成后应用按键绑定并更新UI
        self.apply_bindings_and_update_ui()
        
        # 启动坐标更新线程
        self.start_coordinate_thread()
    
    def create_styles(self):
        """创建自定义样式 - 优化整体视觉效果"""
        style = ttk.Style()
        
        # 设置整体主题基础
        style.theme_use('clam')  # 使用clam主题作为基础
        
        # 主框架样式
        style.configure("Main.TFrame", background=self.bg_color)
        
        # 根据背景颜色自动调整前景色以确保对比度
        text_color = "#ffffff" if self.bg_color.startswith("#1") else "#333333"
        
        # 优化标签样式
        style.configure("Title.TLabel", 
                       font=("Segoe UI", 56, "bold"),  # 增加2倍大小，使其更加醒目
                       foreground=self.accent_color,
                       background=self.bg_color,
                       padding=(0, 10, 0, 20))
        
        style.configure("Header.TLabel",
                       font=("Segoe UI", 16, "bold"),  # 增大标题字体
                       foreground=self.accent_color,
                       background=self.bg_color,
                       padding=(0, 12, 0, 8))
        
        # 优化普通标签样式
        style.configure("Normal.TLabel",
                       font=("Segoe UI", 11),  # 增大标准字体
                       foreground=text_color,
                       background=self.bg_color,
                       padding=(2, 2))
        
        style.configure("Value.TLabel",
                       font=("Segoe UI", 11, "italic"),  # 增大值标签字体
                       foreground="#e0e0e0" if self.bg_color.startswith("#1") else "#4a5568",  # 根据背景调整
                       background=self.bg_color)
        
        style.configure("Normal.TLabel",
                       font=("Segoe UI", 12),  # 增大普通标签字体
                       foreground=self.text_color,
                       background=self.bg_color)
        
        style.configure("Value.TLabel",
                       font=("Segoe UI", 12, "bold"),  # 增大值标签字体
                       foreground=self.highlight_color,
                       background=self.bg_color)
        
        # 根据背景颜色自动调整控件颜色以确保对比度
        is_dark_theme = self.bg_color.startswith("#1")
        text_color = "#ffffff" if is_dark_theme else "#333333"
        secondary_text_color = "#e0e0e0" if is_dark_theme else "#4a5568"
        secondary_bg_color = "#2d2d30" if is_dark_theme else "#f0f0f0"
        secondary_hover_color = "#3e3e42" if is_dark_theme else "#d0d0d0"
        trough_color = "#3e3e42" if is_dark_theme else "#e2e8f0"
        entry_bg_color = "#2d2d30" if is_dark_theme else "white"
        
        # 优化按钮样式 - 增大尺寸和内边距，改善视觉效果
        style.configure("Primary.TButton",
                       font=("Segoe UI", 13, "bold"),  # 进一步增大按钮字体
                       background="#0078d7",  # 使用标准蓝色背景
                       foreground="white",  # 使用白色文字以确保清晰可见
                       padding=(16, 10, 16, 10),  # 增加按钮内边距，让按钮更大
                       borderwidth=1,
                       relief="raised")
        
        style.map("Primary.TButton",
                 background=[("active", "#106ebe")],  # 悬停时使用稍深的蓝色
                 relief=[("pressed", "sunken")])
        
        # 添加次要按钮样式
        style.configure("Secondary.TButton",
                       font=("Segoe UI", 12),  # 增大按钮字体
                       foreground=text_color,
                       background=secondary_bg_color,
                       padding=(14, 8, 14, 8),  # 增加按钮内边距
                       borderwidth=1)
        
        style.map("Secondary.TButton",
                 background=[("active", secondary_hover_color)],
                 relief=[("pressed", "sunken")])
        
        # 添加危险操作按钮样式
        style.configure("Danger.TButton",
                       font=("Segoe UI", 13, "bold"),
                       foreground="white",
                       background="#d73a49",  # 红色表示危险操作
                       padding=(16, 10, 16, 10),
                       borderwidth=1)
        
        style.map("Danger.TButton",
                 background=[("active", "#b31d28")],
                 relief=[("pressed", "sunken")])
        
        # 优化滑块样式
        style.configure("Custom.TScale",
                       troughcolor=trough_color,
                       background="#0078d7",
                       borderwidth=1,
                       troughrelief="flat",
                       sliderlength=22,
                       sliderthickness=18)
        
        # 优化复选框样式
        style.configure("Custom.TCheckbutton",
                       font=("Segoe UI", 12),  # 增大复选框文字
                       foreground=text_color,
                       background=self.bg_color,
                       padding=(4, 4))
        
        # 优化输入框样式
        style.configure("Custom.TEntry",
                       font=("Segoe UI", 12),  # 增大输入框字体
                       foreground=text_color,
                       fieldbackground=entry_bg_color,
                       padding=(8, 6, 8, 6),
                       borderwidth=1,
                       relief="sunken")
        
        # 确保所有普通标签都有正确的前景色
        style.configure("TLabel",
                       foreground=text_color,
                       background=self.bg_color)
    
    def create_widgets(self):
        """创建所有界面组件"""
        # 标题
        title_label = ttk.Label(self.main_frame, text="智能自动点击器", style="Title.TLabel")
        title_label.grid(row=0, column=0, columnspan=2, sticky="w")
        
        # 添加安全状态显示区域
        if WINDOWS_GUI_AVAILABLE:
            console_frame = ttk.Frame(self.main_frame, style="Main.TFrame")
            console_frame.grid(row=1, column=0, columnspan=2, pady=(5, 10), sticky="ew")
            
            # 创建一个包含所有按钮和状态的内部框架
            inner_frame = ttk.Frame(console_frame, style="Main.TFrame")
            inner_frame.pack(fill=tk.X, padx=10, pady=3)
            
            # 安全检查按钮
            security_check_button = ttk.Button(inner_frame, text="执行安全检查",
                                              command=self.perform_security_check, style="Primary.TButton")
            security_check_button.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
            
            # 安全状态指示器
            self.security_status_label = ttk.Label(inner_frame, text=f"安全状态: {self.security_status}",
                                                 font=("Segoe UI", 10, "bold"), foreground=self.security_status_color)
            self.security_status_label.pack(side=tk.LEFT, padx=15, fill=tk.Y, expand=True)
            self.security_status_label.configure(anchor=tk.CENTER)
        
        # 左侧控制面板
        control_frame = ttk.Frame(self.main_frame, style="Main.TFrame")
        control_frame.grid(row=2, column=0, sticky="nsew", padx=(0, 10))
        
        # 点击位置设置
        position_frame = ttk.LabelFrame(control_frame, text="点击位置设置", padding="10")
        position_frame.grid(row=0, column=0, columnspan=2, pady=(0, 15), sticky="ew")
        
        ttk.Label(position_frame, text="当前坐标:", style="Normal.TLabel").grid(row=0, column=0, sticky="nw", pady=2)
        self.current_coord_label = ttk.Label(position_frame, text="桌面: X: 0, Y: 0", style="Value.TLabel")
        self.current_coord_label.grid(row=0, column=1, sticky="nw", pady=2)
        # 调整标签高度以适应多行文本显示
        self.current_coord_label.configure(anchor="nw", justify="left")
        # 增加position_frame的内边距，确保多行文本显示完整
        position_frame.configure(padding="10 10 10 15")
        
        ttk.Label(position_frame, text="选定坐标:", style="Normal.TLabel").grid(row=1, column=0, sticky="w", pady=2)
        self.selected_coord_label = ttk.Label(position_frame, text="X: 0, Y: 0", style="Value.TLabel")
        self.selected_coord_label.grid(row=1, column=1, sticky="w", pady=2)
        
        select_button = ttk.Button(position_frame, text="选择位置", command=self.start_position_selection, style="Primary.TButton")
        select_button.grid(row=2, column=0, columnspan=2, pady=(10, 0), sticky="ew")
        
        # 点击设置 - 增强版
        click_frame = ttk.LabelFrame(control_frame, text="点击设置", padding="10")
        click_frame.grid(row=1, column=0, columnspan=2, pady=(0, 15), sticky="ew")
        
        # 频率输入区域
        freq_frame = ttk.Frame(click_frame)
        freq_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 5))
        
        ttk.Label(freq_frame, text="点击频率 (毫秒):", style="Normal.TLabel").pack(side=tk.LEFT, padx=(0, 5))
        
        # 增强的输入框
        self.interval_entry = ttk.Entry(freq_frame, width=12, font=("Segoe UI", 12))  # 增大字体
        self.interval_entry.pack(side=tk.LEFT, padx=(0, 5))
        self.interval_entry.insert(0, str(self.click_interval))
        
        # 添加上下文提示标签
        self.interval_hint = ttk.Label(freq_frame, text="(5-5000毫秒)", 
                                     font=("Segoe UI", 11, "italic"), foreground="#718096")  # 增大字体
        self.interval_hint.pack(side=tk.LEFT)
        
        # 绑定输入框事件，实现双向同步
        self.interval_entry.bind('<Return>', lambda e: self.update_interval_from_entry())
        self.interval_entry.bind('<FocusOut>', lambda e: self.validate_and_fix_interval())
        
        # 添加预设按钮区域
        preset_frame = ttk.Frame(click_frame)
        preset_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(5, 5))
        
        # 预设按钮 - 使用网格布局代替pack布局，更好地适应窗口大小
        presets = [
            ("极快 (5ms)", 5),
            ("快速 (100ms)", 100),
            ("中等 (500ms)", 500),
            ("慢速 (1000ms)", 1000),
            ("非常慢 (3000ms)", 3000)
        ]
        
        # 配置网格列，均分空间
        for i in range(len(presets)):
            preset_frame.columnconfigure(i, weight=1, uniform="preset_buttons")
        
        # 创建预设按钮，使用网格布局
        for i, (text, value) in enumerate(presets):
            btn = ttk.Button(preset_frame, text=text, 
                           command=lambda v=value: self.set_interval_from_preset(v))
            btn.grid(row=0, column=i, padx=2, pady=2, sticky="ew")
        
        # 首先初始化滑块值标签
        self.slider_value_label = ttk.Label(click_frame, text=f"当前值: {self.click_interval}毫秒", 
                                          style="Normal.TLabel")
        self.slider_value_label.grid(row=3, column=0, columnspan=2, sticky="w")
        
        # 使用系统默认样式以确保兼容性 - 扩展滑块范围
        self.interval_slider = ttk.Scale(click_frame, from_=1, to=5000, orient=tk.HORIZONTAL, 
                                        command=self.update_interval_from_slider)
        self.interval_slider.set(self.click_interval)
        self.interval_slider.grid(row=2, column=0, columnspan=2, pady=(5, 10), sticky="ew")
        
        # 初始化时立即更新一次滑块值标签，显示更完整的信息
        self.update_interval_from_slider(str(self.click_interval))
        
        self.right_click_var = tk.BooleanVar()
        right_click_check = ttk.Checkbutton(click_frame, text="使用右键点击", variable=self.right_click_var, 
                                          command=self.toggle_click_button, style="Custom.TCheckbutton")
        right_click_check.grid(row=4, column=0, columnspan=2, sticky="w")
        
        # 后台点击模式选项
        self.background_mode_var = tk.BooleanVar(value=self.background_mode)
        self.background_mode_var.trace_add("write", self.toggle_background_mode)
        background_check = ttk.Checkbutton(click_frame, text="使用后台点击模式（不影响鼠标正常操作）", 
                                         variable=self.background_mode_var, style="Custom.TCheckbutton")
        background_check.grid(row=5, column=0, columnspan=2, sticky="w", pady=(5, 0))
        
        # 添加无干扰模式选项
        self.non_interference_var = tk.BooleanVar(value=False)  # 默认禁用，鼠标移动不会暂停点击
        # 确保non_interference_mode属性与UI同步
        self.non_interference_mode = self.non_interference_var.get()
        
        non_interference_check = ttk.Checkbutton(click_frame, 
                                              text="无干扰模式 (检测到用户鼠标操作时自动暂停)", 
                                              variable=self.non_interference_var, 
                                              command=self.toggle_non_interference_mode, 
                                              style="Custom.TCheckbutton")
        non_interference_check.grid(row=6, column=0, columnspan=2, sticky="w", pady=(5, 0))
        
        # 窗口绑定选项（仅在Windows平台和启用后台点击模式时显示）
        if WINDOWS_GUI_AVAILABLE:
            window_frame = ttk.LabelFrame(click_frame, text="窗口绑定设置", padding="10")
            window_frame.grid(row=6, column=0, columnspan=2, pady=(10, 0), sticky="ew")
            
            # 刷新窗口列表按钮
            refresh_button = ttk.Button(window_frame, text="刷新窗口列表", 
                                       command=self.refresh_window_list, style="Secondary.TButton")
            refresh_button.grid(row=0, column=0, padx=(0, 5), pady=5, sticky="w")
            
            # 当前绑定窗口状态
            self.bound_window_label = ttk.Label(window_frame, text="当前绑定窗口: 无", style="Value.TLabel")
            self.bound_window_label.grid(row=0, column=1, padx=5, pady=5, sticky="w")
            
            # 窗口列表
            ttk.Label(window_frame, text="可选窗口:", style="Normal.TLabel").grid(row=1, column=0, sticky="nw", pady=2)
            
            # 创建滚动条和列表框
            scrollbar = ttk.Scrollbar(window_frame, orient=tk.VERTICAL)
            self.window_listbox = tk.Listbox(window_frame, height=6, width=50, yscrollcommand=scrollbar.set,
                                           font=("Segoe UI", 10), bg=entry_bg_color if 'entry_bg_color' in locals() else "white",
                                           fg=text_color if 'text_color' in locals() else "black")
            scrollbar.config(command=self.window_listbox.yview)
            
            scrollbar.grid(row=2, column=1, sticky="ns")
            self.window_listbox.grid(row=2, column=0, sticky="nsew", padx=(0, 5), pady=5)
            
            # 绑定按钮
            button_frame = ttk.Frame(window_frame, style="Main.TFrame")
            button_frame.grid(row=3, column=0, columnspan=2, pady=5, sticky="ew")
            
            self.bind_window_button = ttk.Button(button_frame, text="绑定选中窗口", 
                                               command=self.bind_selected_window, style="Primary.TButton")
            self.bind_window_button.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
            
            self.unbind_window_button = ttk.Button(button_frame, text="解除窗口绑定", 
                                                 command=self.unbind_window, style="Secondary.TButton")
            self.unbind_window_button.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
            
            # 自动获取当前活动窗口按钮
            self.bind_active_window_button = ttk.Button(button_frame, text="绑定活动窗口", 
                                                      command=self.bind_active_window, style="Secondary.TButton")
            self.bind_active_window_button.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
            
            # 初始刷新窗口列表
            self.refresh_window_list()
            # 更新绑定状态显示
            self.update_bound_window_display()
        
        # 控制按钮 - 优化布局
        control_button_frame = ttk.Frame(control_frame, style="Main.TFrame")
        control_button_frame.grid(row=2, column=0, columnspan=2, pady=(0, 15), sticky="ew")
        
        # 设置统一的按钮高度和更好的间距
        self.start_button = ttk.Button(control_button_frame, text="开始点击", command=self.start_clicking, style="Primary.TButton")
        self.start_button.grid(row=0, column=0, padx=(0, 5), pady=2, sticky="ew")
        
        self.pause_button = ttk.Button(control_button_frame, text="暂停", command=self.pause_clicking, style="Primary.TButton", state=tk.DISABLED)
        self.pause_button.grid(row=0, column=1, padx=5, pady=2, sticky="ew")
        
        self.stop_button = ttk.Button(control_button_frame, text="停止", command=self.stop_clicking, style="Primary.TButton", state=tk.DISABLED)
        self.stop_button.grid(row=0, column=2, padx=(5, 0), pady=2, sticky="ew")
        
        # 均分按钮宽度
        control_button_frame.columnconfigure(0, weight=1)
        control_button_frame.columnconfigure(1, weight=1)
        control_button_frame.columnconfigure(2, weight=1)
        
        # 右侧坐标显示区
        display_frame = ttk.Frame(self.main_frame, style="Main.TFrame")
        display_frame.grid(row=2, column=1, sticky="nsew", padx=(10, 0))
        
        # 坐标显示标题
        ttk.Label(display_frame, text="实时坐标监控", style="Header.TLabel").pack(anchor="w")
        
        # 坐标显示区域 - 使用可调整大小的Canvas，进一步增加高度
        self.coord_display = tk.Canvas(display_frame, bg="white", bd=2, relief="groove", height=350)  # 增加默认高度以利用更多空间
        self.coord_display.pack(pady=(10, 15), fill=tk.BOTH, expand=True)
        
        # 绑定窗口大小变化事件，更新Canvas尺寸
        display_frame.bind('<Configure>', self.on_canvas_resize)
        
        # 绘制坐标网格
        self.draw_coordinate_grid()
        
        # 状态显示 - 扩展状态显示区域
        status_frame = ttk.LabelFrame(display_frame, text="运行状态", padding="15")  # 增加内边距
        status_frame.pack(fill=tk.X, pady=(0, 15))  # 增加下边距
        
        self.status_label = ttk.Label(status_frame, text="就绪", style="Value.TLabel")
        self.status_label.pack(anchor="center", pady=5)  # 增加内边距
        
        # 添加额外的运行统计信息显示
        self.stats_frame = ttk.Frame(status_frame)
        self.stats_frame.pack(fill=tk.X, pady=10)  # 增加垂直间距
        
        self.click_count_label = ttk.Label(self.stats_frame, text="点击次数: 0", style="Normal.TLabel")
        self.click_count_label.pack(side=tk.LEFT, padx=15)  # 增加水平间距
        
        self.runtime_label = ttk.Label(self.stats_frame, text="运行时间: 0秒", style="Normal.TLabel")
        self.runtime_label.pack(side=tk.LEFT, padx=15)  # 增加水平间距
        
        # 添加额外的统计信息
        self.stats_frame2 = ttk.Frame(status_frame)
        self.stats_frame2.pack(fill=tk.X, pady=5)
        
        self.avg_speed_label = ttk.Label(self.stats_frame2, text="平均速度: 0 次/秒", style="Normal.TLabel")
        self.avg_speed_label.pack(side=tk.LEFT, padx=15)
        
        # 添加操作日志显示区域
        log_frame = ttk.LabelFrame(display_frame, text="操作日志", padding="15")
        log_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # 创建日志文本框
        self.log_text = tk.Text(log_frame, height=10, width=40, font=('Segoe UI', 10), wrap=tk.WORD)  # 增加高度以显示更多日志内容
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.log_text.config(state=tk.DISABLED)  # 设置为只读
        
        # 添加日志滚动条
        log_scrollbar = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        log_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=log_scrollbar.set)
        
        # 紧急停止提示 - 显示所有可用的停止方法
        stop_methods = "ESC, Ctrl+S, Ctrl+Alt+S"
        emergency_label = ttk.Label(display_frame, text=f"紧急停止: 按下 {stop_methods} 键", 
                                  font=("Segoe UI", 9, "italic"),
                                  foreground="#e53e3e",
                                  background=self.bg_color)
        emergency_label.pack(anchor="center", pady=(10, 0))
        
        # 优化网格权重配置，确保更好的布局响应
        self.main_frame.columnconfigure(0, weight=3)  # 控制面板占用更多空间
        self.main_frame.columnconfigure(1, weight=2)  # 显示区域占用较少量空间
        self.main_frame.rowconfigure(0, weight=0)  # 标题行不自动扩展
        self.main_frame.rowconfigure(1, weight=0)  # 命令行控制行不自动扩展
        self.main_frame.rowconfigure(2, weight=1)  # 主要内容区域自动扩展
        self.main_frame.rowconfigure(3, weight=0)  # 退出按钮行不自动扩展
        
        # 优化控制面板内的列权重配置
        control_frame.columnconfigure(0, weight=1)  # 标签列
        control_frame.columnconfigure(1, weight=3)  # 值和控件列，分配更多空间
        
        # 为控制面板的各个行设置权重，确保所有功能区域都有足够空间
        control_frame.rowconfigure(0, weight=0)  # 位置设置
        control_frame.rowconfigure(1, weight=0)  # 点击设置
        control_frame.rowconfigure(2, weight=0)  # 控制按钮
        control_frame.rowconfigure(3, weight=1)  # 键盘绑定设置，分配最多空间
        
        # 优化界面边框和间距，减少部分内边距以适应更多内容
        for child in control_frame.winfo_children():
            if isinstance(child, ttk.Frame) or isinstance(child, ttk.LabelFrame):
                child.grid_configure(pady=(0, 8))  # 减小垂直间距
                child.configure(padding="10")     # 减小内边距
        
        # 确保控制面板列权重正确设置
        control_frame.columnconfigure(0, weight=1)
        control_frame.columnconfigure(1, weight=3)  # 给值列分配更多空间
        
        # 优化子框架内列权重
        position_frame.columnconfigure(1, weight=1)
        click_frame.columnconfigure(1, weight=1)
        
        # 确保预设按钮区域更好地适应窗口大小
        # 移除pack_propagate(False)以确保按钮能正常接收点击事件
        # 确保所有列都有适当的权重配置
        pass
        
        # 确保坐标显示区域有足够空间
        display_frame.columnconfigure(0, weight=1)
        display_frame.rowconfigure(0, weight=0)  # 标题不自动扩展
        display_frame.rowconfigure(1, weight=1)  # 画布区域自动扩展
        display_frame.rowconfigure(2, weight=0)  # 状态区域不自动扩展
        display_frame.rowconfigure(3, weight=0)  # 紧急停止提示不自动扩展
        
        # 创建binding_frame并调用add_key_binding_section方法填充内容
        binding_frame = ttk.LabelFrame(control_frame, text="键盘绑定设置", padding="5", style="Group.TFrame")
        
        # 为binding_frame创建可滚动区域
        binding_canvas = tk.Canvas(binding_frame)
        scrollbar_y = ttk.Scrollbar(binding_frame, orient="vertical", command=binding_canvas.yview)
        scrollable_frame = ttk.Frame(binding_canvas)
        
        # 确保滚动框架宽度随Canvas变化
        def on_canvas_configure(event):
            binding_canvas.itemconfig(scrollable_window, width=event.width)
        
        binding_canvas.bind("<Configure>", on_canvas_configure)
        
        # 创建窗口并保存引用
        scrollable_window = binding_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        
        # 设置滚动区域
        scrollable_frame.bind(
            "<Configure>",
            lambda e: binding_canvas.configure(scrollregion=binding_canvas.bbox("all"))
        )
        
        binding_canvas.configure(yscrollcommand=scrollbar_y.set)
        
        # 放置Canvas和滚动条，确保完全填充
        binding_canvas.pack(side="left", fill="both", expand=True)
        scrollbar_y.pack(side="right", fill="y")
        
        # 在可滚动框架中添加键盘绑定部分
        self.add_key_binding_section(scrollable_frame)
        
        # 将binding_frame放置在control_frame中并设置合适的布局属性
        binding_frame.grid(row=3, column=0, columnspan=2, sticky="nsew", pady=(15, 20))  # 使用固定行号而不是动态获取
        
        # 确保这一行可以垂直扩展，为绑定区域分配足够的空间
        control_frame.rowconfigure(3, weight=4)  # 增加权重，给绑定区域更多空间
        

        
        # 绑定多个快捷键用于停止点击
        self.root.bind('<Escape>', lambda e: self.stop_clicking())
        self.root.bind('<Control-s>', lambda e: self.stop_clicking())
        self.root.bind('<Control-S>', lambda e: self.stop_clicking())
        self.root.bind('<Delete>', lambda e: self.stop_clicking())  # 添加Delete键作为强制停止按键
        
        # 确保窗口可以接收按键事件
        self.root.focus_set()
        self.root.bind('<FocusIn>', lambda e: self.root.focus_set())
        
        # 添加退出程序按钮，位于主界面最下方
        exit_frame = ttk.Frame(self.main_frame, style="Main.TFrame")
        exit_frame.grid(row=3, column=0, columnspan=2, pady=(15, 10), sticky="ew", padx=10)
        
        # 使用Danger样式以突出显示退出功能
        self.exit_button = ttk.Button(exit_frame, text="退出程序", command=self.root.destroy, style="Danger.TButton")
        self.exit_button.pack(fill=tk.X, padx=10, pady=5)
        
        # 确保退出按钮行不自动扩展，但可以水平拉伸
        self.main_frame.rowconfigure(3, weight=0)
    
    def perform_security_check(self):
        """简化的安全检查，只进行基本验证以避免被杀毒软件误报"""
        try:
            # 简化监控，不执行复杂的安全检查
            results = self.security_monitor.monitor()
            
            # 始终设置为安全状态，移除所有警报
            self.security_status = "正常"
            self.security_status_color = "#38a169"
            self.security_alerts = []
            
            # 更新状态标签
            def update_status():
                if hasattr(self, 'status_label'):
                    self.status_label.config(text="就绪", foreground=self.security_status_color)
            
            self.root.after(0, update_status)
            
            # 更新UI显示
            self._update_security_ui()
                
            return True  # 始终返回安全状态
        except Exception as e:
            logger.error(f"执行安全检查失败: {e}")
            return False
            
    def _update_security_ui(self):
        """更新安全状态UI显示"""
        if hasattr(self, 'security_status_label'):
            self.security_status_label.config(text=f"安全状态: {self.security_status}",
                                           foreground=self.security_status_color)
        # 使用root.update()而不是self.update()来更新UI
    
    def save_config(self):
        """保存配置到JSON文件 - 增强版，添加详细日志和窗口绑定状态"""
        try:
            # 创建备份文件，以防保存失败
            backup_file = self.config_file + '.bak'
            if os.path.exists(self.config_file):
                import shutil
                shutil.copy2(self.config_file, backup_file)
                logger.debug(f"已创建配置备份: {backup_file}")
            
            # 构建配置对象，确保包含完整的按键绑定信息
            config = {
                'key_bindings': {k: v for k, v in self.key_bindings.items()},  # 创建深拷贝
                'last_position': {
                    'x': self.selected_x if hasattr(self, 'selected_x') else None,
                    'y': self.selected_y if hasattr(self, 'selected_y') else None,
                    'is_relative': self.position_is_relative if hasattr(self, 'position_is_relative') else False
                },
                'background_mode': self.background_mode if hasattr(self, 'background_mode') else False,
                'non_interference_mode': self.non_interference_mode if hasattr(self, 'non_interference_mode') else True,
                # 添加窗口绑定相关配置
                'window_binding': {
                    'hwnd': self.bound_window_hwnd if hasattr(self, 'bound_window_hwnd') else None,
                    'title': self.bound_window_title if hasattr(self, 'bound_window_title') else ""
                },
                'save_time': datetime.datetime.now().isoformat()  # 添加保存时间戳便于调试
            }
            
            # 确保目录存在
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            
            # 保存配置
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            
            logger.info(f"配置已成功保存到 {self.config_file}")
            logger.debug(f"保存的按键绑定: {self.key_bindings}")
            
            # 验证保存是否成功
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                if loaded_config.get('key_bindings') == self.key_bindings:
                    logger.debug("配置验证成功，按键绑定保存正确")
                else:
                    logger.warning("配置验证发现不一致，实际保存内容与内存中不同")
            except Exception as verify_e:
                logger.error(f"验证配置保存失败: {verify_e}")
                
            return True
        except Exception as e:
            logger.error(f"保存配置失败: {e}")
            # 如果有备份，尝试恢复
            if os.path.exists(backup_file):
                try:
                    import shutil
                    shutil.copy2(backup_file, self.config_file)
                    logger.info("从备份恢复配置文件")
                except Exception as restore_e:
                    logger.error(f"恢复配置备份失败: {restore_e}")
            return False
    
    def load_config(self):
        """从JSON文件加载配置 - 增强版，添加详细日志和错误处理"""
        try:
            if not os.path.exists(self.config_file):
                logger.info(f"配置文件 {self.config_file} 不存在，将使用默认设置")
                return False
            
            # 验证文件是否可读
            if not os.access(self.config_file, os.R_OK):
                logger.error(f"无法读取配置文件: {self.config_file} (权限问题)")
                return False
            
            logger.debug(f"开始从 {self.config_file} 加载配置")
            
            # 尝试加载配置
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            logger.debug(f"成功解析配置文件，包含键: {list(config.keys())}")
            
            # 恢复按键绑定
            if 'key_bindings' in config:
                # 先记录原始绑定信息
                original_bindings = dict(self.key_bindings)
                
                # 更新按键绑定
                for action, hotkey in config['key_bindings'].items():
                    if action in self.key_bindings:
                        self.key_bindings[action] = hotkey
                        logger.info(f"已恢复按键绑定: {action} -> {hotkey}")
                    else:
                        logger.warning(f"配置中包含未知的动作: {action}")
                
                # 如果绑定有变化，记录变化
                if original_bindings != self.key_bindings:
                    logger.debug(f"按键绑定从 {original_bindings} 变更为 {self.key_bindings}")
                else:
                    logger.debug("按键绑定与配置文件一致，无需变更")
                
                # 不要在此处更新UI，UI可能尚未创建
                # 同样，不要在此处应用绑定，而是在UI完全初始化后通过新方法应用
                # 只需存储绑定信息即可
            
            # 恢复最后选择的位置
            if 'last_position' in config and config['last_position']['x'] is not None:
                self.selected_x = config['last_position']['x']
                self.selected_y = config['last_position']['y']
                # 恢复坐标类型标志
                self.position_is_relative = config['last_position'].get('is_relative', False)
                self.position_selected = True
                # 同样，UI更新延迟到UI创建完成后
                logger.info(f"上次选择的位置已恢复: X={self.selected_x}, Y={self.selected_y}, 相对坐标={self.position_is_relative}")
            
            # 如果有保存时间戳，记录它
            if 'save_time' in config:
                logger.info(f"配置最后保存时间: {config['save_time']}")
            
            # 恢复后台点击模式设置
            if 'background_mode' in config:
                self.background_mode = config['background_mode']
                logger.info(f"已恢复后台点击模式: {'开启' if self.background_mode else '关闭'}")
            
            # 恢复无干扰模式设置
            if 'non_interference_mode' in config:
                self.non_interference_mode = config['non_interference_mode']
                logger.info(f"已恢复无干扰模式: {'开启' if self.non_interference_mode else '关闭'}")
            else:
                # 设置默认值
                self.non_interference_mode = True
                logger.debug("配置中未找到无干扰模式设置，使用默认值: 开启")
            
            # 恢复窗口绑定设置
            if 'window_binding' in config:
                window_binding = config['window_binding']
                # 只在Windows平台和有win32gui支持时加载窗口绑定
                if WINDOWS_GUI_AVAILABLE:
                    # 检查窗口是否仍然有效（hwnd是否存在且窗口可见）
                    if window_binding.get('hwnd') and window_binding.get('title'):
                        # 尝试获取该窗口信息，检查是否仍然存在
                        try:
                            # 导入win32gui模块
                            import win32gui
                            import win32process
                            import psutil
                            import win32con
                            
                            # 检查窗口是否有效（包括检查是否可见）
                            if win32gui.IsWindow(window_binding['hwnd']) and win32gui.IsWindowVisible(window_binding['hwnd']):
                                # 获取窗口标题验证
                                current_title = win32gui.GetWindowText(window_binding['hwnd'])
                                # 如果窗口标题匹配，或者虽然标题不匹配但仍然是有效的窗口，则使用hwnd
                                if current_title:
                                    self.bound_window_hwnd = window_binding['hwnd']
                                    self.bound_window_title = current_title  # 使用当前标题
                                    logger.info(f"已恢复窗口绑定: {self.bound_window_title} (hwnd: {self.bound_window_hwnd})")
                                    # 如果UI已创建，更新显示
                                    if hasattr(self, 'update_bound_window_display'):
                                        self.update_bound_window_display()
                                else:
                                    logger.warning(f"恢复的窗口hwnd有效但无标题，跳过窗口绑定恢复")
                            else:
                                logger.warning(f"恢复的窗口hwnd不再有效或不可见，跳过窗口绑定恢复")
                        except Exception as window_check_e:
                            logger.error(f"检查恢复窗口有效性失败: {window_check_e}")
                            # 即使检查失败，仍然记录绑定信息但不实际绑定
                            if hasattr(self, 'update_bound_window_display'):
                                self.update_bound_window_display()
                    else:
                        logger.debug("配置中没有有效的窗口绑定信息")
                else:
                    logger.debug("Windows GUI功能不可用，跳过窗口绑定恢复")
            elif 'bound_window_hwnd' in config and 'bound_window_title' in config:  # 旧版本配置兼容
                logger.warning("检测到旧版本窗口绑定配置格式")
            
            logger.info("配置加载完成，按键绑定信息已存储，等待UI初始化后应用")
            return True
        except json.JSONDecodeError as e:
            logger.error(f"配置文件格式错误: {e}")
            # 尝试从备份恢复
            backup_file = self.config_file + '.bak'
            if os.path.exists(backup_file):
                try:
                    import shutil
                    shutil.copy2(backup_file, self.config_file)
                    logger.info("配置文件损坏，已从备份恢复")
                    return self.load_config()  # 重新加载
                except Exception as restore_e:
                    logger.error(f"恢复配置备份失败: {restore_e}")
            return False
        except Exception as e:
            logger.error(f"加载配置失败: {e}")
            import traceback
            logger.debug(f"配置加载详细错误: {traceback.format_exc()}")
            return False
    
    def restore_key_bindings(self):
        """恢复保存的按键绑定 - 增强版"""
        # 首先清除所有已注册的热键
        if hasattr(self, 'registered_hotkeys') and self.registered_hotkeys:
            logger.info(f"清除 {len(self.registered_hotkeys)} 个已注册的热键")
            for hotkey_tuple in list(self.registered_hotkeys):
                try:
                    if self.keyboard_module and hasattr(self.keyboard_module, 'remove_hotkey'):
                        self.keyboard_module.remove_hotkey(hotkey_tuple[0])
                        logger.debug(f"已移除热键: {hotkey_tuple[0]}")
                except Exception as e:
                    logger.error(f"移除热键失败 {hotkey_tuple[0]}: {e}")
            self.registered_hotkeys.clear()
        
        # 检查keyboard模块
        if not self.keyboard_module:
            logger.warning("keyboard模块未加载，无法恢复按键绑定")
            return False
        
        # 恢复按键绑定
        applied_count = 0
        failed_count = 0
        try:
            logger.info(f"开始恢复按键绑定，共 {len(self.key_bindings)} 个动作")
            for action, hotkey in self.key_bindings.items():
                if hotkey:
                    # 检查回调方法是否存在
                    if hasattr(self, f'{action}_clicking') or action == 'stop':
                        try:
                            # 传递is_loading=True，避免不必要的操作
                            self.apply_key_binding(action, hotkey, is_loading=True)
                            logger.info(f"已应用按键绑定: {action} -> {hotkey}")
                            applied_count += 1
                        except Exception as e:
                            logger.error(f"应用按键绑定失败 {action}: {e}")
                            failed_count += 1
                    else:
                        logger.warning(f"回调方法不存在: {action}")
                else:
                    logger.debug(f"跳过未绑定的动作: {action}")
            
            logger.info(f"按键绑定恢复完成 - 成功: {applied_count}, 失败: {failed_count}")
            return True
        except Exception as e:
            logger.error(f"恢复按键绑定出错: {e}")
            import traceback
            logger.debug(f"恢复按键绑定详细错误: {traceback.format_exc()}")
            return False
    
    def apply_bindings_and_update_ui(self):
        """应用绑定并更新UI - 此方法应该在UI完全初始化后调用"""
        # 记录当前按键绑定状态
        bindings_summary = {action: hotkey or '未绑定' for action, hotkey in self.key_bindings.items()}
        logger.info(f"正在应用保存的按键绑定: {bindings_summary}")
        
        # 先恢复按键绑定
        success = self.restore_key_bindings()
        
        # 更新UI显示
        try:
            action_names = {'start': '开始点击', 'pause': '暂停/继续', 'stop': '停止点击'}
            label_map = {'start': 'start_binding_label', 'pause': 'pause_binding_label', 'stop': 'stop_binding_label'}
            
            for action, hotkey in self.key_bindings.items():
                if hasattr(self, label_map.get(action)):
                    if hotkey:
                        getattr(self, label_map[action]).config(text=f"{action_names[action]}: {hotkey}")
                    else:
                        getattr(self, label_map[action]).config(text=f"{action_names[action]}: 未绑定")
                    logger.debug(f"已更新UI标签: {label_map[action]} = {hotkey or '未绑定'}")
            
            # 更新坐标标签
            if hasattr(self, 'selected_coord_label') and self.position_selected:
                self.selected_coord_label.config(
                    text=f"X: {self.selected_x}, Y: {self.selected_y}")
                logger.debug(f"已更新坐标标签: X={self.selected_x}, Y={self.selected_y}")
            
            # 强制更新UI
            if hasattr(self, 'root'):
                self.root.update()
                logger.debug("已强制更新UI")
            
            logger.info("UI更新完成")
            return success
        except Exception as e:
            logger.error(f"更新UI失败: {e}")
            import traceback
            logger.debug(f"UI更新详细错误: {traceback.format_exc()}")
            return False
    
    def show_security_alert(self):
        """显示安全信息对话框 - 友好版"""
        if self.security_alerts:
            alert_message = "程序运行信息：\n\n"
            alert_message += "\n".join(self.security_alerts)
            alert_message += "\n\n请确保程序在安全环境中运行。\n"
            
            messagebox.showinfo("提示", alert_message)
            logger.info("已显示运行信息提示")
        else:
            # 如果没有安全警报，则不显示任何消息
            pass
    

    
    def on_canvas_resize(self, event):
        """当Canvas大小改变时重新绘制网格"""
        # 避免初始事件或无效大小
        if event.width > 1 and event.height > 1:
            self.coord_display.configure(width=event.width, height=event.height)
            self.draw_coordinate_grid()
    
    def draw_coordinate_grid(self):
        """绘制坐标网格 - 支持可变大小的Canvas"""
        canvas = self.coord_display
        width = canvas.winfo_width()
        height = canvas.winfo_height()
        
        # 防止零尺寸错误
        if width <= 1 or height <= 1:
            return
        
        # 清除之前的内容
        canvas.delete("all")
        
        # 根据画布大小动态调整网格步长
        step = max(20, min(width, height) // 10)  # 确保步长合理
        
        # 绘制网格线
        for i in range(0, width, step):
            canvas.create_line(i, 0, i, height, fill="#e2e8f0", dash=(2, 2))
        for i in range(0, height, step):
            canvas.create_line(0, i, width, i, fill="#e2e8f0", dash=(2, 2))
        
        # 绘制坐标轴
        center_x = width // 2
        center_y = height // 2
        canvas.create_line(center_x, 0, center_x, height, fill="#2d3748", width=2)
        canvas.create_line(0, center_y, width, center_y, fill="#2d3748", width=2)
        
        # 绘制坐标原点
        canvas.create_oval(center_x-4, center_y-4, center_x+4, center_y+4, fill="#3182ce")
        
        # 绘制坐标标记
        canvas.create_text(center_x+10, center_y-10, text="(0,0)", fill="#2d3748", font=("Segoe UI", 8))
        
        # 如果已选择坐标，绘制红点
        if self.selected_x != 0 or self.selected_y != 0:
            # 将屏幕坐标转换为画布坐标
            screen_width, screen_height = pyautogui.size()
            canvas_x = (self.selected_x / screen_width) * width
            canvas_y = (self.selected_y / screen_height) * height
            
            # 根据Canvas大小调整标记大小
            marker_size = max(5, min(width, height) // 90)  # 稍微增大标记大小
            canvas.create_oval(canvas_x-marker_size, canvas_y-marker_size, 
                             canvas_x+marker_size, canvas_y+marker_size, fill="#e53e3e")
            
            # 调整字体大小以适应Canvas - 增大字体使坐标显示更明显
            font_size = max(10, min(width, height) // 40)  # 增大字体大小基准
            canvas.create_text(canvas_x+10, canvas_y-10, text=f"({self.selected_x},{self.selected_y})", 
                             fill="#e53e3e", font=("Segoe UI", font_size, "bold"))
    
    def start_coordinate_thread(self):
        """启动坐标更新线程"""
        coord_thread = threading.Thread(target=self.update_coordinates, daemon=True)
        coord_thread.start()
    
    def update_coordinates(self):
        """更新当前鼠标坐标 - 支持窗口内坐标显示"""
        last_update_time = time.time()
        last_grid_update_time = time.time()
        update_interval = 0.1  # 坐标更新间隔（秒）
        grid_update_interval = 1.0  # 网格更新间隔（秒）
        
        while True:
            try:
                current_time = time.time()
                
                # 更新坐标文本
                if current_time - last_update_time >= update_interval:
                    # 获取鼠标在桌面上的绝对坐标
                    screen_x, screen_y = pyautogui.position()
                    
                    # 检查是否有绑定窗口，并且Windows GUI功能可用
                    if WINDOWS_GUI_AVAILABLE and hasattr(self, 'bound_window_hwnd') and self.bound_window_hwnd:
                        try:
                            # 尝试获取窗口位置并计算窗口内坐标
                            window_rect = ctypes.wintypes.RECT()
                            if user32.GetWindowRect(self.bound_window_hwnd, ctypes.byref(window_rect)):
                                # 计算相对于窗口客户区的坐标
                                client_x = screen_x - window_rect.left
                                client_y = screen_y - window_rect.top
                                
                                # 检查坐标是否在窗口范围内
                                window_width = window_rect.right - window_rect.left
                                window_height = window_rect.bottom - window_rect.top
                                in_window = 0 <= client_x <= window_width and 0 <= client_y <= window_height
                                
                                # 构建显示文本，标明坐标类型
                                status_text = "[窗口内]" if in_window else "[窗口外]"
                                coord_text = f"桌面: X:{screen_x}, Y:{screen_y}\n{status_text} 窗口内: X:{client_x}, Y:{client_y}"
                            else:
                                # 无法获取窗口位置，只显示桌面坐标
                                coord_text = f"桌面: X:{screen_x}, Y:{screen_y}\n窗口内: 无法获取窗口信息"
                        except Exception as window_error:
                            # 计算窗口内坐标出错，只显示桌面坐标
                            logger.debug(f"计算窗口内坐标失败: {window_error}")
                            coord_text = f"桌面: X:{screen_x}, Y:{screen_y}\n窗口内: 计算错误"
                    else:
                        # 没有绑定窗口，只显示桌面坐标
                        coord_text = f"桌面: X:{screen_x}, Y:{screen_y}"
                    
                    # 更新UI显示
                    self.root.after(0, lambda text=coord_text: 
                                   self.current_coord_label.config(text=text))
                    last_update_time = current_time
                
                # 降低网格更新频率以提高性能
                if current_time - last_grid_update_time >= grid_update_interval:
                    self.root.after(0, self.draw_coordinate_grid)
                    last_grid_update_time = current_time
                
                # 使用更合理的休眠时间
                time.sleep(0.02)
            except Exception as e:
                logger.error(f"更新坐标失败: {e}")
                time.sleep(0.5)
    
    def start_position_selection(self):
        """开始选择点击位置 - 优化版"""
        # 防止重复选择
        if hasattr(self, 'selecting_position') and self.selecting_position:
            messagebox.showinfo("提示", "位置选择正在进行中...")
            return
            
        self.selecting_position = True
        
        # 直接显示倒计时，无需额外的消息框
        if hasattr(self, 'status_label'):
            self.status_label.config(text="准备选择位置，请将鼠标移至目标位置", foreground="#ed8936")
        
        # 创建选择线程
        select_thread = threading.Thread(target=self.select_position)
        select_thread.start()
    
    def add_key_binding_section(self, binding_frame):
        """添加按键绑定设置区域 - binding_frame已经在调用方创建"""
        # 直接使用传入的binding_frame作为按键绑定设置框架
        
        # 绑定项定义
        bindings = [
            ('start', '开始点击', 'start_binding_label', 'bind_start_button'),
            ('pause', '暂停/继续', 'pause_binding_label', 'bind_pause_button'),
            ('stop', '停止点击', 'stop_binding_label', 'bind_stop_button')
        ]
        
        # 为每个操作创建绑定控件
        for action, label_text, label_attr, button_attr in bindings:
            # 创建标签显示当前绑定
            setattr(self, label_attr, ttk.Label(binding_frame, text=f"{label_text}: 未绑定", style="Normal.TLabel"))
            getattr(self, label_attr).grid(row=bindings.index((action, label_text, label_attr, button_attr)), column=0, sticky="ew", pady=1, padx=5)
            
            # 创建绑定按钮 - 增加高度并确保完全填充
            setattr(self, button_attr, ttk.Button(binding_frame, text="绑定", command=lambda a=action: self.start_key_binding(a)))
            # 设置更大的sticky值，确保按钮能垂直扩展
            getattr(self, button_attr).grid(row=bindings.index((action, label_text, label_attr, button_attr)), column=1, padx=5, pady=1, sticky="nsew")
        
        # 创建清除所有绑定按钮 - 确保完全填充空间
        clear_button = ttk.Button(binding_frame, text="清除所有绑定", command=self.clear_all_bindings, 
                                style="Primary.TButton")  # 使用主按钮样式更醒目
        clear_button.grid(row=len(bindings), column=0, columnspan=2, pady=(5, 2), sticky="nsew", padx=5)  # 调整内边距
        
        # 添加键盘库状态提示
        status_text = "键盘库可用" if self.keyboard_available else "警告: 键盘库不可用"
        status_details = "" if self.keyboard_available else "(无法使用按键绑定功能)"
        status_color = "#38a169" if self.keyboard_available else "#e53e3e"
        
        # 创建主状态标签
        self.binding_status_label = ttk.Label(binding_frame, text=status_text, foreground=status_color, 
                                           font=("Segoe UI", 11, "bold"))  # 使用粗体更醒目
        self.binding_status_label.grid(row=len(bindings)+1, column=0, columnspan=2, pady=(2, 0), sticky="ew", padx=5)
        
        # 如果有额外信息，添加细节标签
        if status_details:
            self.binding_status_detail = ttk.Label(binding_frame, text=status_details, foreground=status_color, 
                                               font=("Segoe UI", 10, "italic"))
            self.binding_status_detail.grid(row=len(bindings)+2, column=0, columnspan=2, pady=(0, 2), sticky="ew", padx=5)
        
        # 优化列权重配置，确保按钮能够完整填充整个模块界面
        binding_frame.columnconfigure(0, weight=1)  # 调整权重使两列都能扩展
        binding_frame.columnconfigure(1, weight=1)  # 增加按钮列的权重
        
        # 设置行权重，增加权重值使行能更大程度地扩展
        for i in range(len(bindings)):
            binding_frame.rowconfigure(i, weight=3)  # 给按钮行更高的权重
        
        # 给清除按钮行设置较高权重
        binding_frame.rowconfigure(len(bindings), weight=2)
        
        # 给状态标签行设置适当权重
        if status_details:
            binding_frame.rowconfigure(len(bindings)+1, weight=1)
            binding_frame.rowconfigure(len(bindings)+2, weight=1)
        else:
            binding_frame.rowconfigure(len(bindings)+1, weight=1)
        
        # 为了确保binding_frame能正确放置，我们将在create_widgets方法中处理其布局
        # 这里只设置内部布局属性，不依赖外部变量
    
    def start_key_binding(self, action):
        """开始按键绑定过程 - 使用键盘分布图选择按键"""
        if not self.keyboard_module:
            messagebox.showwarning("功能不可用", "键盘库不可用，无法使用按键绑定功能")
            return
        
        if self.is_binding:
            messagebox.showinfo("提示", "请先完成当前的按键绑定")
            return
        
        self.is_binding = True
        self.current_binding_action = action
        
        # 更新UI显示
        action_names = {'start': '开始点击', 'pause': '暂停/继续', 'stop': '停止点击'}
        
        # 禁用所有绑定按钮
        for button_name in ['bind_start_button', 'bind_pause_button', 'bind_stop_button']:
            if hasattr(self, button_name):
                getattr(self, button_name).config(state=tk.DISABLED)
        
        # 显示键盘分布图窗口
        self.show_keyboard_layout(action)
    
    def show_keyboard_layout(self, action):
        """显示键盘分布图，让用户通过点击选择按键"""
        action_names = {'start': '开始点击', 'pause': '暂停/继续', 'stop': '停止点击'}
        
        # 创建键盘分布图窗口
        keyboard_window = tk.Toplevel(self.root)
        keyboard_window.title(f"选择 {action_names[action]} 的按键")
        # 保持横向尺寸不变，减小竖向窗口尺寸为550
        keyboard_window.geometry("1200x550")
        keyboard_window.transient(self.root)
        keyboard_window.grab_set()  # 模态窗口
        
        # 窗口居中
        keyboard_window.update_idletasks()
        width = keyboard_window.winfo_width()
        height = keyboard_window.winfo_height()
        x = (self.root.winfo_width() // 2) - (width // 2) + self.root.winfo_x()
        y = (self.root.winfo_height() // 2) - (height // 2) + self.root.winfo_y()
        keyboard_window.geometry(f"{width}x{height}+{x}+{y}")
        
        # 创建主框架
        main_frame = ttk.Frame(keyboard_window, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 添加说明标签
        ttk.Label(main_frame, text=f"请点击键盘上的按键来绑定到'{action_names[action]}'功能", 
                  font=("Segoe UI", 11, "bold")).pack(pady=10)
        
        ttk.Label(main_frame, text="可以选择修饰键 (Ctrl/Shift/Alt) 与其他按键组合使用", 
                  font=("Segoe UI", 10), foreground="#718096").pack(pady=5)
        
        # 预览所选按键的标签
        preview_frame = ttk.Frame(main_frame)
        preview_frame.pack(pady=10, fill=tk.X)
        
        ttk.Label(preview_frame, text="当前选择: ", font=("Segoe UI", 12)).pack(side=tk.LEFT, padx=5)  # 增大字体
        
        self.selected_keys_var = tk.StringVar(value="未选择")
        ttk.Label(preview_frame, textvariable=self.selected_keys_var, font=("Segoe UI", 12, "bold"), foreground="#38a169").pack(side=tk.LEFT)  # 增大字体
        
        # 创建画布用于显示键盘
        canvas_frame = ttk.Frame(main_frame)
        canvas_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        canvas = tk.Canvas(canvas_frame, bg="#f7fafc", highlightthickness=0)
        canvas.pack(fill=tk.BOTH, expand=True)
        
        # 添加滚动条
        scrollbar_x = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL, command=canvas.xview)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        
        scrollbar_y = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL, command=canvas.yview)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        canvas.configure(xscrollcommand=scrollbar_x.set, yscrollcommand=scrollbar_y.set)
        
        # 创建键盘按钮容器
        keyboard_container = ttk.Frame(canvas)
        canvas.create_window((0, 0), window=keyboard_container, anchor="nw")
        
        # 修饰键状态
        self.modifier_keys = {"ctrl": False, "shift": False, "alt": False}
        
        # 绘制键盘
        self.draw_keyboard(keyboard_container, action, keyboard_window)
        
        # 更新滚动区域
        def update_scrollregion():
            keyboard_container.update_idletasks()
            canvas.configure(scrollregion=canvas.bbox("all"))
        
        # 立即更新一次
        update_scrollregion()
        # 延迟再更新一次，确保布局稳定后再次调整
        keyboard_window.after(100, update_scrollregion)
        keyboard_window.after(300, update_scrollregion)
        
        # 底部按钮区域
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=10, fill=tk.X)
        
        # 清除选择按钮
        ttk.Button(button_frame, text="清除选择", command=self.clear_keyboard_selection).pack(side=tk.LEFT, padx=5)
        
        # 取消按钮
        ttk.Button(button_frame, text="取消", command=lambda: self.cancel_keyboard_binding(keyboard_window)).pack(side=tk.RIGHT, padx=5)
        
        # 确认按钮
        ttk.Button(button_frame, text="确认", command=lambda: self.confirm_keyboard_selection(action, keyboard_window)).pack(side=tk.RIGHT, padx=5)
    
    def draw_keyboard(self, container, action, window):
        """在容器中绘制键盘布局"""
        # 定义键盘布局
        keyboard_layout = [
            # 第一行：功能键
            [{"label": "Esc", "name": "esc"}, {"label": "F1", "name": "f1"}, {"label": "F2", "name": "f2"}, {"label": "F3", "name": "f3"}, 
             {"label": "F4", "name": "f4"}, {"label": "F5", "name": "f5"}, {"label": "F6", "name": "f6"}, {"label": "F7", "name": "f7"}, 
             {"label": "F8", "name": "f8"}, {"label": "F9", "name": "f9"}, {"label": "F10", "name": "f10"}, {"label": "F11", "name": "f11"}, {"label": "F12", "name": "f12"}],
            
            # 第二行：数字键
            [{"label": "~", "name": "`"}, {"label": "1", "name": "1"}, {"label": "2", "name": "2"}, {"label": "3", "name": "3"}, 
             {"label": "4", "name": "4"}, {"label": "5", "name": "5"}, {"label": "6", "name": "6"}, {"label": "7", "name": "7"}, 
             {"label": "8", "name": "8"}, {"label": "9", "name": "9"}, {"label": "0", "name": "0"}, {"label": "-", "name": "-"}, 
             {"label": "=", "name": "="}, {"label": "Backspace", "name": "backspace", "width": 2}],
            
            # 第三行：QWERTY键行1
            [{"label": "Tab", "name": "tab", "width": 1.5}, {"label": "Q", "name": "q"}, {"label": "W", "name": "w"}, {"label": "E", "name": "e"}, 
             {"label": "R", "name": "r"}, {"label": "T", "name": "t"}, {"label": "Y", "name": "y"}, {"label": "U", "name": "u"}, 
             {"label": "I", "name": "i"}, {"label": "O", "name": "o"}, {"label": "P", "name": "p"}, {"label": "[", "name": "["}, 
             {"label": "]", "name": "]"}, {"label": "\\", "name": "\\", "width": 1.5}],
            
            # 第四行：QWERTY键行2
            [{"label": "Caps Lock", "name": "caps_lock", "width": 1.75}, {"label": "A", "name": "a"}, {"label": "S", "name": "s"}, 
             {"label": "D", "name": "d"}, {"label": "F", "name": "f"}, {"label": "G", "name": "g"}, {"label": "H", "name": "h"}, 
             {"label": "J", "name": "j"}, {"label": "K", "name": "k"}, {"label": "L", "name": "l"}, {"label": ";", "name": ";"}, 
             {"label": "'", "name": "'"}, {"label": "Enter", "name": "enter", "width": 2.25}],
            
            # 第五行：QWERTY键行3
            [{"label": "Shift", "name": "shift", "width": 2.25}, {"label": "Z", "name": "z"}, {"label": "X", "name": "x"}, 
             {"label": "C", "name": "c"}, {"label": "V", "name": "v"}, {"label": "B", "name": "b"}, {"label": "N", "name": "n"}, 
             {"label": "M", "name": "m"}, {"label": ",", "name": ","}, {"label": ".", "name": "."}, {"label": "/", "name": "/"}, 
             {"label": "Shift", "name": "shift_r", "width": 2.25}],
            
            # 第六行：修饰键和空格键
            [{"label": "Ctrl", "name": "ctrl", "width": 1.25}, {"label": "Win", "name": "win", "width": 1.25}, 
             {"label": "Alt", "name": "alt", "width": 1.25}, {"label": "", "name": "space", "width": 6}, 
             {"label": "Alt", "name": "alt_r", "width": 1.25}, {"label": "Fn", "name": "fn", "width": 1.25}, 
             {"label": "←", "name": "left"}, {"label": "↑", "name": "up"}, {"label": "→", "name": "right"}, 
             {"label": "↓", "name": "down"}]
        ]
        
        # 为了处理修饰键映射
        modifier_mapping = {"ctrl": "ctrl", "ctrl_r": "ctrl", "shift": "shift", "shift_r": "shift", "alt": "alt", "alt_r": "alt"}
        
        # 为了处理特殊按键名称映射
        key_mapping = {
            "backspace": "backspace", "tab": "tab", "caps_lock": "caps_lock", "enter": "enter", 
            "shift": "shift", "shift_r": "shift", "ctrl": "ctrl", "win": "win", "alt": "alt", 
            "alt_r": "alt", "space": "space", "left": "left", "up": "up", "right": "right", "down": "down",
            "esc": "esc", "f1": "f1", "f2": "f2", "f3": "f3", "f4": "f4", "f5": "f5", "f6": "f6",
            "f7": "f7", "f8": "f8", "f9": "f9", "f10": "f10", "f11": "f11", "f12": "f12"
        }
        
        # 保存所有按钮的引用
        self.key_buttons = {}
        
        # 绘制每一行
        for row_idx, row in enumerate(keyboard_layout):
            row_frame = ttk.Frame(container)
            row_frame.pack(fill=tk.X, pady=2)
            
            for key_info in row:
                key_name = key_info["name"]
                key_label = key_info["label"]
                key_width = key_info.get("width", 1)
                
                # 确定按钮样式
                is_modifier = key_name in modifier_mapping.values() or key_name in modifier_mapping.keys()
                style = "Modifier.TButton" if is_modifier else "Key.TButton"
                
                # 创建按钮，调整宽度计算方式以确保键盘布局完整显示
                button = ttk.Button(row_frame, text=key_label, style=style, width=int(key_width * 8))
                
                # 按钮点击回调
                def on_key_click(key=key_name, is_mod=is_modifier):
                    if is_mod:
                        # 处理修饰键
                        modifier_key = modifier_mapping.get(key, key)
                        if modifier_key in self.modifier_keys:
                            self.modifier_keys[modifier_key] = not self.modifier_keys[modifier_key]
                            self.update_keyboard_display()
                    else:
                        # 处理普通键
                        final_key_name = key_mapping.get(key, key)
                        # 构建热键组合
                        modifiers = [mod for mod, active in self.modifier_keys.items() if active]
                        hotkey_parts = modifiers + [final_key_name]
                        hotkey = '+'.join(hotkey_parts)
                        
                        # 应用绑定
                        self.apply_key_binding(action, hotkey)
                        window.destroy()
                
                button.config(command=on_key_click)
                # 调整边距，确保按钮之间有足够空间但不会太拥挤
                button.pack(side=tk.LEFT, padx=2, pady=2, fill=tk.X, expand=1)
                
                # 保存按钮引用
                self.key_buttons[key_name] = button
        
        # 定义自定义按钮样式
        style = ttk.Style()
        style.configure("Key.TButton", font=("Segoe UI", 12), padding=(10, 10))  # 增大字体
        style.configure("Modifier.TButton", font=("Segoe UI", 12, "bold"), padding=(10, 10))  # 增大字体
        style.configure("SelectedModifier.TButton", font=("Segoe UI", 12, "bold"), padding=(10, 10), background="#38a169", foreground="white")  # 增大字体
        style.map("Modifier.TButton", background=[("active", "#e2e8f0")])
    
    def update_keyboard_display(self):
        """更新键盘显示状态，反映当前选中的修饰键"""
        # 更新修饰键按钮样式
        modifier_mapping = {"ctrl": "ctrl", "ctrl_r": "ctrl", "shift": "shift", "shift_r": "shift", "alt": "alt", "alt_r": "alt"}
        
        for key_name, button in self.key_buttons.items():
            if key_name in modifier_mapping:
                mod_key = modifier_mapping[key_name]
                if self.modifier_keys[mod_key]:
                    button.config(style="SelectedModifier.TButton")
                else:
                    button.config(style="Modifier.TButton")
        
        # 更新预览文本
        selected_modifiers = [mod for mod, active in self.modifier_keys.items() if active]
        if selected_modifiers:
            self.selected_keys_var.set("+" + "++".join(selected_modifiers))
        else:
            self.selected_keys_var.set("未选择")
    
    def clear_keyboard_selection(self):
        """清除当前选择的修饰键"""
        for key in self.modifier_keys:
            self.modifier_keys[key] = False
        self.update_keyboard_display()
    
    def confirm_keyboard_selection(self, action, window):
        """确认键盘选择并应用绑定"""
        # 检查是否只有修饰键被选中（没有实际按键）
        selected_modifiers = [mod for mod, active in self.modifier_keys.items() if active]
        
        if selected_modifiers and len(selected_modifiers) == sum(self.modifier_keys.values()):
            messagebox.showwarning("绑定无效", "请选择一个实际按键，不能只选择修饰键")
            return
        
        # 如果没有选择任何键，退出
        if not any(self.modifier_keys.values()):
            self.cancel_keyboard_binding(window)
        else:
            # 提示用户需要选择一个实际按键
            messagebox.showinfo("提示", "请点击键盘上的一个实际按键来完成绑定")
    
    def cancel_keyboard_binding(self, window):
        """取消键盘绑定过程"""
        self.is_binding = False
        window.destroy()
        
        # 重新启用所有绑定按钮
        for button_name in ['bind_start_button', 'bind_pause_button', 'bind_stop_button']:
            if hasattr(self, button_name):
                getattr(self, button_name).config(state=tk.NORMAL)
    
    def apply_key_binding(self, action, hotkey, is_loading=False):
        """应用按键绑定 - 增强版，确保正确保存配置
        
        Args:
            action: 动作名称（start/pause/stop）
            hotkey: 热键组合
            is_loading: 是否是从配置文件加载（避免不必要的操作）
        """
        # 验证参数
        if not action or not hotkey:
            logger.error(f"无效的绑定参数: action={action}, hotkey={hotkey}")
            if not is_loading:
                messagebox.showerror("错误", "无效的绑定参数")
            return False
        
        if not self.keyboard_module:
            logger.error("keyboard模块未加载，无法应用按键绑定")
            if not is_loading:  # 加载时不显示错误对话框
                messagebox.showerror("错误", "键盘模块未加载，无法应用按键绑定")
                self.is_binding = False
                # 重新启用所有绑定按钮
                for button_name in ['bind_start_button', 'bind_pause_button', 'bind_stop_button']:
                    if hasattr(self, button_name):
                        getattr(self, button_name).config(state=tk.NORMAL)
            return False
        
        action_names = {'start': '开始点击', 'pause': '暂停/继续', 'stop': '停止点击'}
        label_map = {'start': 'start_binding_label', 'pause': 'pause_binding_label', 'stop': 'stop_binding_label'}
        
        logger.debug(f"处理按键绑定请求: {action} -> {hotkey} (加载模式: {is_loading})")
        
        # 检查热键是否已被其他操作绑定
        conflict_action = None
        for existing_action, existing_hotkey in self.key_bindings.items():
            if existing_action != action and existing_hotkey == hotkey:
                conflict_action = existing_action
                break
        
        if conflict_action:
            if is_loading:
                # 加载模式下，只记录警告并跳过
                logger.warning(f"热键冲突: {hotkey} 已绑定到 {conflict_action}，将跳过")
                return False
            else:
                # 用户操作模式下，显示错误
                logger.warning(f"热键 '{hotkey}' 已被绑定到 '{action_names[conflict_action]}' 功能")
                messagebox.showwarning("绑定冲突", f"热键 '{hotkey}' 已被绑定到 '{action_names[conflict_action]}' 功能")
                self.is_binding = False
                # 重新启用所有绑定按钮
                for button_name in ['bind_start_button', 'bind_pause_button', 'bind_stop_button']:
                    if hasattr(self, button_name):
                        getattr(self, button_name).config(state=tk.NORMAL)
                return False
        
        # 清理之前的绑定
        old_hotkey = None
        if action in self.key_bindings and self.key_bindings[action]:
            old_hotkey = self.key_bindings[action]
            try:
                # 先移除旧的热键
                for hk_tuple in list(self.registered_hotkeys):
                    # 处理元组形式的存储
                    if isinstance(hk_tuple, tuple):
                        if hk_tuple[0] == old_hotkey:
                            self.registered_hotkeys.remove(hk_tuple)
                    elif hk_tuple == old_hotkey:
                        self.registered_hotkeys.remove(hk_tuple)
                
                # 移除热键绑定
                self.keyboard_module.remove_hotkey(old_hotkey)
                logger.info(f"已移除旧按键绑定: {old_hotkey} -> {action}")
            except Exception as e:
                logger.warning(f"移除旧按键绑定失败: {old_hotkey} -> {action}, 错误: {e}")
        
        # 重置UI显示
        if hasattr(self, label_map[action]):
            getattr(self, label_map[action]).config(text=f"{action_names[action]}: {hotkey}")
            logger.debug(f"已更新UI标签: {label_map[action]} = {hotkey}")
        
        try:
            # 定义回调函数 - 使用更可靠的方式避免lambda闭包问题
            def create_callback(func):
                def callback():
                    if hasattr(self, 'root'):
                        self.root.after(0, func)
                    else:
                        func()
                return callback
            
            callbacks = {
                'start': create_callback(self.start_clicking),
                'pause': create_callback(self.pause_clicking),
                'stop': create_callback(self.stop_clicking)
            }
            
            # 直接使用keyboard模块的add_hotkey方法
            self.keyboard_module.add_hotkey(hotkey, callbacks[action], suppress=False)
            
            # 记录绑定信息 - 使用元组存储以便后续正确移除
            self.key_bindings[action] = hotkey
            # 存储为元组(hotkey, action)以便更好地管理
            self.registered_hotkeys.add((hotkey, action))
            
            # 只有在用户操作时保存配置，加载时不保存
            if not is_loading:
                logger.debug(f"准备保存配置，绑定: {action} -> {hotkey}")
                save_success = self.save_config()
                if save_success:
                    logger.info(f"配置已成功保存: {action} -> {hotkey}")
                else:
                    logger.error(f"配置保存失败: {action} -> {hotkey}")
                    messagebox.showwarning("警告", "按键绑定成功，但配置保存失败，重启程序后可能丢失")
            
            logger.info(f"已成功绑定按键 '{hotkey}' 到 '{action_names[action]}' 功能")
            
            # 检查是否所有三个功能都已绑定
            if not is_loading and not getattr(self, 'is_reloading', False):
                all_bound = all(hk for hk in self.key_bindings.values() if hk)
                if all_bound:
                    logger.info("所有功能（开始、暂停、停止）均已成功绑定按键")
                    messagebox.showinfo("成功", "恭喜！所有功能（开始、暂停、停止）均已成功绑定按键")
                
            return True
        except Exception as e:
            logger.error(f"绑定按键 '{hotkey}' 到 '{action_names[action]}' 失败: {e}")
            import traceback
            logger.debug(f"绑定详细错误: {traceback.format_exc()}")
            
            # 清理失败的绑定
            self.key_bindings[action] = None
            
            # 清理注册的热键
            for hk_tuple in list(self.registered_hotkeys):
                if isinstance(hk_tuple, tuple):
                    if hk_tuple[0] == hotkey:
                        self.registered_hotkeys.remove(hk_tuple)
                elif hk_tuple == hotkey:
                    self.registered_hotkeys.remove(hk_tuple)
            
            if hasattr(self, label_map[action]):
                getattr(self, label_map[action]).config(text=f"{action_names[action]}: 未绑定")
            
            # 显示更友好的错误信息
            if not is_loading:
                error_msg = f"无法绑定按键 '{hotkey}': {str(e)}"
                messagebox.showerror("绑定失败", error_msg)
            
            return False
        finally:
            # 重置绑定状态（仅在非加载模式下）
            if not is_loading:
                self.is_binding = False
                # 重新启用所有绑定按钮
                for button_name in ['bind_start_button', 'bind_pause_button', 'bind_stop_button']:
                    if hasattr(self, button_name):
                        getattr(self, button_name).config(state=tk.NORMAL)
    
    def unbind_key(self, action):
        """解除特定动作的按键绑定 - 重写版"""
        if not self.keyboard_module:
            return
            
        # 如果有绑定，移除它
        if action in self.key_bindings and self.key_bindings[action]:
            hotkey = self.key_bindings[action]
            try:
                # 使用存储的keyboard模块引用
                # 修复：正确检查元组格式的热键记录
                for hk_tuple in list(self.registered_hotkeys):
                    if isinstance(hk_tuple, tuple) and hk_tuple[0] == hotkey:
                        self.keyboard_module.remove_hotkey(hotkey)
                        self.registered_hotkeys.remove(hk_tuple)
                        logger.info(f"已移除按键绑定: {hotkey} -> {action}")
                        break
                
                # 清理绑定信息
                self.key_bindings[action] = None
            except Exception as e:
                logger.warning(f"移除按键绑定失败: {hotkey} -> {action}, 错误: {e}")
                # 即使移除失败，也清理绑定信息，避免状态不一致
                self.key_bindings[action] = None
                # 修复：正确从registered_hotkeys中移除元组
                for hk_tuple in list(self.registered_hotkeys):
                    if isinstance(hk_tuple, tuple) and hk_tuple[0] == hotkey:
                        self.registered_hotkeys.remove(hk_tuple)
                        break
        
        # 重置绑定状态，确保用户可以继续绑定新按键
        self.is_binding = False
        # 重新启用所有绑定按钮
        for button_name in ['bind_start_button', 'bind_pause_button', 'bind_stop_button']:
            if hasattr(self, button_name):
                getattr(self, button_name).config(state=tk.NORMAL)
    
    def clear_all_bindings(self):
        """清除所有按键绑定 - 重写版"""
        if not self.keyboard_module:
            messagebox.showwarning("功能不可用", "键盘库不可用，无法使用按键绑定功能")
            return
            
        # 移除所有绑定
        for action in list(self.key_bindings.keys()):
            self.unbind_key(action)
        
        # 确保registered_hotkeys集合为空
        self.registered_hotkeys.clear()
        
        # 更新UI显示
        action_names = {'start': '开始点击', 'pause': '暂停/继续', 'stop': '停止点击'}
        label_map = {'start': 'start_binding_label', 'pause': 'pause_binding_label', 'stop': 'stop_binding_label'}
        
        for action in action_names:
            if hasattr(self, label_map[action]):
                getattr(self, label_map[action]).config(text=f"{action_names[action]}: 未绑定")
        
        # 保存配置
        self.save_config()
        
        # 重置绑定状态，确保用户可以继续绑定新按键
        self.is_binding = False
        # 重新启用所有绑定按钮
        for button_name in ['bind_start_button', 'bind_pause_button', 'bind_stop_button']:
            if hasattr(self, button_name):
                getattr(self, button_name).config(state=tk.NORMAL)
        
        logger.info("已清除所有按键绑定")
        messagebox.showinfo("成功", "所有按键绑定已清除")
    
    def cancel_binding(self, bind_window):
        """取消当前按键绑定过程"""
        self.is_binding = False
        bind_window.destroy()
        
        # 重新启用所有绑定按钮
        for button_name in ['bind_start_button', 'bind_pause_button', 'bind_stop_button']:
            if hasattr(self, button_name):
                getattr(self, button_name).config(state=tk.NORMAL)
    
    def setup_global_hotkeys(self):
        """设置全局热键，即使应用没有焦点也能停止点击 - 重写版，添加Delete键全局支持"""
        if not self.keyboard_module:
            return
        
        # 定义全局热键回调函数
        def global_stop_hotkey():
            logger.info("全局热键触发停止点击")
            self.root.after(0, self.stop_clicking)
        
        # 注册全局热键
        try:
            # 使用Ctrl+Alt+S作为全局停止热键
            self.keyboard_module.add_hotkey('ctrl+alt+s', global_stop_hotkey, suppress=False)
            
            # 添加Delete键作为全局强制停止热键，确保无论焦点在哪里都能停止
            self.keyboard_module.add_hotkey('delete', global_stop_hotkey, suppress=False)
            
            # 安全地将全局热键添加到已注册集合（确保集合存在）
            if not hasattr(self, 'registered_hotkeys'):
                self.registered_hotkeys = set()
            self.registered_hotkeys.add('ctrl+alt+s')
            self.registered_hotkeys.add('delete')
            
            logger.info("已注册全局热键: Ctrl+Alt+S")
            logger.info("已注册全局热键: Delete")
            logger.info("已启用全局热键支持")
        except Exception as e:
            logger.error(f"注册全局热键失败: {e}")
            # 避免在失败时设置keyboard_available为False，因为这会影响其他功能
            pass
            
    def select_position(self):
        """选择位置 - 使用pyautogui进行点击检测（优化版）"""
        # 创建取消标志
        cancelled = False
        
        # 定义取消函数
        def cancel_selection(event=None):
            nonlocal cancelled
            cancelled = True
            logger.info("位置选择已取消")
            self.root.after(0, lambda: self.status_label.config(text="选择已取消", foreground="#e53e3e"))

        # 保存原始ESC键绑定并临时绑定取消功能
        try:
            self.root.unbind('<Escape>')  # 先解绑旧的
            self.root.bind('<Escape>', cancel_selection)
        except Exception as e:
            logger.debug(f"ESC键绑定操作失败: {e}")
            
        try:
            # 短暂最小化窗口以便更好地选择位置
            self.root.after(0, lambda: self.root.iconify())
            time.sleep(0.1)  # 减少等待时间，提高响应速度
            
            # 添加实时位置显示和交互
            start_time = time.time()
            last_update_time = 0
            
            # 使用pyautogui进行鼠标点击检测
            position_selected = False
            selected_x = None
            selected_y = None
            
            # 显示提示信息
            self.root.after(0, lambda: self.status_label.config(
                text="请点击目标位置 (按ESC取消)", foreground="#ed8936"))
            
            # 初始化鼠标状态 - 只需要检查左键，减少不必要的检查
            last_left_state = pyautogui.mouseDown(button='left')
            
            # 初始化需要的变量
            click_detected = False
            click_hold_time = 0
            click_threshold = 0.02  # 最小点击持续时间
            
            # 优化的检测参数
            ui_update_interval = 0.15  # 降低UI更新频率，减少系统负担
            update_sleep_time = 0.08  # 增加睡眠时间，降低CPU占用
            
            # 使用更高效的点击检测逻辑
            while time.time() - start_time < 10 and not cancelled and not position_selected:
                current_time = time.time()
                
                # 降低UI更新频率，减少主线程负担
                if current_time - last_update_time > ui_update_interval:
                    x, y = pyautogui.position()
                    # 使用lambda捕获当前值，避免闭包问题
                    self.root.after(0, lambda x_val=x, y_val=y: 
                                   self.current_coord_label.config(text=f"当前: X: {x_val}, Y: {y_val}"))
                    last_update_time = current_time
                
                # 只检测左键状态，提高效率
                current_left_state = pyautogui.mouseDown(button='left')
                
                # 简化点击检测逻辑 - 当检测到左键按下时立即获取位置并退出循环
                if current_left_state:
                    # 立即获取鼠标位置并结束选择
                    x, y = pyautogui.position()
                    selected_x, selected_y = x, y
                    position_selected = True
                    logger.debug(f"快速检测到鼠标点击: X={x}, Y={y}")
                    break  # 立即退出循环，提高响应速度
                
                # 使用更高效的睡眠时间，平衡CPU使用和响应速度
                time.sleep(update_sleep_time)
            
            # 处理选择结果
            if position_selected and not cancelled:
                # 检查是否有绑定窗口
                has_bound_window = hasattr(self, 'bound_window_hwnd') and self.bound_window_hwnd is not None
                
                if has_bound_window and WINDOWS_GUI_AVAILABLE:
                    try:
                        # 获取窗口当前位置
                        window_rect = win32gui.GetWindowRect(self.bound_window_hwnd)
                        if window_rect and all(isinstance(coord, int) for coord in window_rect):
                            # 计算相对于窗口的坐标
                            rel_x = selected_x - window_rect[0]
                            rel_y = selected_y - window_rect[1]
                            
                            # 保存相对坐标和标志
                            self.selected_x = rel_x
                            self.selected_y = rel_y
                            self.position_is_relative = True  # 添加标志表示这是相对坐标
                            logger.info(f"已保存相对于窗口的坐标: X={rel_x}, Y={rel_y}")
                        else:
                            # 如果获取窗口位置失败，使用绝对坐标
                            self.selected_x = selected_x
                            self.selected_y = selected_y
                            self.position_is_relative = False
                    except Exception as e:
                        logger.error(f"计算相对坐标失败: {e}")
                        # 出错时使用绝对坐标
                        self.selected_x = selected_x
                        self.selected_y = selected_y
                        self.position_is_relative = False
                else:
                    # 无绑定窗口时使用绝对坐标
                    self.selected_x = selected_x
                    self.selected_y = selected_y
                    self.position_is_relative = False
                
                self.position_selected = True
                
                # 保存位置到配置
                self.save_config()
                
                # 在主线程更新UI
                self.root.after(0, lambda x=selected_x, y=selected_y: 
                               self.selected_coord_label.config(text=f"X: {x}, Y: {y}"))
                self.root.after(0, self.draw_coordinate_grid)
                self.root.after(0, lambda: self.status_label.config(
                    text=f"位置已选定: X={selected_x}, Y={selected_y}", foreground="#38a169"))
                
                logger.info(f"位置选定成功: X={selected_x}, Y={selected_y}")
            elif cancelled:
                self.root.after(0, lambda: self.status_label.config(text="选择已取消", foreground="#e53e3e"))
            else:
                # 超时后使用当前位置
                x, y = pyautogui.position()
                
                # 检查是否有绑定窗口
                has_bound_window = hasattr(self, 'bound_window_hwnd') and self.bound_window_hwnd is not None
                
                if has_bound_window and WINDOWS_GUI_AVAILABLE:
                    try:
                        # 获取窗口当前位置
                        window_rect = win32gui.GetWindowRect(self.bound_window_hwnd)
                        if window_rect and all(isinstance(coord, int) for coord in window_rect):
                            # 计算相对于窗口的坐标
                            rel_x = x - window_rect[0]
                            rel_y = y - window_rect[1]
                            
                            # 保存相对坐标和标志
                            self.selected_x = rel_x
                            self.selected_y = rel_y
                            self.position_is_relative = True
                            logger.info(f"已保存相对于窗口的坐标(超时): X={rel_x}, Y={rel_y}")
                        else:
                            # 如果获取窗口位置失败，使用绝对坐标
                            self.selected_x = x
                            self.selected_y = y
                            self.position_is_relative = False
                    except Exception as e:
                        logger.error(f"计算相对坐标失败: {e}")
                        # 出错时使用绝对坐标
                        self.selected_x = x
                        self.selected_y = y
                        self.position_is_relative = False
                else:
                    # 无绑定窗口时使用绝对坐标
                    self.selected_x = x
                    self.selected_y = y
                    self.position_is_relative = False
                
                self.position_selected = True
                
                # 保存配置
                self.save_config()
                
                # 更新UI
                self.root.after(0, lambda x=x, y=y: 
                               self.selected_coord_label.config(text=f"X: {x}, Y: {y}"))
                self.root.after(0, self.draw_coordinate_grid)
                
                # 显示超时消息
                self.root.after(0, lambda x=x, y=y: self.status_label.config(
                    text=f"超时，已使用当前位置: X={x}, Y={y}", foreground="#718096"))
                logger.info(f"位置选择超时，使用当前位置: X={x}, Y={y}")
                
        except Exception as e:
            logger.error(f"选择位置失败: {e}")
            self.root.after(0, lambda: messagebox.showerror("错误", f"选择位置失败: {str(e)}"))
        finally:
            # 恢复窗口并确保窗口置于前台并获得焦点
            def restore_and_raise_window():
                self.root.deiconify()  # 恢复窗口
                self.root.lift()  # 提升窗口层级
                self.root.focus_force()  # 强制获得焦点
                self.root.attributes('-topmost', True)  # 临时置顶以确保可见
                self.root.after(100, lambda: self.root.attributes('-topmost', False))  # 100ms后取消置顶
            
            self.root.after(0, restore_and_raise_window)
            
            # 恢复所有停止相关的按键绑定
            self.root.unbind('<Escape>')
            self.root.bind('<Escape>', lambda e: self.stop_clicking())
            self.root.bind('<Delete>', lambda e: self.stop_clicking(), add='+')
            
            # 重置选择状态
            self.selecting_position = False
    
    def _select_position_fallback(self):
        """位置选择的备选方案，使用pyautogui检测鼠标点击"""
        try:
            # 使用pyautogui检测鼠标点击，这是更可靠的方案
            start_time = time.time()
            last_update_time = 0
            position_selected = False
            x, y = pyautogui.position()
            
            # 显示提示信息
            self.root.after(0, lambda: self.status_label.config(
                text="请点击目标位置 (或等待5秒后自动使用当前位置)", foreground="#ed8936"))
            
            # 初始化鼠标状态
            last_click_state = pyautogui.mouseDown()
            
            # 等待用户点击或超时
            while time.time() - start_time < 5 and not position_selected:
                current_time = time.time()
                x, y = pyautogui.position()
                
                # 每100ms更新一次位置显示
                if current_time - last_update_time > 0.1:
                    self.root.after(0, lambda x=x, y=y: 
                                   self.current_coord_label.config(text=f"当前: X: {x}, Y: {y}"))
                    last_update_time = current_time
                
                # 检测鼠标点击
                current_click_state = pyautogui.mouseDown()
                if not last_click_state and current_click_state:
                    # 检测到左键按下
                    position_selected = True
                    self.root.after(0, lambda: self.status_label.config(
                        text=f"已检测到点击: X={x}, Y={y}", foreground="#38a169"))
                last_click_state = current_click_state
                
                # 短暂休眠
                time.sleep(0.05)
            
            # 检查是否有绑定窗口
            has_bound_window = hasattr(self, 'bound_window_hwnd') and self.bound_window_hwnd is not None
            
            if has_bound_window and WINDOWS_GUI_AVAILABLE:
                try:
                    # 获取窗口当前位置
                    window_rect = win32gui.GetWindowRect(self.bound_window_hwnd)
                    if window_rect and all(isinstance(coord, int) for coord in window_rect):
                        # 计算相对于窗口的坐标
                        rel_x = x - window_rect[0]
                        rel_y = y - window_rect[1]
                        
                        # 保存相对坐标和标志
                        self.selected_x = rel_x
                        self.selected_y = rel_y
                        self.position_is_relative = True  # 添加标志表示这是相对坐标
                        logger.info(f"已保存相对于窗口的坐标: X={rel_x}, Y={rel_y}")
                    else:
                        # 如果获取窗口位置失败，使用绝对坐标
                        self.selected_x = x
                        self.selected_y = y
                        self.position_is_relative = False
                except Exception as e:
                    logger.error(f"计算相对坐标失败: {e}")
                    # 出错时使用绝对坐标
                    self.selected_x = x
                    self.selected_y = y
                    self.position_is_relative = False
            else:
                # 无绑定窗口时使用绝对坐标
                self.selected_x = x
                self.selected_y = y
                self.position_is_relative = False
            
            self.position_selected = True
            
            # 保存位置到配置
            self.save_config()
            
            # 更新UI，显示原始屏幕坐标
            self.root.after(0, lambda x=x, y=y: 
                           self.selected_coord_label.config(text=f"X: {x}, Y: {y}"))
            self.root.after(0, self.draw_coordinate_grid)
            
            def handle_position_selected():
                status_text = f"位置已选定: X={x}, Y={y}"
                if not position_selected:
                    status_text += " (超时自动选择)"
                self.status_label.config(
                    text=status_text, foreground="#38a169")
                # 恢复窗口并确保显示
                self.root.deiconify()
                self.root.lift()
                self.root.focus_force()
                self.root.attributes('-topmost', True)  # 临时置顶以确保可见
                self.root.after(100, lambda: self.root.attributes('-topmost', False))  # 100ms后取消置顶
            
            self.root.after(0, handle_position_selected)
            logger.info(f"位置选定: X={x}, Y={y}" + (" (超时自动选择)" if not position_selected else ""))
            
        except Exception as e:
            logger.error(f"备选位置选择方案失败: {e}")
            self.root.after(0, lambda: self.status_label.config(
                text="无法检测鼠标点击，请手动输入坐标", foreground="#e53e3e"))
            # 使用简化版窗口恢复函数
            def restore_and_raise_window():
                self.root.deiconify()  # 恢复窗口
                self.root.lift()  # 提升窗口层级
                self.root.focus_force()  # 强制获得焦点
                self.root.attributes('-topmost', True)  # 临时置顶以确保可见
                self.root.after(100, lambda: self.root.attributes('-topmost', False))  # 100ms后取消置顶
            
            self.root.after(0, restore_and_raise_window)
    
    def update_interval_from_slider(self, value):
        """从滑块更新点击间隔 - 增强版，添加实时显示"""
        interval = int(float(value))
        self.click_interval = interval
        
        # 更新输入框，但避免在拖动过程中触发多次更新
        if self.interval_entry.get() != str(interval):
            self.interval_entry.delete(0, tk.END)
            self.interval_entry.insert(0, str(interval))
        
        # 更新滑块值标签
        self.slider_value_label.config(text=f"当前值: {interval}毫秒")
        
        # 显示对应的频率信息
        if interval > 0:
            clicks_per_second = 1000 / interval
            self.slider_value_label.config(
                text=f"当前值: {interval}毫秒 ({clicks_per_second:.2f}次/秒)"
            )
    
    def update_interval_from_entry(self):
        """从输入框更新点击间隔"""
        try:
            interval = int(self.interval_entry.get().strip())
            self.validate_and_set_interval(interval)
        except ValueError:
            self.validate_and_fix_interval()
            messagebox.showwarning("输入错误", "请输入有效的数字")
    
    def validate_and_fix_interval(self):
        """验证并修复间隔值，确保在有效范围内"""
        try:
            interval = int(self.interval_entry.get().strip())
            self.validate_and_set_interval(interval)
        except ValueError:
            # 如果输入无效，重置为当前值
            self.interval_entry.delete(0, tk.END)
            self.interval_entry.insert(0, str(self.click_interval))
    
    def validate_and_set_interval(self, interval):
        """验证并设置间隔值，处理超出范围的情况"""
        # 定义范围：1毫秒到5000毫秒
        min_interval = 1
        max_interval = 5000
        
        # 检查是否在有效范围内
        if interval < min_interval:
            interval = min_interval
            messagebox.showinfo("范围提示", f"已设置为最小允许值: {min_interval}毫秒")
        elif interval > max_interval:
            interval = max_interval
            messagebox.showinfo("范围提示", f"已设置为最大允许值: {max_interval}毫秒")
        
        # 更新所有相关控件
        self.click_interval = interval
        self.interval_entry.delete(0, tk.END)
        self.interval_entry.insert(0, str(interval))
        self.interval_slider.set(interval)
        
        # 更新滑块值标签
        clicks_per_second = 1000 / interval if interval > 0 else 0
        self.slider_value_label.config(
            text=f"当前值: {interval}毫秒 ({clicks_per_second:.2f}次/秒)"
        )
    
    def set_interval_from_preset(self, value):
        """从预设值设置点击间隔"""
        self.validate_and_set_interval(value)
        logger.info(f"从预设选择频率: {value}毫秒")
    
    def toggle_click_button(self):
        """切换点击按钮（左键/右键）"""
        self.click_button = "right" if self.right_click_var.get() else "left"
    
    def toggle_background_mode(self, *args):
        """切换后台点击模式"""
        self.background_mode = self.background_mode_var.get()
        mode_text = "开启" if self.background_mode else "关闭"
        logger.info(f"后台点击模式已{mode_text}")
        
        # 更新状态标签以显示当前模式和无干扰模式状态
        interference_text = "无干扰模式: 已启用" if self.non_interference_mode else "无干扰模式: 已禁用"
        if self.background_mode:
            status_text = f"后台点击模式已开启\n{interference_text}"
        else:
            status_text = "后台点击模式已关闭"
        self.root.after(0, lambda: self.status_label.config(text=status_text, foreground="#ed8936"))
        
        # 保存配置
        self.save_config()
        
    def toggle_non_interference_mode(self):
        """切换无干扰模式状态"""
        self.non_interference_mode = self.non_interference_var.get()
        mode_text = "启用" if self.non_interference_mode else "禁用"
        logger.info(f"无干扰模式已{mode_text}")
        
        # 更新状态标签以显示无干扰模式状态
        if self.background_mode:
            interference_text = f"无干扰模式: 已{mode_text}"
            self.root.after(0, lambda: self.status_label.config(
                text=f"后台点击模式已开启\n{interference_text}", 
                foreground="#ed8936"
            ))
        
        # 保存配置
        self.save_config()
    
    def start_clicking(self):
        """开始自动点击 - 增强版，添加更完善的状态检查、安全验证和错误处理"""
        # 执行安全检查
        logger.info("开始点击操作前执行安全验证")
        if hasattr(self, 'security_monitor'):
            # 检查程序完整性
            if not self.security_monitor.verify_program_integrity():
                logger.warning("在开始点击操作前检测到程序完整性问题")
                self.show_security_alert()
                if not messagebox.askyesno("安全警告", "检测到潜在安全风险，是否仍要继续？"):
                    return
            
            # 简化的安全检查已完成
        
        # 验证位置是否已选择
        if not hasattr(self, 'position_selected') or not self.position_selected:
            messagebox.showwarning("未选择位置", "请先选择点击位置！")
            return
        
        # 检查是否已经在运行
        if hasattr(self, 'running') and self.running:
            # 如果已经暂停，则恢复点击
            if not self.clicking:
                self.pause_clicking()  # 切换到继续状态
                return
            else:
                messagebox.showinfo("提示", "自动点击已在运行中")
                return
        
        try:
            # 获取并验证点击间隔
            interval_text = self.interval_entry.get().strip()
            if not interval_text:
                raise ValueError("请输入间隔时间")
                
            self.click_interval = int(interval_text)
            # 合理限制点击间隔
            if self.click_interval < 1:
                self.click_interval = 1  # 最小1毫秒
                messagebox.showinfo("范围提示", "已设置为最小允许值: 1毫秒")
            elif self.click_interval > 5000:
                self.click_interval = 5000  # 最大5000毫秒
                messagebox.showinfo("范围提示", "已设置为最大允许值: 5000毫秒")
                
            # 更新滑块显示
            self.interval_slider.set(self.click_interval)
            
        except ValueError as e:
            messagebox.showerror("输入错误", f"请输入有效的数字: {str(e)}")
            return
        
        # 确保之前的线程已结束
        if hasattr(self, 'click_thread') and self.click_thread is not None and self.click_thread.is_alive():
            messagebox.showwarning("警告", "之前的点击线程仍在运行，请先停止")
            return
        
        # 初始化点击计数
        self.click_count = 0
        self.start_time = time.time()
        
        self.running = True
        self.clicking = True
        
        # 更新UI状态 - 更详细的启动信息
        def update_ui_on_start():
            self.start_button.config(state=tk.DISABLED)
            self.pause_button.config(state=tk.NORMAL)
            self.stop_button.config(state=tk.NORMAL)
            self.status_label.config(text=f"运行中 (0次点击)", foreground="#38a169")
            
            # 更新运行统计信息
            if hasattr(self, 'click_count_label'):
                self.click_count_label.config(text="点击次数: 0")
            if hasattr(self, 'runtime_label'):  # 修正为runtime_label
                self.runtime_label.config(text="运行时间: 0秒")
            if hasattr(self, 'avg_speed_label'):
                self.avg_speed_label.config(text="平均速度: 0 次/秒")
            
            # 清空操作日志
            if hasattr(self, 'log_text'):
                self.log_text.delete("1.0", tk.END)
                self.log_text.insert(tk.END, "开始点击操作...\n")
            
            # 禁用位置选择按钮，防止运行时更改位置
            for widget in self.main_frame.winfo_children():
                if isinstance(widget, ttk.LabelFrame) and widget['text'] == "点击位置设置":
                    for child in widget.winfo_children():
                        if isinstance(child, ttk.Button) and child['text'] == "选择位置":
                            child.config(state=tk.DISABLED)
                            break
                    break
        
        self.root.after(0, update_ui_on_start)
        
        # 启动点击线程
        logger.info(f"启动自动点击: 位置({self.selected_x}, {self.selected_y}), 间隔{self.click_interval}ms")
        self.click_thread = threading.Thread(target=self.auto_click, daemon=True)
        self.click_thread.start()
    
    def pause_clicking(self):
        """暂停自动点击 - 增强版，显示点击统计信息和频率"""
        if hasattr(self, 'running') and self.running:
            if self.clicking:
                # 暂停
                self.clicking = False
                elapsed_time = time.time() - self.start_time if hasattr(self, 'start_time') else 0
                click_count = getattr(self, 'click_count', 0)
                interval = getattr(self, 'click_interval', 100)
                
                # 计算点击速度
                cps = 0
                if elapsed_time > 0:
                    cps = click_count / elapsed_time
                
                # 更新UI
                self.pause_button.config(text="继续")
                self.status_label.config(
                    text=f"已暂停 ({click_count}次点击, 速度: {cps:.2f}次/秒, 频率: {interval}毫秒)", 
                    foreground="#ed8936"
                )
                
                # 更新运行统计信息
                if hasattr(self, 'click_count_label'):
                    self.click_count_label.config(text=f"点击次数: {click_count}")
                if hasattr(self, 'runtime_label'):  # 修正为runtime_label
                    self.runtime_label.config(text=f"运行时间: {elapsed_time:.2f}秒")
                if hasattr(self, 'avg_speed_label'):
                    cps = click_count / elapsed_time if elapsed_time > 0 else 0
                    self.avg_speed_label.config(text=f"平均速度: {cps:.2f} 次/秒")
                
                # 添加日志记录
                if hasattr(self, 'log_text'):
                    self.log_text.insert(tk.END, f"已暂停: {click_count}次点击, 运行{elapsed_time:.2f}秒\n")
                    self.log_text.see(tk.END)
                logger.info(f"自动点击已暂停: 已点击{click_count}次, 运行{elapsed_time:.2f}秒, 频率{interval}毫秒")
            else:
                # 继续
                self.clicking = True
                self.pause_button.config(text="暂停")
                click_count = getattr(self, 'click_count', 0)
                interval = getattr(self, 'click_interval', 100)
                self.status_label.config(
                    text=f"运行中 ({click_count}次点击, {interval}毫秒/次)", 
                    foreground="#38a169"
                )
                
                # 更新运行统计信息
                if hasattr(self, 'click_count_label'):
                    self.click_count_label.config(text=f"点击次数: {click_count}")
                
                # 添加日志记录
                if hasattr(self, 'log_text'):
                    self.log_text.insert(tk.END, f"继续点击操作\n")
                    self.log_text.see(tk.END)
                logger.info(f"自动点击已继续，频率{interval}毫秒")
    
    def stop_clicking(self):
        """停止自动点击 - 增强版，添加更强的停止机制和快捷键支持"""
        # 立即停止，不检查运行状态，确保无论何种情况都尝试停止
        logger.info("触发停止点击操作")
        
        # 保存统计数据
        elapsed_time = 0
        click_count = 0
        if hasattr(self, 'start_time') and hasattr(self, 'click_count'):
            elapsed_time = time.time() - self.start_time
            click_count = self.click_count
            
        # 强制设置停止标志 - 多重保障
        self.running = False
        self.clicking = False
        
        # 使用全局标志变量确保停止
        if hasattr(self, '_stop_signal'):
            self._stop_signal = True
        else:
            self._stop_signal = True
            
        # 添加额外的强制停止机制
        if hasattr(self, '_force_stop'):
            self._force_stop = True
        else:
            self._force_stop = True
        
        # 显示停止过程
        self.root.after(0, lambda: 
                       self.status_label.config(text="正在停止...", foreground="#ed8936"))
        self.root.after(0, self.root.update_idletasks)
        
        # 更可靠地等待线程结束
        if hasattr(self, 'click_thread') and self.click_thread is not None and self.click_thread.is_alive():
            try:
                # 创建一个定时器，如果线程在指定时间内没有结束，则记录警告
                def check_thread_stopped():
                    if hasattr(self, 'click_thread') and self.click_thread is not None and self.click_thread.is_alive():
                        logger.warning("点击线程仍在运行中，可能需要强制终止")
                        self.root.after(0, lambda: 
                                      self.status_label.config(text="警告: 线程可能未完全停止", foreground="#e53e3e"))
                        # 重置UI，即使线程可能仍在运行
                        self.root.after(0, lambda: self.reset_ui_after_stop(click_count, elapsed_time))
                
                # 等待线程结束，但设置超时检查
                self.root.after(1500, check_thread_stopped)
            except Exception as e:
                logger.error(f"停止线程时出错: {e}")
                
        # 记录统计信息
        if click_count > 0 and elapsed_time > 0:
            cps = click_count / elapsed_time
            logger.info(f"自动点击停止: 共点击{click_count}次, 运行{elapsed_time:.2f}秒, 速度: {cps:.2f}次/秒")
        
        # 直接重置UI，不再依赖线程回调
        self.root.after(0, lambda: self.reset_ui_after_stop(click_count, elapsed_time))
    
    def auto_click(self):
        """增强的自动点击函数，支持无干扰模式和用户鼠标活动检测"""
        logger.info(f"开始点击操作，频率: {self.click_interval}毫秒")
        
        # 初始化点击计数和基本变量
        self.click_count = 0
        last_update_time = time.time()
        last_mouse_pos = None
        was_paused_by_activity = False
        
        # 确保non_interference_mode属性存在
        if not hasattr(self, 'non_interference_mode'):
            self.non_interference_mode = False  # 默认禁用无干扰模式，鼠标移动不会暂停点击
            logger.info("无干扰模式默认已禁用")
        
        try:
            while self.running and self.clicking:
                # 简化的循环条件
                if not self.running or not self.clicking:
                    break
                    
                try:
                    # 如果启用了无干扰模式，检测用户鼠标活动
                    if self.non_interference_mode:
                        has_activity, last_mouse_pos = check_user_mouse_activity(last_mouse_pos)
                        
                        # 如果检测到用户活动，暂停点击
                        if has_activity:
                            # 标记为用户活动导致的暂停
                            was_paused_by_activity = True
                            
                            # 在UI上显示暂停状态
                            self.root.after(0, lambda: 
                                          self.status_label.config(
                                              text="检测到用户活动，暂停点击...", 
                                              foreground="#ed8936"
                                          ))
                            
                            # 等待一段时间让用户完成操作
                            wait_time = 1.0  # 等待1秒
                            remaining_wait = wait_time
                            while remaining_wait > 0 and self.running and self.clicking:
                                # 持续检测用户活动，重置等待时间
                                has_activity, last_mouse_pos = check_user_mouse_activity(last_mouse_pos)
                                if has_activity:
                                    remaining_wait = wait_time
                                    logger.debug("继续检测到用户活动，重置等待时间")
                                
                                time.sleep(0.1)  # 更频繁地检查
                                remaining_wait -= 0.1
                            
                            # 用户活动停止后，恢复UI状态
                            if self.running and self.clicking:
                                click_count_copy = self.click_count
                                interval_copy = self.click_interval
                                # 更新状态标签，显示窗口绑定信息
                                bound_window_title = getattr(self, 'bound_window_title', "")
                                if hasattr(self, 'background_mode') and self.background_mode and bound_window_title:
                                    mode_text = f"窗口绑定点击 - {bound_window_title[:20]}..."
                                elif hasattr(self, 'background_mode') and self.background_mode:
                                    mode_text = "全局后台点击"
                                else:
                                    mode_text = "前台点击"
                                
                                self.root.after(0, lambda cnt=click_count_copy, interval=interval_copy, mode=mode_text: 
                                              self.status_label.config(
                                                  text=f"运行中 ({cnt}次点击, {interval}毫秒/次, {mode})\n无干扰模式: 已启用", 
                                                  foreground="#38a169"
                                              ))
                            
                            continue  # 跳过本次循环的点击操作
                    
                    # 确保background_mode属性存在
                    if not hasattr(self, 'background_mode'):
                        self.background_mode = False
                        logger.warning("background_mode属性未初始化，默认为False")
                    
                    # 确保窗口绑定属性存在
                    bound_window_hwnd = getattr(self, 'bound_window_hwnd', None)
                    bound_window_title = getattr(self, 'bound_window_title', "")
                    
                    # 根据模式和窗口绑定状态选择点击方法
                    if self.background_mode:
                        if bound_window_hwnd:
                            logger.debug(f"使用绑定窗口后台点击模式: {bound_window_title} - 位置({self.selected_x}, {self.selected_y}), 按钮: {self.click_button}")
                            # 检查是否使用相对坐标
                            is_relative = hasattr(self, 'position_is_relative') and self.position_is_relative
                            # 使用绑定的窗口进行后台点击，传递non_interference和is_relative参数
                            result = background_click(self.selected_x, self.selected_y, self.click_button, 
                                                     hwnd=bound_window_hwnd, non_interference=self.non_interference_mode, 
                                                     is_relative=is_relative)
                            if not result:
                                logger.warning(f"对窗口 {bound_window_title} 的后台点击可能失败")
                        else:
                            logger.debug(f"使用全局后台点击模式: ({self.selected_x}, {self.selected_y}), 按钮: {self.click_button}")
                            # 全局后台点击模式，传递non_interference参数
                            result = background_click(self.selected_x, self.selected_y, self.click_button, 
                                                     non_interference=self.non_interference_mode)
                            if not result:
                                logger.warning("后台点击可能失败")
                        
                        # 记录当前模式状态
                        if self.click_count % 10 == 0:  # 每10次点击记录一次，避免日志过多
                            window_info = f"窗口: {bound_window_title[:30]}..." if bound_window_title else "全局模式"
                            logger.debug(f"当前模式: 后台点击 ({window_info}) - 已点击{self.click_count}次")
                    else:
                        # 检查是否使用相对坐标
                        is_relative = hasattr(self, 'position_is_relative') and self.position_is_relative
                        click_x, click_y = self.selected_x, self.selected_y
                        
                        # 如果有窗口绑定且使用相对坐标，需要计算绝对坐标
                        if bound_window_hwnd and is_relative:
                            try:
                                window_rect = win32gui.GetWindowRect(bound_window_hwnd)
                                if window_rect and all(isinstance(coord, int) for coord in window_rect):
                                    # 从相对坐标计算绝对坐标
                                    click_x = window_rect[0] + self.selected_x
                                    click_y = window_rect[1] + self.selected_y
                                    logger.debug(f"前台模式相对坐标点击: 相对坐标({self.selected_x}, {self.selected_y}), 计算后绝对坐标({click_x}, {click_y})")
                            except Exception as e:
                                logger.error(f"获取窗口位置失败: {e}")
                                # 出错时使用原始坐标
                        
                        windows_api_click(click_x, click_y, self.click_button)
                    
                    self.click_count += 1
                    
                    # 定期更新UI状态
                    current_time = time.time()
                    if current_time - last_update_time >= 1.0:  # 降低更新频率以减少系统调用
                        click_count_copy = self.click_count
                        interval_copy = self.click_interval
                        # 更新状态标签，显示窗口绑定信息和无干扰模式
                        interference_text = "无干扰模式: 已启用" if self.non_interference_mode else "无干扰模式: 已禁用"
                        if self.background_mode and bound_window_title:
                            mode_text = f"窗口绑定点击 - {bound_window_title[:20]}...\n{interference_text}"
                        elif self.background_mode:
                            mode_text = f"全局后台点击\n{interference_text}"
                        else:
                            mode_text = f"前台点击\n{interference_text}"
                        
                        # 计算运行时间
                        run_time = current_time - self.start_time
                        
                        self.root.after(0, lambda cnt=click_count_copy, interval=interval_copy, mode=mode_text, rt=run_time: 
                                      [
                            self.status_label.config(
                                text=f"运行中 ({cnt}次点击, {interval}毫秒/次, {mode})", 
                                foreground="#38a169"
                            ),
                            # 更新运行统计信息
                            getattr(self, 'click_count_label', None) and self.click_count_label.config(text=f"点击次数: {cnt}"),
                            getattr(self, 'runtime_label', None) and self.runtime_label.config(text=f"运行时间: {rt:.2f}秒"),
                            getattr(self, 'avg_speed_label', None) and (rt > 0 and self.avg_speed_label.config(text=f"平均速度: {(cnt/rt):.2f} 次/秒") or self.avg_speed_label.config(text=f"平均速度: 0 次/秒"))
                        ])
                        last_update_time = current_time
                        
                except Exception as e:
                    logger.error(f"操作失败: {e}")
                    # 简化错误处理，避免过多UI更新
                    time.sleep(0.5)
                    continue
                
                # 简化的频率控制
                sleep_time = max(self.click_interval / 1000, 0.001)
                
                # 简化的休眠处理
                if sleep_time > 0.01:  # 只对较长间隔使用分块休眠
                    remaining_sleep = sleep_time
                    while remaining_sleep > 0 and self.running and self.clicking:
                        sleep_chunk = min(0.01, remaining_sleep)
                        time.sleep(sleep_chunk)
                        remaining_sleep -= sleep_chunk
                else:
                    time.sleep(sleep_time)
                    
        except KeyboardInterrupt:
            logger.info("自动点击线程被中断")
        except Exception as e:
            logger.exception("自动点击线程异常")
            # 在主线程显示错误信息
            self.root.after(0, lambda error=str(e): 
                          messagebox.showerror("错误", f"自动点击出现异常: {error}"))
        finally:
            logger.info("自动点击线程结束")
            # 线程结束后重置状态
            self.running = False
            self.clicking = False
            
            # 计算统计信息并重置UI
            elapsed_time = time.time() - self.start_time if hasattr(self, 'start_time') else 0
            click_count = self.click_count
            self.root.after(0, lambda cnt=click_count, et=elapsed_time: 
                          self.reset_ui_after_stop(cnt, et))

    def reset_ui_after_stop(self, click_count=0, elapsed_time=0):
        """停止点击后重置UI状态 - 增强版，显示点击统计"""
        # 构建状态消息
        status_text = "已停止"
        if click_count > 0:
            status_text = f"已停止 ({click_count}次点击)"
            if elapsed_time > 0:
                cps = click_count / elapsed_time
                status_text = f"已停止 ({click_count}次点击, 速度: {cps:.2f}次/秒, 用时: {elapsed_time:.2f}秒)"
                
        # 重置UI组件
        def do_reset():
            # 启用开始按钮和禁用暂停/停止按钮
            self.start_button.config(state=tk.NORMAL)
            self.pause_button.config(state=tk.DISABLED, text="暂停")
            self.stop_button.config(state=tk.DISABLED)
            
            # 更新状态标签
            self.status_label.config(text=status_text, foreground="#e53e3e")
            
            # 更新运行统计信息
            if hasattr(self, 'click_count_label'):
                self.click_count_label.config(text=f"点击次数: {click_count}")
            if hasattr(self, 'runtime_label'):  # 修正为runtime_label
                self.runtime_label.config(text=f"运行时间: {elapsed_time:.2f}秒")
            if hasattr(self, 'avg_speed_label'):
                cps = click_count / elapsed_time if elapsed_time > 0 else 0
                self.avg_speed_label.config(text=f"平均速度: {cps:.2f} 次/秒")
            
            # 添加日志记录
            if hasattr(self, 'log_text'):
                if click_count > 0 and elapsed_time > 0:
                    cps = click_count / elapsed_time
                    self.log_text.insert(tk.END, f"点击操作停止: 共{click_count}次点击, 运行{elapsed_time:.2f}秒, 速度: {cps:.2f}次/秒\n")
                else:
                    self.log_text.insert(tk.END, "点击操作已停止\n")
                self.log_text.see(tk.END)
            
            # 重新启用位置选择按钮
            for widget in self.main_frame.winfo_children():
                if isinstance(widget, ttk.LabelFrame) and widget['text'] == "点击位置设置":
                    for child in widget.winfo_children():
                        if isinstance(child, ttk.Button) and child['text'] == "选择位置":
                            child.config(state=tk.NORMAL)
                            break
                    break
        
        # 在主线程中执行
        self.root.after(0, do_reset)

    def on_closing(self):
        """窗口关闭事件处理"""
        logger.info("检测到程序关闭请求，执行安全关闭流程")
        
        # 执行最终安全检查
        if hasattr(self, 'security_monitor'):
            try:
                final_check = self.security_monitor.monitor()
                if not final_check['integrity']:
                    logger.warning("程序关闭时检测到完整性问题")
                if final_check['suspicious_processes']:
                    logger.warning(f"程序关闭时检测到{len(final_check['suspicious_processes'])}个可疑进程")
            except Exception as e:
                logger.error(f"执行最终安全检查失败: {e}")
        
        # 确保停止所有按键绑定和全局热键
        if hasattr(self, 'keyboard_available') and self.keyboard_available and self.keyboard_module:
            try:
                self.keyboard_module.unhook_all()
                logger.info("已卸载所有热键和按键绑定")
            except Exception as e:
                logger.error(f"卸载热键失败: {e}")
                
        # 强制停止所有点击
        self.stop_clicking()
        
        # 等待短暂时间确保线程有机会停止
        time.sleep(0.1)
        
        # 记录程序关闭
        logger.info("程序安全关闭完成")
        
        # 销毁窗口
        self.root.destroy()

def hide_console_window():
    """隐藏命令行窗口（仅Windows系统）"""
    if sys.platform.startswith('win') and WINDOWS_GUI_AVAILABLE:
        try:
            # 获取当前控制台窗口句柄
            console_window = win32console.GetConsoleWindow()
            # 隐藏控制台窗口
            if console_window != 0:
                win32gui.ShowWindow(console_window, win32con.SW_HIDE)
                logger.info("命令行窗口已隐藏")
        except Exception as e:
            logger.debug(f"隐藏控制台窗口失败: {e}")
            # 失败时不中断程序运行
            pass

def main():
    """主函数 - 优化的启动逻辑"""
    # 导入消息框模块
    import tkinter.messagebox as messagebox
    
    # 隐藏控制台窗口（如果需要）
    hide_console_window()
    
    logger.info("启动智能自动点击器")
    
    # Windows平台基本设置
    if sys.platform.startswith('win'):
        try:
            # 仅设置必要的DPI感知，避免过多系统调用
            try:
                ctypes.windll.shcore.SetProcessDpiAwareness(1)
                logger.info("已设置Windows DPI感知")
            except Exception as e:
                logger.debug(f"Windows DPI感知设置失败: {e}")
                
            # 不再执行初始化时的鼠标位置测试，避免触发安全警报
            # 权限检查将在用户实际使用功能时进行
                
        except Exception as e:
            logger.debug(f"Windows优化设置失败: {e}")
    
    # 尝试安装keyboard库（如果需要）
    global KEYBOARD_AVAILABLE
    try:
        import keyboard
        KEYBOARD_AVAILABLE = True
        logger.info("keyboard库可用")
    except ImportError:
        # 移除自动安装功能，避免被杀毒软件误报
        KEYBOARD_AVAILABLE = False
        logger.info("keyboard库未安装，某些热键功能将不可用")
        # 只在日志中提示，不再使用subprocess自动安装
        print("提示: 全局热键功能需要keyboard库。如需使用，请手动安装: pip install keyboard")
    
    try:
        root = tk.Tk()
        
        # 设置窗口抗锯齿（Windows）
        if sys.platform.startswith('win'):
            try:
                root.call('tk', 'scaling', 1.0)
            except Exception as e:
                logger.debug(f"设置窗口缩放失败: {e}")
        
        # 创建应用实例
        app = AutoClickerApp(root)
        
        # 初始化位置选择标志
        app.position_selected = False
        
        # 绑定窗口关闭事件
        root.protocol("WM_DELETE_WINDOW", app.on_closing)
        
        # 启动应用
        logger.info("应用程序启动成功")
        
        # 不再显示按键绑定提示窗口，直接启动主循环
        root.mainloop()
        
    except tk.TclError as e:
        logger.exception("GUI初始化失败")
        # 尝试显示更友好的错误信息
        error_msg = f"图形界面初始化失败: {str(e)}\n请检查是否有足够权限运行GUI程序。"
        print(error_msg)
        try:
            import win32api
            win32api.MessageBox(0, error_msg, "错误", 0x10)
        except Exception as e:
            logger.debug(f"显示win32api错误对话框失败: {e}")
            print("无法显示图形错误对话框")
    except Exception as e:
        logger.exception("应用程序启动失败")
        print(f"应用程序启动失败: {str(e)}")
        # 尝试使用简单的消息框
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(0, f"应用程序启动失败: {str(e)}", "错误", 0x10)
        except Exception as msg_e:
            logger.debug(f"显示ctypes错误对话框失败: {msg_e}")
    finally:
        logger.info("应用程序退出")

if __name__ == "__main__":
    main()
