"""
学术主题配色与样式配置模块 (Academic Theme Configuration)

本模块为 DataMind 智能数据分析平台提供统一的学术风格配色方案和 matplotlib 全局样式。
灵感来源于 Nature 期刊（Nature Publishing Group）的可视化设计规范。

主要功能：
    1. CJK 字体自动检测与配置：根据操作系统自动选择合适的中日韩字体
    2. Nature 风格调色板：高区分度、色盲友好的学术配色方案
    3. SPC 语义颜色系统：统计过程控制图表的标准化颜色编码
    4. 排版与样式设置：字体大小、线宽、图表尺寸、DPI 等全局配置
    5. 工具函数：快速获取颜色、创建带样式的图表画布

SPC 颜色设计原则（参考 Six Sigma、ISO 7870、Minitab 规范）：
    - 交通灯隐喻：绿色 → 黄色 → 橙色 → 红色
    - 严重程度递增：正常 → 关注 → 预警 → 异常
    - 色盲安全：每个级别通过色相和线型双重区分
    - 打印友好：所有颜色在灰度模式下仍可区分

依赖：
    - matplotlib: 核心绘图库
    - platform: 操作系统检测（用于 CJK 字体选择）
"""

import matplotlib.pyplot as plt
import matplotlib as mpl
from typing import List, Tuple, Dict, Any
import platform

# ==================== CJK 中日韩字体自动配置 ====================
# 根据操作系统自动检测并配置支持中文显示的字体

def _configure_cjk_font() -> str:
    """
    检测并配置系统中可用的 CJK（中日韩）字体

    根据当前操作系统，按优先级尝试常见的中文字体，
    返回第一个可用的字体名称。如果未找到任何 CJK 字体，
    则回退到默认的 sans-serif 字体。

    Returns:
        str: 可用的 CJK 字体名称，或 'sans-serif'（回退值）

    字体候选列表：
        - Windows: 微软雅黑、黑体、宋体、楷体
        - macOS: 苹方、黑体、华文黑体、宋体
        - Linux: 文泉驿微米黑、Noto Sans CJK、Droid Sans Fallback
    """
    system = platform.system()
    if system == 'Windows':
        # Windows 系统常见中文字体
        candidates = ['Microsoft YaHei', 'SimHei', 'SimSun', 'KaiTi']
    elif system == 'Darwin':
        # macOS 系统常见中文字体
        candidates = ['PingFang SC', 'Heiti SC', 'STHeiti', 'Songti SC']
    else:
        # Linux 系统常见中文字体
        candidates = ['WenQuanYi Micro Hei', 'Noto Sans CJK SC', 'Droid Sans Fallback']

    # 获取系统中所有可用字体名称集合
    available = {f.name for f in mpl.font_manager.fontManager.ttflist}
    # 按优先级查找第一个可用的 CJK 字体
    for font in candidates:
        if font in available:
            return font
    return 'sans-serif'  # 未找到 CJK 字体时使用默认无衬线字体

# 模块加载时自动配置 CJK 字体
_CJK_FONT = _configure_cjk_font()

# ==================== Nature 风格学术调色板 ====================

# 主调色板 - 高区分度、色盲友好（参考 Nature 期刊配色）
NATURE_COLORS: List[str] = [
    '#377EB8',  # 深蓝色 (Deep Blue)
    '#FF7F00',  # 橙色 (Orange)
    '#4DAF4A',  # 绿色 (Green)
    '#E41A1C',  # 红色 (Red) - 谨慎使用
    '#984EA3',  # 紫色 (Purple)
    '#A65628',  # 棕色 (Brown)
    '#F781BF',  # 粉色 (Pink)
    '#999999',  # 灰色 (Grey)
    '#66C2A5',  # 青色 (Teal)
    '#FC8D62',  # 鲑鱼色 (Salmon)
]

# 扩展调色板 - 在主调色板基础上追加更多颜色，用于需要更多颜色的图表
EXTENDED_COLORS: List[str] = NATURE_COLORS + [
    '#8DA0CB',  # 浅蓝色 (Light Blue)
    '#E78AC3',  # 浅粉色 (Light Pink)
    '#A6D854',  # 浅绿色 (Light Green)
    '#FFD92F',  # 黄色 (Yellow)
    '#E5C494',  # 棕褐色 (Tan)
    '#B3B3B3',  # 浅灰色 (Light Grey)
]

# 顺序调色板 - 蓝色渐变（用于热力图、单变量图表）
SEQUENTIAL_BLUE: List[str] = [
    '#DEEBF7', '#C6DBEF', '#9ECAE1', '#6BAED6',
    '#4292C6', '#2171B5', '#08519C', '#08306B',
]

# 顺序调色板 - 橙色渐变（用于热力图、单变量图表）
SEQUENTIAL_ORANGE: List[str] = [
    '#FEF0D9', '#FDD49E', '#FDBB84', '#FC8D59',
    '#EF6548', '#D7301F', '#B30000', '#7F0000',
]

# 发散调色板 - 蓝红双色（用于相关性矩阵、差异对比图）
DIVERGING_COLORS: List[str] = [
    '#2166AC', '#4393C3', '#92C5DE', '#D1E5F0',
    '#F7F7F7',  # 中性白色
    '#FDDBC7', '#F4A582', '#D6604D', '#B2182B',
]

# ==================== SPC 统计过程控制语义颜色配置 ====================
#
# 设计原则（参考 Six Sigma、ISO 7870、Minitab 规范）：
#   - 交通灯隐喻：绿色 → 黄色 → 橙色 → 红色
#   - 严重程度递增：正常 → 关注 → 预警 → 异常
#   - 色盲安全：每个级别通过色相和线型双重区分
#   - 打印友好：所有颜色在灰度模式下仍可区分
#
# 语义层级：
#   Level 0  正常 / 基准线       — 冷静、权威
#   Level 1  关注 / 目标线       — 信息性、引导性
#   Level 2  预警 / 预控制线     — 需要关注
#   Level 3  控制限              — 边界、严格
#   Level 4  异常 / 失控         — 警报、需要调查

SPC_COLORS: Dict[str, Dict[str, Any]] = {
    # --- 参考线 ---
    'baseline': {
        'color': '#333333',       # 深炭灰色 — 中性、权威
        'linewidth': 2.0,
        'linestyle': '-',         # 实线 — 表示"基准事实"
        'label': '基准线 (CL)',
        'alpha': 1.0,
        'zorder': 5,
    },
    'target': {
        'color': '#377EB8',       # Nature 深蓝 — 目标导向
        'linewidth': 1.5,
        'linestyle': '--',        # 虚线 — 表示"期望目标"
        'label': '目标线 (Target)',
        'alpha': 0.85,
        'zorder': 4,
    },

    # --- 控制限（硬性边界） ---
    'control_upper': {
        'color': '#E41A1C',       # Nature 红色 — 硬性停止
        'linewidth': 1.8,
        'linestyle': '-',         # 实线 — 表示"严格边界"
        'label': '控制上限 (UCL)',
        'alpha': 0.9,
        'zorder': 5,
    },
    'control_lower': {
        'color': '#E41A1C',       # Nature 红色 — 硬性停止
        'linewidth': 1.8,
        'linestyle': '-',         # 实线 — 表示"严格边界"
        'label': '控制下限 (LCL)',
        'alpha': 0.9,
        'zorder': 5,
    },

    # --- 预警限（软性边界，通常为 ±2σ 或 ±1.5σ） ---
    'warning_upper': {
        'color': '#FF7F00',       # Nature 橙色 — 警示
        'linewidth': 1.5,
        'linestyle': '--',        # 虚线 — 表示"软性边界"
        'label': '预警上限 (UWL)',
        'alpha': 0.85,
        'zorder': 4,
    },
    'warning_lower': {
        'color': '#FF7F00',       # Nature 橙色 — 警示
        'linewidth': 1.5,
        'linestyle': '--',        # 虚线 — 表示"软性边界"
        'label': '预警下限 (LWL)',
        'alpha': 0.85,
        'zorder': 4,
    },

    # --- 关注限（信息性，通常为 ±1σ） ---
    'watch_upper': {
        'color': '#FFD92F',       # 柔和黄色 — 提醒
        'linewidth': 1.0,
        'linestyle': ':',         # 点线 — 表示"轻微提示"
        'label': '关注上限',
        'alpha': 0.7,
        'zorder': 3,
    },
    'watch_lower': {
        'color': '#FFD92F',       # 柔和黄色 — 提醒
        'linewidth': 1.0,
        'linestyle': ':',         # 点线 — 表示"轻微提示"
        'label': '关注下限',
        'alpha': 0.7,
        'zorder': 3,
    },

    # --- 数据点样式 ---
    'data_normal': {
        'color': '#377EB8',       # Nature 深蓝 — 与调色板一致
        'marker': 'o',            # 圆形标记
        'markersize': 5,
        'linewidth': 1.0,
        'linestyle': '-',
        'alpha': 0.8,
        'zorder': 6,
    },
    'data_warning': {
        'color': '#FF7F00',       # Nature 橙色 — 处于预警区间
        'marker': 's',            # 方形标记 — 视觉上与正常点区分
        'markersize': 6,
        'linewidth': 1.0,
        'linestyle': 'None',      # 无连线
        'alpha': 0.9,
        'zorder': 7,
    },
    'data_anomaly': {
        'color': '#E41A1C',       # Nature 红色 — 失控状态
        'marker': 'D',            # 菱形标记 — 高可见性
        'markersize': 7,
        'markeredgecolor': '#B2182B',  # 深红色边框
        'markeredgewidth': 1.2,
        'markerfacecolor': '#E41A1C',
        'linewidth': 1.0,
        'linestyle': 'None',      # 无连线
        'alpha': 1.0,
        'zorder': 8,
    },

    # --- 区间填充颜色（用于背景着色） ---
    'zone_normal': {
        'color': '#E8F4FD',       # 极浅蓝色 — 安全区间
        'alpha': 0.4,
        'label': '正常区间',
    },
    'zone_watch': {
        'color': '#FFF8E1',       # 极浅黄色 — 关注区间
        'alpha': 0.5,
        'label': '关注区间',
    },
    'zone_warning': {
        'color': '#FFF3E0',       # 极浅橙色 — 预警区间
        'alpha': 0.5,
        'label': '预警区间',
    },
    'zone_critical': {
        'color': '#FFEBEE',       # 极浅红色 — 危险区间
        'alpha': 0.5,
        'label': '异常区间',
    },
}

# 常用线型快捷访问字典
SPC_LINE_STYLES: Dict[str, str] = {
    'baseline': '-',     # 基准线：实线
    'target': '--',      # 目标线：虚线
    'control': '-',      # 控制限：实线
    'warning': '--',     # 预警限：虚线
    'watch': ':',        # 关注限：点线
}

# SPC 严重程度排序（从正常到异常）
SPC_SEVERITY_ORDER: List[str] = [
    'normal',      # Level 0: 在关注限内
    'watch',       # Level 1: 在关注限与预警限之间
    'warning',     # Level 2: 在预警限与控制限之间
    'anomaly',     # Level 3: 超出控制限
]


# ==================== 排版设置 ====================

FONT_FAMILY: str = _CJK_FONT           # 字体族（自动检测的 CJK 字体）
FONT_SIZE_TITLE: int = 14              # 标题字号
FONT_SIZE_LABEL: int = 12              # 轴标签字号
FONT_SIZE_TICK: int = 10               # 刻度标签字号
FONT_SIZE_LEGEND: int = 10             # 图例字号
FONT_SIZE_ANNOTATION: int = 9          # 注释文字字号

# ==================== 样式设置 ====================

DPI: int = 300                                    # 图像分辨率（DPI）
FIGURE_SIZE_DEFAULT: Tuple[float, float] = (8, 6)  # 默认图表尺寸（宽×高，英寸）
FIGURE_SIZE_WIDE: Tuple[float, float] = (12, 6)   # 宽幅图表尺寸
FIGURE_SIZE_SQUARE: Tuple[float, float] = (8, 8)  # 正方形图表尺寸

LINE_WIDTH: float = 1.5        # 默认线宽
MARKER_SIZE: float = 6         # 默认标记大小
GRID_ALPHA: float = 0.3        # 网格线透明度
GRID_COLOR: str = '#CCCCCC'    # 网格线颜色


def apply_academic_style() -> None:
    """
    将学术风格（Nature 期刊风格）全局应用到 matplotlib

    设置 matplotlib 的全局参数（rcParams），包括：
    - 字体：使用自动检测的 CJK 字体，设置各级别字号
    - 坐标轴：细边框、深色标签、隐藏顶部和右侧边框
    - 网格：低透明度灰色网格线（仅在显式启用时显示）
    - 线条：统一线宽和标记大小
    - 图形：白色背景、高 DPI、紧凑保存
    - 图例：带边框、半透明背景
    - PDF/SVG 输出：使用 TrueType 字体嵌入

    Returns:
        None
    """
    plt.rcParams.update({
        # 字体设置
        'font.family': FONT_FAMILY,
        'font.size': FONT_SIZE_TICK,
        'axes.titlesize': FONT_SIZE_TITLE,
        'axes.labelsize': FONT_SIZE_LABEL,
        'xtick.labelsize': FONT_SIZE_TICK,
        'ytick.labelsize': FONT_SIZE_TICK,
        'legend.fontsize': FONT_SIZE_LEGEND,

        # 坐标轴设置
        'axes.linewidth': 0.8,          # 坐标轴线宽
        'axes.edgecolor': '#333333',    # 坐标轴颜色
        'axes.labelcolor': '#333333',   # 标签颜色
        'axes.grid': False,             # 默认不显示网格（需显式启用）
        'axes.spines.top': False,       # 隐藏顶部边框
        'axes.spines.right': False,     # 隐藏右侧边框

        # 网格线设置（仅在显式启用时生效）
        'grid.alpha': GRID_ALPHA,
        'grid.color': GRID_COLOR,
        'grid.linestyle': '-',
        'grid.linewidth': 0.5,

        # 线条设置
        'lines.linewidth': LINE_WIDTH,
        'lines.markersize': MARKER_SIZE,

        # 图形设置
        'figure.dpi': DPI,
        'figure.facecolor': 'white',    # 白色背景
        'figure.edgecolor': 'none',     # 无边框
        'savefig.dpi': DPI,             # 保存时使用高 DPI
        'savefig.bbox': 'tight',        # 紧凑裁剪
        'savefig.pad_inches': 0.1,      # 保存时留白

        # 图例设置
        'legend.frameon': True,         # 显示图例边框
        'legend.framealpha': 0.9,       # 图例背景透明度
        'legend.edgecolor': '#CCCCCC',  # 图例边框颜色
        'legend.fancybox': False,       # 使用直角边框（非圆角）

        # PDF / SVG 输出设置（嵌入 TrueType 字体，确保跨平台兼容）
        'pdf.fonttype': 42,
        'ps.fonttype': 42,
    })


def get_color(index: int = 0) -> str:
    """
    从主调色板中获取单个颜色

    按索引获取颜色，当索引超出调色板长度时自动循环取余。

    Args:
        index (int): 颜色索引，从 0 开始。默认为 0

    Returns:
        str: 十六进制颜色字符串（如 '#377EB8'）

    示例：
        >>> get_color(0)  # 返回 '#377EB8'（深蓝）
        >>> get_color(10) # 返回 '#377EB8'（循环回第一个颜色）
    """
    return NATURE_COLORS[index % len(NATURE_COLORS)]


def get_colors(n: int) -> List[str]:
    """
    从扩展调色板中获取 n 个颜色

    按顺序返回 n 个颜色，当 n 超出扩展调色板长度时自动循环取余。

    Args:
        n (int): 需要的颜色数量

    Returns:
        List[str]: 包含 n 个十六进制颜色字符串的列表

    示例：
        >>> get_colors(3)  # 返回 ['#377EB8', '#FF7F00', '#4DAF4A']
    """
    return [EXTENDED_COLORS[i % len(EXTENDED_COLORS)] for i in range(n)]


def get_spc_color(indicator: str) -> str:
    """
    获取 SPC 指标的颜色值

    根据 SPC 指标名称返回对应的十六进制颜色字符串。

    Args:
        indicator (str): SPC 指标名称，支持以下值：
            - 参考线：'baseline', 'target'
            - 控制限：'control_upper', 'control_lower'
            - 预警限：'warning_upper', 'warning_lower'
            - 关注限：'watch_upper', 'watch_lower'
            - 数据点：'data_normal', 'data_warning', 'data_anomaly'
            - 区间：'zone_normal', 'zone_watch', 'zone_warning', 'zone_critical'

    Returns:
        str: 十六进制颜色字符串

    Raises:
        KeyError: 当指标名称不在预定义的 SPC_COLORS 字典中时抛出
    """
    return SPC_COLORS[indicator]['color']


def get_spc_style(indicator: str) -> Dict[str, Any]:
    """
    获取 SPC 指标的完整样式字典

    返回指定 SPC 指标的所有样式属性，包括颜色、线宽、线型、透明度、zorder 等。
    返回的是原始字典的浅拷贝，修改返回值不会影响全局配置。

    Args:
        indicator (str): SPC 指标名称（同 get_spc_color）

    Returns:
        Dict[str, Any]: 样式属性字典，可能包含的键：
            - color: 颜色
            - linewidth: 线宽
            - linestyle: 线型（'-', '--', ':'）
            - alpha: 透明度
            - zorder: 绘制层级
            - marker: 标记形状（数据点专用）
            - markersize: 标记大小（数据点专用）
            - label: 显示标签
    """
    return SPC_COLORS[indicator].copy()


def create_figure(
    figsize: Tuple[float, float] = FIGURE_SIZE_DEFAULT,
    dpi: int = DPI,
) -> Tuple[plt.Figure, plt.Axes]:
    """
    创建带有学术样式的图表画布

    先调用 apply_academic_style() 应用全局样式，
    然后创建一个 matplotlib Figure 和 Axes 对象。

    Args:
        figsize (Tuple[float, float]): 图表尺寸（宽×高，英寸），
            默认为 FIGURE_SIZE_DEFAULT (8, 6)
        dpi (int): 图像分辨率，默认为 DPI (300)

    Returns:
        Tuple[plt.Figure, plt.Axes]: 包含 Figure 和 Axes 对象的元组

    示例：
        >>> fig, ax = create_figure(figsize=(12, 6))
        >>> ax.plot([1, 2, 3], [4, 5, 6])
        >>> fig.savefig('chart.png')
    """
    apply_academic_style()
    fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    return fig, ax
