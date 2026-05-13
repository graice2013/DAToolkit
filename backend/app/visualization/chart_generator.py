"""
图表生成服务模块 (Chart Generator Service)

本模块负责为 DataMind 智能数据分析平台生成出版级学术风格的图表。
基于 matplotlib 绘图库，采用 Nature 期刊配色方案，支持多种分析类型的可视化输出。

支持的图表类型：
    - 基础分析图表：趋势分析、对比分析、分布分析、相关性分析、回归分析、聚类分析、描述性统计
    - SPC 控制图：统计过程控制图表，支持基准线、控制限、预警限、目标线等
    - 机器学习图表：分类模型评估、回归模型评估、聚类可视化、降维可视化、模型选择（网格搜索）

输出格式：
    支持 PNG、SVG、PDF 三种矢量/位图格式，DPI 默认 300，满足学术出版要求。

依赖：
    - matplotlib: 核心绘图库（使用 Agg 非交互式后端，适用于服务端渲染）
    - numpy: 数值计算
    - app.visualization.theme: 学术主题配色与样式配置
"""

import io
import os
import numpy as np
from typing import Optional, Tuple

import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端，适用于服务端无显示环境下的图像渲染

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from matplotlib.patches import Patch

# 从主题模块导入学术样式相关的配置和工具函数
from app.visualization.theme import (
    apply_academic_style,  # 应用全局学术样式
    get_color,             # 获取单个调色板颜色
    get_colors,            # 获取多个调色板颜色
    create_figure,         # 创建带学术样式的图表画布
    DIVERGING_COLORS,      # 发散型配色（用于相关性矩阵等）
    FONT_SIZE_ANNOTATION,  # 注释文字大小
    FIGURE_SIZE_DEFAULT,   # 默认图表尺寸 (8x6)
    FIGURE_SIZE_WIDE,      # 宽幅图表尺寸 (12x6)
    FIGURE_SIZE_SQUARE,    # 正方形图表尺寸 (8x8)
    SPC_COLORS,            # SPC 统计过程控制语义颜色配置
    get_spc_style,         # 获取 SPC 指标线的完整样式字典
    get_spc_color,         # 获取 SPC 指标线的颜色值
)


class ChartGenerator:
    """
    学术风格图表生成器

    提供静态方法，根据不同的分析类型和结果数据生成对应的学术风格图表。
    所有方法均为静态方法，无需实例化即可调用。

    主要方法：
        - generate_chart(): 通用图表生成入口，根据分析类型自动分派到对应的生成方法
        - generate_spc_chart(): 生成 SPC 统计过程控制图
    """

    @staticmethod
    def generate_chart(
        analysis_type: str,
        result: dict,
        output_format: str = 'png',
    ) -> Optional[bytes]:
        """
        通用图表生成入口方法

        根据分析类型自动选择对应的图表生成方法，将结果数据渲染为图表图像。

        Args:
            analysis_type (str): 分析类型标识符，支持以下值：
                - 'trend': 趋势分析折线图
                - 'comparison': 对比分析柱状图
                - 'distribution': 分布分析直方图
                - 'correlation': 相关性分析热力图
                - 'regression': 回归分析散点图
                - 'clustering': 聚类分析柱状图
                - 'descriptive_stats': 描述性统计概览图
                - 'sklearn_classification': 分类模型评估图
                - 'sklearn_regression': 回归模型评估图
                - 'sklearn_clustering': 聚类模型散点图
                - 'sklearn_dimensionality_reduction': 降维可视化散点图
                - 'sklearn_model_selection': 模型选择网格搜索结果图
            result (dict): 分析结果字典，包含图表所需的数据字段（如 x_data, series, stats 等）
            output_format (str): 输出图像格式，支持 'png'、'svg'、'pdf'，默认为 'png'

        Returns:
            Optional[bytes]: 成功时返回图表图像的字节数据；失败时返回 None
        """
        # 检查结果是否有效，如果结果为空或包含错误信息则直接返回
        if not result or 'error' in result:
            return None

        # 分析类型到对应生成方法的映射表
        generators = {
            'trend': ChartGenerator._trend_chart,
            'comparison': ChartGenerator._comparison_chart,
            'distribution': ChartGenerator._distribution_chart,
            'correlation': ChartGenerator._correlation_chart,
            'regression': ChartGenerator._regression_chart,
            'clustering': ChartGenerator._clustering_chart,
            'descriptive_stats': ChartGenerator._descriptive_stats_chart,
            'sklearn_classification': ChartGenerator._classification_chart,
            'sklearn_regression': ChartGenerator._regression_ml_chart,
            'sklearn_clustering': ChartGenerator._clustering_ml_chart,
            'sklearn_dimensionality_reduction': ChartGenerator._dimensionality_reduction_chart,
            'sklearn_model_selection': ChartGenerator._model_selection_chart,
        }

        # 根据分析类型获取对应的生成方法
        generator = generators.get(analysis_type)
        if not generator:
            return None

        try:
            # 调用对应的生成方法获取 matplotlib Figure 对象
            fig = generator(result)
            if fig is None:
                return None

            # 将图表写入内存字节流
            buf = io.BytesIO()
            fig.savefig(buf, format=output_format, dpi=300, bbox_inches='tight')
            plt.close(fig)  # 关闭图形以释放内存
            buf.seek(0)     # 将指针重置到字节流开头
            return buf.getvalue()  # 返回图像字节数据
        except Exception as e:
            plt.close('all')  # 出错时关闭所有图形，防止内存泄漏
            return None

    # ==================== 基础分析图表 ====================

    @staticmethod
    def _trend_chart(result: dict) -> plt.Figure:
        """
        生成趋势分析折线图

        绘制多条时间序列数据的折线图，并在右上角标注趋势方向和均值。

        Args:
            result (dict): 分析结果字典，需包含以下字段：
                - x_data (list): X 轴数据（类别标签）
                - series (list[dict]): 数据系列列表，每个系列包含 'name' 和 'data' 字段
                - stats (dict): 统计信息，包含 'trend'（趋势方向）和 'average'（均值）

        Returns:
            plt.Figure: 生成的 matplotlib 图表对象
        """
        fig, ax = create_figure(figsize=FIGURE_SIZE_WIDE)

        x_data = result.get('x_data', [])     # X 轴类别数据
        series = result.get('series', [])     # 数据系列列表
        stats = result.get('stats', {})       # 统计信息

        # 遍历每个数据系列，绘制折线图（带圆形标记，白色填充）
        for i, s in enumerate(series):
            color = get_color(i)  # 从调色板获取颜色
            ax.plot(x_data, s['data'], '-o', color=color, label=s['name'],
                    linewidth=1.8, markersize=5, markerfacecolor='white',
                    markeredgewidth=1.5, markeredgecolor=color)

        # 添加趋势标注信息（趋势方向 + 均值）
        trend = stats.get('trend', '')
        avg = stats.get('average', 0)
        trend_text = '↑ Positive' if trend == 'positive' else '↓ Negative'
        trend_color = '#4DAF4A' if trend == 'positive' else '#E41A1C'  # 上涨绿色，下跌红色
        ax.annotate(
            f'Trend: {trend_text}\nMean: {avg:.2f}',
            xy=(0.98, 0.95), xycoords='axes fraction',
            fontsize=FONT_SIZE_ANNOTATION, ha='right', va='top',
            bbox=dict(boxstyle='round,pad=0.4', facecolor='white',
                      edgecolor=trend_color, alpha=0.9),
            color=trend_color, fontweight='bold',
        )

        ax.set_xlabel('Category')   # X 轴标签
        ax.set_ylabel('Value')      # Y 轴标签
        ax.set_title('Trend Analysis', fontweight='bold', pad=15)  # 图表标题
        ax.legend(frameon=True, edgecolor='#CCCCCC')  # 显示图例
        ax.grid(True, alpha=0.3, linestyle='-')       # 显示网格线
        fig.tight_layout()  # 自动调整布局防止元素重叠
        return fig

    # ==================== SPC 统计过程控制图 ====================

    @staticmethod
    def generate_spc_chart(
        data: list,
        baseline: float,
        ucl: float = None,
        lcl: float = None,
        uwl: float = None,
        lwl: float = None,
        target: float = None,
        x_labels: list = None,
        title: str = 'SPC Control Chart',
        ylabel: str = 'Value',
        show_zones: bool = True,
        output_format: str = 'png',
    ) -> Optional[bytes]:
        """
        生成 SPC（统计过程控制）控制图

        根据给定的基准线和控制限，自动将每个数据点分类为正常/预警/异常，
        并应用对应的 SPC 语义颜色和标记样式进行可视化。

        Args:
            data (list): 观测值列表
            baseline (float): 中心线（CL）值，即过程基准
            ucl (float, optional): 控制上限（UCL）。为 None 时自动计算为 baseline + 3σ
            lcl (float, optional): 控制下限（LCL）。为 None 时自动计算为 baseline - 3σ
            uwl (float, optional): 预警上限（UWL）。为 None 时自动计算为 baseline + 2σ
            lwl (float, optional): 预警下限（LWL）。为 None 时自动计算为 baseline - 2σ
            target (float, optional): 目标线值。为 None 时不绘制目标线
            x_labels (list, optional): X 轴标签列表。为 None 时使用序号
            title (str): 图表标题，默认为 'SPC Control Chart'
            ylabel (str): Y 轴标签，默认为 'Value'
            show_zones (bool): 是否绘制彩色区间背景，默认为 True
            output_format (str): 输出图像格式，支持 'png'、'svg'、'pdf'，默认为 'png'

        Returns:
            Optional[bytes]: 成功时返回图表图像的字节数据；失败时返回 None
        """
        try:
            # 调用内部方法构建 SPC 图表
            fig = ChartGenerator._build_spc_chart(
                data=data, baseline=baseline,
                ucl=ucl, lcl=lcl, uwl=uwl, lwl=lwl, target=target,
                x_labels=x_labels, title=title, ylabel=ylabel,
                show_zones=show_zones,
            )
            if fig is None:
                return None

            # 将图表渲染为图像字节流
            buf = io.BytesIO()
            fig.savefig(buf, format=output_format, dpi=300, bbox_inches='tight')
            plt.close(fig)
            buf.seek(0)
            return buf.getvalue()
        except Exception:
            plt.close('all')  # 异常时关闭所有图形，防止内存泄漏
            return None

    @staticmethod
    def _build_spc_chart(
        data: list,
        baseline: float,
        ucl: float = None,
        lcl: float = None,
        uwl: float = None,
        lwl: float = None,
        target: float = None,
        x_labels: list = None,
        title: str = 'SPC Control Chart',
        ylabel: str = 'Value',
        show_zones: bool = True,
    ) -> Optional[plt.Figure]:
        """
        构建 SPC 控制图的 matplotlib Figure 对象（内部方法）

        实现完整的 SPC 控制图绘制逻辑，包括：
        1. 自动计算未提供的控制限（基于 ±3σ / ±2σ / ±1σ）
        2. 绘制彩色区间背景（正常/关注/预警/异常）
        3. 绘制基准线、目标线、控制限、预警限等参考线
        4. 对数据点进行分类并使用不同样式绘制
        5. 标注异常点的具体数值
        6. 显示汇总统计信息（样本数、标准差、Cpk 过程能力指数）

        Args:
            data (list): 观测值列表
            baseline (float): 中心线（CL）值
            ucl (float, optional): 控制上限
            lcl (float, optional): 控制下限
            uwl (float, optional): 预警上限
            lwl (float, optional): 预警下限
            target (float, optional): 目标线值
            x_labels (list, optional): X 轴标签
            title (str): 图表标题
            ylabel (str): Y 轴标签
            show_zones (bool): 是否绘制区间背景

        Returns:
            Optional[plt.Figure]: 生成的图表对象；数据为空时返回 None
        """
        if not data:
            return None

        data = np.array(data, dtype=float)  # 转换为 numpy 浮点数组
        n = len(data)
        x = np.arange(n)  # X 轴索引

        # 如果未提供控制限，则根据数据标准差自动计算
        sigma = np.std(data, ddof=1) if n > 1 else 1.0  # 使用样本标准差（Bessel 校正）
        if ucl is None:
            ucl = baseline + 3 * sigma  # 控制上限 = 基准线 + 3σ
        if lcl is None:
            lcl = baseline - 3 * sigma  # 控制下限 = 基准线 - 3σ
        if uwl is None:
            uwl = baseline + 2 * sigma  # 预警上限 = 基准线 + 2σ
        if lwl is None:
            lwl = baseline - 2 * sigma  # 预警下限 = 基准线 - 2σ

        fig, ax = create_figure(figsize=FIGURE_SIZE_WIDE)

        # --- 绘制区间背景（从外到内分层） ---
        if show_zones:
            # 计算 Y 轴范围，确保背景覆盖所有数据点
            y_min = min(data.min(), lcl) - sigma * 0.5
            y_max = max(data.max(), ucl) + sigma * 0.5

            # 异常区间（超出控制限的区域）- 浅红色背景
            ax.axhspan(ucl, y_max, color=get_spc_color('zone_critical'),
                       alpha=SPC_COLORS['zone_critical']['alpha'], zorder=0)
            ax.axhspan(y_min, lcl, color=get_spc_color('zone_critical'),
                       alpha=SPC_COLORS['zone_critical']['alpha'], zorder=0)

            # 预警区间（预警限与控制限之间）- 浅橙色背景
            ax.axhspan(uwl, ucl, color=get_spc_color('zone_warning'),
                       alpha=SPC_COLORS['zone_warning']['alpha'], zorder=0)
            ax.axhspan(lcl, lwl, color=get_spc_color('zone_warning'),
                       alpha=SPC_COLORS['zone_warning']['alpha'], zorder=0)

            # 关注区间（±1σ 到 ±2σ 之间）- 浅黄色背景
            watch_upper = baseline + 1 * sigma
            watch_lower = baseline - 1 * sigma
            ax.axhspan(watch_upper, uwl, color=get_spc_color('zone_watch'),
                       alpha=SPC_COLORS['zone_watch']['alpha'], zorder=0)
            ax.axhspan(lwl, watch_lower, color=get_spc_color('zone_watch'),
                       alpha=SPC_COLORS['zone_watch']['alpha'], zorder=0)

            # 正常区间（±1σ 以内）- 浅蓝色背景
            ax.axhspan(watch_lower, watch_upper, color=get_spc_color('zone_normal'),
                       alpha=SPC_COLORS['zone_normal']['alpha'], zorder=0)

        # --- 绘制参考线 ---
        # 基准线（CL）- 深色实线
        bl_style = get_spc_style('baseline')
        ax.axhline(baseline, color=bl_style['color'], linewidth=bl_style['linewidth'],
                   linestyle=bl_style['linestyle'], alpha=bl_style['alpha'],
                   zorder=bl_style['zorder'], label=bl_style['label'])

        # 目标线（可选）- 蓝色虚线
        if target is not None:
            tgt_style = get_spc_style('target')
            ax.axhline(target, color=tgt_style['color'], linewidth=tgt_style['linewidth'],
                       linestyle=tgt_style['linestyle'], alpha=tgt_style['alpha'],
                       zorder=tgt_style['zorder'], label=tgt_style['label'])

        # 控制限（UCL / LCL）- 红色实线，表示硬性边界
        ucl_style = get_spc_style('control_upper')
        ax.axhline(ucl, color=ucl_style['color'], linewidth=ucl_style['linewidth'],
                   linestyle=ucl_style['linestyle'], alpha=ucl_style['alpha'],
                   zorder=ucl_style['zorder'], label=f"UCL = {ucl:.2f}")
        lcl_style = get_spc_style('control_lower')
        ax.axhline(lcl, color=lcl_style['color'], linewidth=lcl_style['linewidth'],
                   linestyle=lcl_style['linestyle'], alpha=lcl_style['alpha'],
                   zorder=lcl_style['zorder'], label=f"LCL = {lcl:.2f}")

        # 预警限（UWL / LWL）- 橙色虚线，表示软性边界
        uwl_style = get_spc_style('warning_upper')
        ax.axhline(uwl, color=uwl_style['color'], linewidth=uwl_style['linewidth'],
                   linestyle=uwl_style['linestyle'], alpha=uwl_style['alpha'],
                   zorder=uwl_style['zorder'], label=f"UWL = {uwl:.2f}")
        lwl_style = get_spc_style('warning_lower')
        ax.axhline(lwl, color=lwl_style['color'], linewidth=lwl_style['linewidth'],
                   linestyle=lwl_style['linestyle'], alpha=lwl_style['alpha'],
                   zorder=lwl_style['zorder'], label=f"LWL = {lwl:.2f}")

        # --- 对数据点进行分类并绘制 ---
        normal_x, normal_y = [], []       # 正常点（在预警限内）
        warning_x, warning_y = [], []     # 预警点（在预警限与控制限之间）
        anomaly_x, anomaly_y = [], []     # 异常点（超出控制限）

        for i, val in enumerate(data):
            if val > ucl or val < lcl:
                # 超出控制限 → 异常点
                anomaly_x.append(i)
                anomaly_y.append(val)
            elif val > uwl or val < lwl:
                # 超出预警限但在控制限内 → 预警点
                warning_x.append(i)
                warning_y.append(val)
            else:
                # 在预警限内 → 正常点
                normal_x.append(i)
                normal_y.append(val)

        # 绘制正常数据点（折线 + 圆形标记）
        norm_style = get_spc_style('data_normal')
        if normal_x:
            ax.plot(normal_x, normal_y, color=norm_style['color'],
                    marker=norm_style['marker'], markersize=norm_style['markersize'],
                    linewidth=norm_style['linewidth'], linestyle=norm_style['linestyle'],
                    alpha=norm_style['alpha'], zorder=norm_style['zorder'])

        # 绘制预警数据点（方形标记，无连线）
        warn_style = get_spc_style('data_warning')
        if warning_x:
            ax.scatter(warning_x, warning_y, color=warn_style['color'],
                       marker=warn_style['marker'], s=warn_style['markersize'] ** 2,
                       alpha=warn_style['alpha'], zorder=warn_style['zorder'],
                       label=f'Warning (n={len(warning_x)})')

        # 绘制异常数据点（菱形标记，带边框，高可见性）
        anom_style = get_spc_style('data_anomaly')
        if anomaly_x:
            ax.scatter(anomaly_x, anomaly_y, color=anom_style['color'],
                       marker=anom_style['marker'], s=anom_style['markersize'] ** 2,
                       edgecolors=anom_style.get('markeredgecolor', anom_style['color']),
                       linewidths=anom_style.get('markeredgewidth', 1),
                       alpha=anom_style['alpha'], zorder=anom_style['zorder'],
                       label=f'Anomaly (n={len(anomaly_x)})')

            # 为每个异常点标注具体数值
            for xi, yi in zip(anomaly_x, anomaly_y):
                offset = 12 if yi > baseline else -16  # 根据位置调整标注偏移方向
                ax.annotate(f'{yi:.1f}', (xi, yi), textcoords='offset points',
                            xytext=(0, offset), fontsize=7, ha='center',
                            color='#E41A1C', fontweight='bold')

        # --- 汇总统计信息标注 ---
        n_anomaly = len(anomaly_x)   # 异常点数量
        n_warning = len(warning_x)   # 预警点数量
        n_normal = len(normal_x)     # 正常点数量
        # 计算 Cpk 过程能力指数（取上下限中较小者）
        cpk = min((ucl - baseline) / (6 * sigma), (baseline - lcl) / (6 * sigma)) if sigma > 0 else 0

        stats_text = (
            f"n = {n}  |  σ = {sigma:.2f}\n"
            f"正常: {n_normal}  预警: {n_warning}  异常: {n_anomaly}\n"
            f"Cpk ≈ {cpk:.2f}"
        )
        ax.annotate(
            stats_text, xy=(0.98, 0.02), xycoords='axes fraction',
            fontsize=FONT_SIZE_ANNOTATION, ha='right', va='bottom', family='monospace',
            bbox=dict(boxstyle='round,pad=0.4', facecolor='white',
                      edgecolor='#CCCCCC', alpha=0.95),
        )

        # --- 坐标轴格式设置 ---
        if x_labels and len(x_labels) == n:
            # 使用自定义标签
            ax.set_xticks(x)
            ax.set_xticklabels(x_labels, rotation=30, ha='right', fontsize=FONT_SIZE_ANNOTATION)
        else:
            # 使用默认序号标签
            ax.set_xticks(x)
            ax.set_xticklabels([str(i + 1) for i in x], fontsize=FONT_SIZE_ANNOTATION)

        ax.set_xlabel('Observation')  # X 轴标签
        ax.set_ylabel(ylabel)         # Y 轴标签
        ax.set_title(title, fontweight='bold', pad=15)  # 图表标题

        # 图例放置在左上角，分两列显示，避免遮挡数据
        ax.legend(
            frameon=True, edgecolor='#CCCCCC',
            fontsize=max(7, FONT_SIZE_ANNOTATION - 1),
            loc='upper left', ncol=2,
            columnspacing=1.0, handlelength=2.5,
        )

        ax.grid(True, alpha=0.2, linestyle='-', zorder=0)  # 显示淡色网格线
        fig.tight_layout()
        return fig

    # ==================== General-Purpose Charts ====================

    @staticmethod
    def generate_general_chart(
        chart_type: str,
        data: dict,
        output_format: str = 'png',
    ) -> Optional[bytes]:
        """
        Generate a general-purpose chart (not tied to a specific analysis type).

        Args:
            chart_type: One of 'pie', 'bar', 'grouped_bar', 'stacked_bar',
                        'dual_axis', 'quadrant'.
            data: Chart data dictionary (structure varies by chart type).
            output_format: 'png', 'svg', or 'pdf'.

        Returns:
            Image bytes or None on failure.
        """
        builders = {
            'pie': ChartGenerator._gen_pie,
            'bar': ChartGenerator._gen_bar,
            'grouped_bar': ChartGenerator._gen_grouped_bar,
            'stacked_bar': ChartGenerator._gen_stacked_bar,
            'dual_axis': ChartGenerator._gen_dual_axis,
            'quadrant': ChartGenerator._gen_quadrant,
        }
        builder = builders.get(chart_type)
        if not builder:
            return None
        try:
            fig = builder(data)
            if fig is None:
                return None
            buf = io.BytesIO()
            fig.savefig(buf, format=output_format, dpi=300, bbox_inches='tight')
            plt.close(fig)
            buf.seek(0)
            return buf.getvalue()
        except Exception:
            plt.close('all')
            return None

    # ---------- Pie Chart ----------

    @staticmethod
    def _gen_pie(data: dict) -> Optional[plt.Figure]:
        """Pie / donut chart."""
        labels = data.get('labels', [])
        values = data.get('values', [])
        title = data.get('title', 'Pie Chart')
        donut = data.get('donut', False)
        show_pct = data.get('show_percentage', True)
        show_legend = data.get('show_legend', True)

        if not labels or not values or len(labels) != len(values):
            return None

        fig, ax = create_figure(figsize=FIGURE_SIZE_DEFAULT)
        colors = get_colors(len(labels))

        explode = [0.03] * len(labels)  # slight separation

        wedges, texts, autotexts = ax.pie(
            values, labels=None if show_legend else labels,
            colors=colors, autopct='%1.1f%%' if show_pct else None,
            startangle=90, explode=explode,
            wedgeprops=dict(width=0.5 if donut else 1, edgecolor='white', linewidth=1.5),
            pctdistance=0.75 if donut else 0.6,
        )

        for t in autotexts:
            t.set_fontsize(FONT_SIZE_ANNOTATION)
            t.set_fontweight('bold')

        if show_legend:
            ax.legend(wedges, labels, title='Categories', loc='center left',
                      bbox_to_anchor=(1, 0, 0.5, 1), frameon=True, edgecolor='#CCCCCC')

        # Add total in center for donut
        if donut:
            total = sum(values)
            ax.text(0, 0, f'{total:,.0f}', ha='center', va='center',
                    fontsize=14, fontweight='bold', color='#333333')

        ax.set_title(title, fontweight='bold', pad=15)
        fig.tight_layout()
        return fig

    # ---------- Bar Chart ----------

    @staticmethod
    def _gen_bar(data: dict) -> Optional[plt.Figure]:
        """Simple vertical bar chart."""
        categories = data.get('categories', [])
        values = data.get('values', [])
        title = data.get('title', 'Bar Chart')
        xlabel = data.get('xlabel', '')
        ylabel = data.get('ylabel', '')
        horizontal = data.get('horizontal', False)
        show_values = data.get('show_values', True)
        color = data.get('color', None)

        if not categories or not values:
            return None

        fig, ax = create_figure(figsize=FIGURE_SIZE_WIDE if not horizontal else FIGURE_SIZE_DEFAULT)
        bar_color = color or get_color(0)

        if horizontal:
            bars = ax.barh(categories, values, color=bar_color, edgecolor='white',
                           linewidth=0.8, height=0.6)
            if show_values:
                for bar, val in zip(bars, values):
                    ax.text(bar.get_width() + max(values) * 0.01, bar.get_y() + bar.get_height() / 2,
                            f'{val:,.1f}', ha='left', va='center',
                            fontsize=FONT_SIZE_ANNOTATION, fontweight='bold', color='#333333')
        else:
            bars = ax.bar(range(len(categories)), values, color=bar_color, edgecolor='white',
                          linewidth=0.8, width=0.6)
            if show_values:
                for bar, val in zip(bars, values):
                    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + max(values) * 0.01,
                            f'{val:,.1f}', ha='center', va='bottom',
                            fontsize=FONT_SIZE_ANNOTATION, fontweight='bold', color='#333333')
            ax.set_xticks(range(len(categories)))
            ax.set_xticklabels(categories, rotation=30, ha='right', fontsize=FONT_SIZE_ANNOTATION)

        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.set_title(title, fontweight='bold', pad=15)
        ax.grid(True, axis='y' if not horizontal else 'x', alpha=0.3, linestyle='-')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        fig.tight_layout()
        return fig

    # ---------- Grouped Bar Chart ----------

    @staticmethod
    def _gen_grouped_bar(data: dict) -> Optional[plt.Figure]:
        """Grouped (clustered) bar chart for multi-series comparison."""
        categories = data.get('categories', [])
        series = data.get('series', [])  # list of {name, values}
        title = data.get('title', 'Grouped Bar Chart')
        xlabel = data.get('xlabel', '')
        ylabel = data.get('ylabel', '')
        show_legend = data.get('show_legend', True)
        show_values = data.get('show_values', False)

        if not categories or not series:
            return None

        fig, ax = create_figure(figsize=FIGURE_SIZE_WIDE)
        n_cats = len(categories)
        n_series = len(series)
        bar_width = 0.8 / n_series
        colors = get_colors(n_series)

        for i, s in enumerate(series):
            offset = (i - n_series / 2 + 0.5) * bar_width
            vals = s['values'][:n_cats]
            x = np.arange(n_cats) + offset
            bars = ax.bar(x, vals, width=bar_width * 0.9, color=colors[i],
                          edgecolor='white', linewidth=0.8, label=s['name'])

            if show_values:
                for bar, val in zip(bars, vals):
                    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(),
                            f'{val:,.1f}', ha='center', va='bottom',
                            fontsize=max(6, FONT_SIZE_ANNOTATION - 1), color='#333333')

        ax.set_xticks(np.arange(n_cats))
        ax.set_xticklabels(categories, rotation=30, ha='right', fontsize=FONT_SIZE_ANNOTATION)
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.set_title(title, fontweight='bold', pad=15)
        if show_legend:
            ax.legend(frameon=True, edgecolor='#CCCCCC')
        ax.grid(True, axis='y', alpha=0.3, linestyle='-')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        fig.tight_layout()
        return fig

    # ---------- Stacked Bar Chart ----------

    @staticmethod
    def _gen_stacked_bar(data: dict) -> Optional[plt.Figure]:
        """Stacked bar chart for part-to-whole comparison."""
        categories = data.get('categories', [])
        series = data.get('series', [])  # list of {name, values}
        title = data.get('title', 'Stacked Bar Chart')
        xlabel = data.get('xlabel', '')
        ylabel = data.get('ylabel', '')
        show_legend = data.get('show_legend', True)
        show_total = data.get('show_total', True)
        horizontal = data.get('horizontal', False)

        if not categories or not series:
            return None

        fig, ax = create_figure(figsize=FIGURE_SIZE_WIDE if not horizontal else FIGURE_SIZE_DEFAULT)
        n_cats = len(categories)
        colors = get_colors(len(series))

        bottom = np.zeros(n_cats)
        for i, s in enumerate(series):
            vals = s['values'][:n_cats]
            if horizontal:
                ax.barh(categories, vals, left=bottom, color=colors[i],
                        edgecolor='white', linewidth=0.8, label=s['name'], height=0.6)
            else:
                ax.bar(range(n_cats), vals, bottom=bottom, color=colors[i],
                        edgecolor='white', linewidth=0.8, label=s['name'], width=0.6)
            bottom += np.array(vals)

        if show_total:
            for j, total in enumerate(bottom):
                if horizontal:
                    ax.text(total + max(bottom) * 0.01, j, f'{total:,.0f}',
                            va='center', fontsize=FONT_SIZE_ANNOTATION, fontweight='bold', color='#333333')
                else:
                    ax.text(j, total + max(bottom) * 0.01, f'{total:,.0f}',
                            ha='center', va='bottom',
                            fontsize=FONT_SIZE_ANNOTATION, fontweight='bold', color='#333333')

        if not horizontal:
            ax.set_xticks(range(n_cats))
            ax.set_xticklabels(categories, rotation=30, ha='right', fontsize=FONT_SIZE_ANNOTATION)

        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.set_title(title, fontweight='bold', pad=15)
        if show_legend:
            ax.legend(frameon=True, edgecolor='#CCCCCC')
        ax.grid(True, axis='y' if not horizontal else 'x', alpha=0.3, linestyle='-')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        fig.tight_layout()
        return fig

    # ---------- Dual-Axis Chart ----------

    @staticmethod
    def _gen_dual_axis(data: dict) -> Optional[plt.Figure]:
        """Dual Y-axis chart (bar + line combination)."""
        categories = data.get('categories', [])
        bar_values = data.get('bar_values', [])
        line_values = data.get('line_values', [])
        title = data.get('title', 'Dual-Axis Chart')
        xlabel = data.get('xlabel', '')
        bar_label = data.get('bar_label', 'Bar')
        line_label = data.get('line_label', 'Line')
        bar_color = data.get('bar_color', None)
        line_color = data.get('line_color', None)

        if not categories or not bar_values or not line_values:
            return None

        fig, ax1 = create_figure(figsize=FIGURE_SIZE_WIDE)
        ax2 = ax1.twinx()

        bc = bar_color or get_color(0)
        lc = line_color or '#E41A1C'

        # Bar on left axis
        bars = ax1.bar(range(len(categories)), bar_values, color=bc, edgecolor='white',
                        linewidth=0.8, width=0.5, alpha=0.8, label=bar_label)

        # Line on right axis
        ax2.plot(range(len(categories)), line_values, '-o', color=lc, linewidth=2,
                  markersize=6, markerfacecolor='white', markeredgewidth=1.5,
                  markeredgecolor=lc, label=line_label)

        ax1.set_xlabel(xlabel)
        ax1.set_ylabel(bar_label, color=bc)
        ax2.set_ylabel(line_label, color=lc)

        ax1.tick_params(axis='y', labelcolor=bc)
        ax2.tick_params(axis='y', labelcolor=lc)

        ax1.set_xticks(range(len(categories)))
        ax1.set_xticklabels(categories, rotation=30, ha='right', fontsize=FONT_SIZE_ANNOTATION)

        ax1.set_title(title, fontweight='bold', pad=15)

        # Combined legend
        lines1, labels1 = ax1.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax1.legend(lines1 + lines2, labels1 + labels2, frameon=True,
                   edgecolor='#CCCCCC', loc='upper left')

        ax1.grid(True, axis='y', alpha=0.2, linestyle='-')
        ax1.spines['top'].set_visible(False)
        ax2.spines['top'].set_visible(False)
        fig.tight_layout()
        return fig

    # ---------- Quadrant Chart ----------

    @staticmethod
    def _gen_quadrant(data: dict) -> Optional[plt.Figure]:
        """Four-quadrant scatter chart (e.g., BCG matrix, risk-value plot)."""
        points = data.get('points', [])  # list of {x, y, label, size, color}
        title = data.get('title', 'Quadrant Chart')
        xlabel = data.get('xlabel', '')
        ylabel = data.get('ylabel', '')
        x_threshold = data.get('x_threshold', 0)
        y_threshold = data.get('y_threshold', 0)
        quadrant_labels = data.get('quadrant_labels', {
            'tl': 'Top-Left', 'tr': 'Top-Right',
            'bl': 'Bottom-Left', 'br': 'Bottom-Right',
        })

        if not points:
            return None

        fig, ax = create_figure(figsize=FIGURE_SIZE_SQUARE)

        xs = [p['x'] for p in points]
        ys = [p['y'] for p in points]

        # Determine axis limits with padding
        x_min, x_max = min(xs), max(xs)
        y_min, y_max = min(ys), max(ys)
        x_pad = (x_max - x_min) * 0.15
        y_pad = (y_max - y_min) * 0.15
        ax.set_xlim(x_min - x_pad, x_max + x_pad)
        ax.set_ylim(y_min - y_pad, y_max + y_pad)

        # Draw quadrant background shading
        zone_colors = ['#E8F4FD', '#FFF3E0', '#E8F4FD', '#FFF3E0']
        ax.axhspan(y_threshold, y_max + y_pad, xmin=0, xmax=0.5,
                    facecolor='#E8F4FD', alpha=0.3, zorder=0)
        ax.axhspan(y_threshold, y_max + y_pad, xmin=0.5, xmax=1,
                    facecolor='#FFF3E0', alpha=0.3, zorder=0)
        ax.axhspan(y_min - y_pad, y_threshold, xmin=0, xmax=0.5,
                    facecolor='#FFF3E0', alpha=0.3, zorder=0)
        ax.axhspan(y_min - y_pad, y_threshold, xmin=0.5, xmax=1,
                    facecolor='#E8F4FD', alpha=0.3, zorder=0)

        # Draw threshold lines
        ax.axhline(y=y_threshold, color='#666666', linewidth=1.2, linestyle='--', zorder=1)
        ax.axvline(x=x_threshold, color='#666666', linewidth=1.2, linestyle='--', zorder=1)

        # Plot points
        colors = get_colors(len(points))
        for i, p in enumerate(points):
            c = p.get('color', colors[i % len(colors)])
            s = p.get('size', 80)
            ax.scatter(p['x'], p['y'], c=c, s=s, alpha=0.8,
                       edgecolors='white', linewidth=0.8, zorder=3)
            label = p.get('label', '')
            if label:
                ax.annotate(label, (p['x'], p['y']),
                            textcoords='offset points', xytext=(6, 6),
                            fontsize=FONT_SIZE_ANNOTATION, color='#333333',
                            fontweight='bold', zorder=4)

        # Quadrant labels
        xlim = ax.get_xlim()
        ylim = ax.get_ylim()
        label_offset_x = (xlim[1] - xlim[0]) * 0.05
        label_offset_y = (ylim[1] - ylim[0]) * 0.05
        label_alpha = 0.5
        label_size = FONT_SIZE_ANNOTATION + 2

        if 'tl' in quadrant_labels:
            ax.text(xlim[0] + label_offset_x, ylim[1] - label_offset_y,
                    quadrant_labels['tl'], fontsize=label_size, color='#666666',
                    alpha=label_alpha, fontweight='bold', ha='left', va='top')
        if 'tr' in quadrant_labels:
            ax.text(xlim[1] - label_offset_x, ylim[1] - label_offset_y,
                    quadrant_labels['tr'], fontsize=label_size, color='#666666',
                    alpha=label_alpha, fontweight='bold', ha='right', va='top')
        if 'bl' in quadrant_labels:
            ax.text(xlim[0] + label_offset_x, ylim[0] + label_offset_y,
                    quadrant_labels['bl'], fontsize=label_size, color='#666666',
                    alpha=label_alpha, fontweight='bold', ha='left', va='bottom')
        if 'br' in quadrant_labels:
            ax.text(xlim[1] - label_offset_x, ylim[0] + label_offset_y,
                    quadrant_labels['br'], fontsize=label_size, color='#666666',
                    alpha=label_alpha, fontweight='bold', ha='right', va='bottom')

        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.set_title(title, fontweight='bold', pad=15)
        ax.grid(True, alpha=0.15, linestyle='-', zorder=0)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        fig.tight_layout()
        return fig

    @staticmethod
    def _comparison_chart(result: dict) -> plt.Figure:
        """
        生成对比分析柱状图

        绘制各类别的数值对比柱状图，并在柱体顶部标注数值，底部显示统计摘要。

        Args:
            result (dict): 分析结果字典，需包含：
                - categories (list): 类别名称列表
                - values (list): 对应的数值列表
                - comparison (dict): 对比统计信息（max, min, average）

        Returns:
            plt.Figure: 生成的图表对象
        """
        fig, ax = create_figure(figsize=FIGURE_SIZE_WIDE)

        categories = result.get('categories', [])  # 类别名称
        values = result.get('values', [])           # 数值列表
        comparison = result.get('comparison', {})   # 对比统计信息

        colors = get_colors(len(categories))  # 为每个类别分配颜色
        bars = ax.bar(range(len(categories)), values, color=colors,
                      edgecolor='white', linewidth=0.8, width=0.65)

        # 在每个柱体顶部标注数值
        for bar, val in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + max(values) * 0.01,
                    f'{val:.1f}', ha='center', va='bottom', fontsize=FONT_SIZE_ANNOTATION,
                    fontweight='bold', color='#333333')

        ax.set_xticks(range(len(categories)))
        ax.set_xticklabels(categories, rotation=30, ha='right')  # X 轴标签旋转 30 度
        ax.set_ylabel('Value')
        ax.set_title('Comparison Analysis', fontweight='bold', pad=15)

        # 在图表底部添加统计摘要（最大值、最小值、平均值）
        stats_text = (f'Max: {comparison.get("max", 0):.1f}  |  '
                      f'Min: {comparison.get("min", 0):.1f}  |  '
                      f'Avg: {comparison.get("average", 0):.1f}')
        ax.annotate(
            stats_text, xy=(0.5, -0.22), xycoords='axes fraction',
            fontsize=FONT_SIZE_ANNOTATION, ha='center', va='top',
            bbox=dict(boxstyle='round,pad=0.4', facecolor='#F5F5F5',
                      edgecolor='#CCCCCC', alpha=0.9),
        )

        ax.grid(True, axis='y', alpha=0.3, linestyle='-')  # 仅显示 Y 轴网格线
        ax.spines['top'].set_visible(False)    # 隐藏顶部边框
        ax.spines['right'].set_visible(False)  # 隐藏右侧边框
        fig.tight_layout()
        return fig

    @staticmethod
    def _distribution_chart(result: dict) -> plt.Figure:
        """
        生成分布分析直方图

        绘制数据的频率分布直方图，叠加均值和中位数参考线，
        并在右上角显示关键统计信息。

        Args:
            result (dict): 分析结果字典，需包含：
                - histogram (dict): 直方图数据，包含 'counts'（频次）和 'bins'（分箱边界）
                - stats (dict): 统计信息（mean, median, std, min, max）
                - column (str): 数据列名称

        Returns:
            plt.Figure: 生成的图表对象
        """
        fig, ax = create_figure(figsize=FIGURE_SIZE_DEFAULT)

        histogram = result.get('histogram', {})
        counts = histogram.get('counts', [])  # 各分箱的频次
        bins = histogram.get('bins', [])      # 分箱边界
        stats = result.get('stats', {})       # 统计信息
        column = result.get('column', 'Value')  # 列名

        # 计算分箱中心和宽度，用于绘制柱状图
        bin_edges = bins
        bin_centers = [(bin_edges[i] + bin_edges[i + 1]) / 2 for i in range(len(bin_edges) - 1)]
        bin_width = bin_edges[1] - bin_edges[0] if len(bin_edges) > 1 else 1

        color = get_color(0)
        ax.bar(bin_centers, counts, width=bin_width * 0.9, color=color,
               edgecolor='white', linewidth=0.8, alpha=0.85, label='Frequency')

        # 在右上角添加统计信息框
        stats_text = (
            f"Mean: {stats.get('mean', 0):.2f}\n"
            f"Median: {stats.get('median', 0):.2f}\n"
            f"Std: {stats.get('std', 0):.2f}\n"
            f"Min: {stats.get('min', 0):.2f}\n"
            f"Max: {stats.get('max', 0):.2f}"
        )
        ax.annotate(
            stats_text, xy=(0.97, 0.95), xycoords='axes fraction',
            fontsize=FONT_SIZE_ANNOTATION, ha='right', va='top', family='monospace',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='white',
                      edgecolor='#CCCCCC', alpha=0.95),
        )

        # 添加均值参考线（红色虚线）和中位数参考线（橙色点划线）
        mean_val = stats.get('mean', 0)
        median_val = stats.get('median', 0)
        ax.axvline(mean_val, color='#E41A1C', linestyle='--', linewidth=1.2,
                   label=f'Mean: {mean_val:.2f}')
        ax.axvline(median_val, color='#FF7F00', linestyle='-.', linewidth=1.2,
                   label=f'Median: {median_val:.2f}')

        ax.set_xlabel(column)
        ax.set_ylabel('Frequency')
        ax.set_title(f'Distribution Analysis: {column}', fontweight='bold', pad=15)
        ax.legend(frameon=True, edgecolor='#CCCCCC', loc='upper left')
        ax.grid(True, axis='y', alpha=0.3, linestyle='-')
        fig.tight_layout()
        return fig

    @staticmethod
    def _correlation_chart(result: dict) -> plt.Figure:
        """
        生成相关性矩阵热力图

        使用发散型色图（红蓝双色）绘制变量间的相关系数矩阵，
        并在每个单元格中标注具体数值。强相关性（|r| > 0.5）会在图表下方列出。

        Args:
            result (dict): 分析结果字典，需包含：
                - columns (list): 变量名称列表
                - matrix (dict): 相关系数矩阵（嵌套字典，matrix[col_i][col_j] = 相关系数）
                - strong_correlations (list, optional): 强相关性列表

        Returns:
            Optional[plt.Figure]: 生成的图表对象；数据为空时返回 None
        """
        columns = result.get('columns', [])  # 变量名称列表
        matrix = result.get('matrix', {})    # 相关系数矩阵

        if not columns or not matrix:
            return None

        n = len(columns)
        corr_data = np.zeros((n, n))  # 初始化 n×n 零矩阵

        # 将嵌套字典转换为 numpy 二维数组
        for i, col_i in enumerate(columns):
            for j, col_j in enumerate(columns):
                val = matrix.get(col_i, {}).get(col_j, 0)
                corr_data[i, j] = val

        fig, ax = create_figure(figsize=FIGURE_SIZE_SQUARE)

        # 使用红蓝发散色图（RdBu_r），范围固定为 [-1, 1]
        cmap = plt.cm.RdBu_r
        im = ax.imshow(corr_data, cmap=cmap, vmin=-1, vmax=1, aspect='auto')

        # 添加颜色条
        cbar = fig.colorbar(im, ax=ax, shrink=0.8, pad=0.02)
        cbar.set_label('Correlation Coefficient', fontsize=FONT_SIZE_ANNOTATION)
        cbar.ax.tick_params(labelsize=FONT_SIZE_ANNOTATION)

        # 在每个单元格中标注相关系数数值
        for i in range(n):
            for j in range(n):
                val = corr_data[i, j]
                # 当相关系数绝对值大于 0.6 时使用白色文字，否则使用深色文字（确保可读性）
                text_color = 'white' if abs(val) > 0.6 else '#333333'
                ax.text(j, i, f'{val:.2f}', ha='center', va='center',
                        fontsize=max(7, 10 - n // 3), color=text_color, fontweight='bold')

        ax.set_xticks(range(n))
        ax.set_yticks(range(n))
        ax.set_xticklabels(columns, rotation=45, ha='right', fontsize=FONT_SIZE_ANNOTATION)
        ax.set_yticklabels(columns, fontsize=FONT_SIZE_ANNOTATION)
        ax.set_title('Correlation Matrix', fontweight='bold', pad=15)

        # 在图表下方列出强相关性（|r| > 0.5）的变量对
        strong = result.get('strong_correlations', [])
        if strong:
            strong_text = 'Strong correlations (|r| > 0.5):\n'
            for s in strong[:5]:  # 最多显示前 5 对
                strong_text += f"  {s['x']} ↔ {s['y']}: {s['correlation']:.3f} ({s['strength']})\n"
            ax.annotate(
                strong_text.rstrip(), xy=(0.5, -0.15), xycoords='axes fraction',
                fontsize=FONT_SIZE_ANNOTATION - 1, ha='center', va='top', family='monospace',
                bbox=dict(boxstyle='round,pad=0.4', facecolor='#FFF9E6',
                          edgecolor='#FFD92F', alpha=0.9),
            )

        fig.tight_layout()
        return fig

    @staticmethod
    def _regression_chart(result: dict) -> plt.Figure:
        """
        生成回归分析散点图

        绘制实际观测值的散点图和回归拟合线，并标注回归方程和 R² 决定系数。

        Args:
            result (dict): 分析结果字典，需包含：
                - actual (list): 实际观测值
                - predictions (list): 回归预测值
                - r_squared (float): R² 决定系数
                - equation (str): 回归方程字符串

        Returns:
            Optional[plt.Figure]: 生成的图表对象；数据为空时返回 None
        """
        fig, ax = create_figure(figsize=FIGURE_SIZE_DEFAULT)

        actual = result.get('actual', [])           # 实际观测值
        predictions = result.get('predictions', [])  # 回归预测值
        r_squared = result.get('r_squared', 0)      # R² 决定系数
        equation = result.get('equation', '')        # 回归方程

        if not actual or not predictions:
            return None

        # 绘制实际观测值散点
        x = list(range(len(actual)))
        ax.scatter(x, actual, color=get_color(0), s=40, alpha=0.7,
                   edgecolors='white', linewidth=0.5, label='Actual', zorder=3)

        # 绘制回归拟合线（红色实线）
        ax.plot(x, predictions, color='#E41A1C', linewidth=2,
                linestyle='-', label='Fitted', zorder=4)

        # 在左上角标注回归方程和 R² 值
        info_text = f'{equation}\nR² = {r_squared:.4f}'
        ax.annotate(
            info_text, xy=(0.03, 0.95), xycoords='axes fraction',
            fontsize=FONT_SIZE_ANNOTATION, ha='left', va='top', family='monospace',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='white',
                      edgecolor='#377EB8', alpha=0.95),
        )

        ax.set_xlabel('Observation')
        ax.set_ylabel('Value')
        ax.set_title('Regression Analysis', fontweight='bold', pad=15)
        ax.legend(frameon=True, edgecolor='#CCCCCC')
        ax.grid(True, alpha=0.3, linestyle='-')
        fig.tight_layout()
        return fig

    @staticmethod
    def _clustering_chart(result: dict) -> plt.Figure:
        """
        生成聚类分析柱状图

        绘制各聚类的样本数量柱状图，并标注惯性值（Inertia）和使用的特征名称。

        Args:
            result (dict): 分析结果字典，需包含：
                - clusters (list): 聚类标签列表
                - features (list): 使用的特征名称列表
                - cluster_counts (list): 各聚类的样本数量
                - inertia (float): 聚类惯性值

        Returns:
            Optional[plt.Figure]: 生成的图表对象；数据为空时返回 None
        """
        fig, ax = create_figure(figsize=FIGURE_SIZE_DEFAULT)

        clusters = result.get('clusters', [])           # 聚类标签
        features = result.get('features', [])           # 特征名称
        cluster_counts = result.get('cluster_counts', [])  # 各聚类样本数
        inertia = result.get('inertia', 0)              # 惯性值

        if not clusters or not cluster_counts:
            return None

        # 绘制各聚类样本数的柱状图
        colors = get_colors(len(cluster_counts))
        labels = [f'Cluster {i}' for i in range(len(cluster_counts))]
        bars = ax.bar(labels, cluster_counts, color=colors[:len(cluster_counts)],
                      edgecolor='white', linewidth=0.8, width=0.6)

        # 在柱体顶部标注样本数
        for bar, count in zip(bars, cluster_counts):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
                    str(count), ha='center', va='bottom', fontsize=FONT_SIZE_ANNOTATION,
                    fontweight='bold')

        # 在右上角标注惯性值和特征名称
        ax.annotate(
            f'Inertia: {inertia:.2f}\nFeatures: {", ".join(features[:3])}{"..." if len(features) > 3 else ""}',
            xy=(0.97, 0.95), xycoords='axes fraction',
            fontsize=FONT_SIZE_ANNOTATION, ha='right', va='top',
            bbox=dict(boxstyle='round,pad=0.4', facecolor='white',
                      edgecolor='#CCCCCC', alpha=0.95),
        )

        ax.set_ylabel('Sample Count')
        ax.set_title('Clustering Analysis', fontweight='bold', pad=15)
        ax.grid(True, axis='y', alpha=0.3, linestyle='-')
        fig.tight_layout()
        return fig

    @staticmethod
    def _descriptive_stats_chart(result: dict) -> plt.Figure:
        """
        生成描述性统计概览图

        生成左右两幅子图：
        - 左图：各列的均值 ± 标准差柱状图（带误差棒）
        - 右图：各列的最小值-最大值范围条形图（菱形标记中位数）

        Args:
            result (dict): 分析结果字典，需包含：
                - columns (dict): 各列的统计信息字典，键为列名，值包含 mean, std, min, max, median

        Returns:
            Optional[plt.Figure]: 生成的图表对象；数据为空时返回 None
        """
        columns_stats = result.get('columns', {})
        if not columns_stats:
            return None

        col_names = list(columns_stats.keys())
        n = len(col_names)

        # 创建 1×2 子图布局
        fig, axes = plt.subplots(1, 2, figsize=FIGURE_SIZE_WIDE)
        apply_academic_style()

        # --- 左图：均值 ± 标准差柱状图 ---
        means = [columns_stats[c].get('mean', 0) for c in col_names]  # 各列均值
        stds = [columns_stats[c].get('std', 0) for c in col_names]    # 各列标准差
        colors = get_colors(n)

        x_pos = range(n)
        axes[0].bar(x_pos, means, color=colors, edgecolor='white', linewidth=0.8,
                    yerr=stds, capsize=3, error_kw={'linewidth': 1, 'color': '#666666'})
        axes[0].set_xticks(x_pos)
        axes[0].set_xticklabels(col_names, rotation=30, ha='right', fontsize=FONT_SIZE_ANNOTATION)
        axes[0].set_ylabel('Mean ± Std')
        axes[0].set_title('Mean Values', fontweight='bold')
        axes[0].grid(True, axis='y', alpha=0.3, linestyle='-')

        # --- 右图：最小值-最大值范围条形图 ---
        mins = [columns_stats[c].get('min', 0) for c in col_names]      # 各列最小值
        maxs = [columns_stats[c].get('max', 0) for c in col_names]      # 各列最大值
        medians = [columns_stats[c].get('median', 0) for c in col_names]  # 各列中位数

        for i in range(n):
            # 绘制从最小值到最大值的水平条形图
            axes[1].barh(i, maxs[i] - mins[i], left=mins[i], color=colors[i],
                         edgecolor='white', linewidth=0.8, alpha=0.7, height=0.6)
            # 用菱形标记中位数位置
            axes[1].plot(medians[i], i, 'D', color='#333333', markersize=6)

        axes[1].set_yticks(range(n))
        axes[1].set_yticklabels(col_names, fontsize=FONT_SIZE_ANNOTATION)
        axes[1].set_xlabel('Value Range')
        axes[1].set_title('Min–Max Range (◆ Median)', fontweight='bold')
        axes[1].grid(True, axis='x', alpha=0.3, linestyle='-')

        fig.suptitle('Descriptive Statistics Overview', fontweight='bold', fontsize=14, y=1.02)
        fig.tight_layout()
        return fig

    # ==================== Scikit-learn 机器学习分析图表 ====================

    @staticmethod
    def _classification_chart(result: dict) -> plt.Figure:
        """
        生成分类模型性能评估图

        生成左右两幅子图：
        - 左图：模型性能指标柱状图（Accuracy, Precision, Recall, F1 Score）
        - 右图：特征重要性水平条形图（Top 10）

        Args:
            result (dict): 分类分析结果字典，需包含：
                - algorithm (str): 算法名称
                - accuracy (float): 准确率
                - precision (float): 精确率
                - recall (float): 召回率
                - f1_score (float): F1 分数
                - cv_mean (float): 交叉验证平均分
                - cv_std (float): 交叉验证标准差
                - n_classes (int): 类别数
                - n_samples (int): 样本数
                - feature_importance (dict, optional): 特征重要性字典

        Returns:
            plt.Figure: 生成的图表对象
        """
        fig, axes = plt.subplots(1, 2, figsize=FIGURE_SIZE_WIDE)
        apply_academic_style()

        algorithm = result.get('algorithm', 'N/A').replace('_', ' ').title()

        # --- 左图：模型性能指标柱状图 ---
        metrics = ['Accuracy', 'Precision', 'Recall', 'F1 Score']
        values = [
            result.get('accuracy', 0),
            result.get('precision', 0),
            result.get('recall', 0),
            result.get('f1_score', 0),
        ]
        colors = get_colors(4)

        bars = axes[0].bar(metrics, values, color=colors, edgecolor='white',
                           linewidth=0.8, width=0.6)
        # 在柱体顶部标注数值
        for bar, val in zip(bars, values):
            axes[0].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.01,
                         f'{val:.3f}', ha='center', va='bottom',
                         fontsize=FONT_SIZE_ANNOTATION, fontweight='bold')
        axes[0].set_ylim(0, 1.15)  # Y 轴范围固定为 0~1.15，留出标注空间
        axes[0].set_ylabel('Score')
        axes[0].set_title('Model Performance', fontweight='bold')
        axes[0].grid(True, axis='y', alpha=0.3, linestyle='-')

        # --- 右图：特征重要性水平条形图（Top 10） ---
        feature_importance = result.get('feature_importance')
        if feature_importance:
            # 按重要性降序排序，取前 10 个
            sorted_features = sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)
            feat_names = [f[0] for f in sorted_features[:10]]
            feat_vals = [f[1] for f in sorted_features[:10]]
            feat_colors = get_colors(len(feat_names))

            axes[1].barh(range(len(feat_names)), feat_vals, color=feat_colors,
                         edgecolor='white', linewidth=0.8, height=0.6)
            axes[1].set_yticks(range(len(feat_names)))
            axes[1].set_yticklabels(feat_names, fontsize=FONT_SIZE_ANNOTATION)
            axes[1].set_xlabel('Importance')
            axes[1].set_title('Feature Importance (Top 10)', fontweight='bold')
            axes[1].invert_yaxis()  # 反转 Y 轴，使最重要的特征显示在顶部
            axes[1].grid(True, axis='x', alpha=0.3, linestyle='-')
        else:
            # 当前模型不支持特征重要性时显示提示文字
            axes[1].text(0.5, 0.5, 'No feature importance\navailable for this model',
                         ha='center', va='center', transform=axes[1].transAxes,
                         fontsize=11, color='#999999', style='italic')
            axes[1].set_title('Feature Importance', fontweight='bold')

        # 在图表底部添加模型信息摘要
        cv_mean = result.get('cv_mean', 0)
        cv_std = result.get('cv_std', 0)
        info_text = (f'Algorithm: {algorithm}\n'
                     f'CV Score: {cv_mean:.3f} ± {cv_std:.3f}\n'
                     f'Classes: {result.get("n_classes", "N/A")}  |  '
                     f'Samples: {result.get("n_samples", "N/A")}')
        fig.text(0.5, -0.05, info_text, ha='center', fontsize=FONT_SIZE_ANNOTATION,
                 family='monospace',
                 bbox=dict(boxstyle='round,pad=0.4', facecolor='#F5F5F5',
                           edgecolor='#CCCCCC', alpha=0.9))

        fig.suptitle('Classification Analysis Results', fontweight='bold', fontsize=14, y=1.02)
        fig.tight_layout()
        return fig

    @staticmethod
    def _regression_ml_chart(result: dict) -> plt.Figure:
        """
        生成回归模型性能评估图

        生成左右两幅子图：
        - 左图：R² 分数和交叉验证 R² 分数柱状图（带误差棒）
        - 右图：特征重要性/系数水平条形图（Top 10），正值蓝色、负值红色

        Args:
            result (dict): 回归分析结果字典，需包含：
                - algorithm (str): 算法名称
                - r2_score (float): R² 决定系数
                - cv_mean (float): 交叉验证平均 R²
                - cv_std (float): 交叉验证 R² 标准差
                - rmse (float): 均方根误差
                - mse (float): 均方误差
                - n_features (int): 特征数
                - n_samples (int): 样本数
                - feature_importance (dict, optional): 特征重要性/系数字典

        Returns:
            plt.Figure: 生成的图表对象
        """
        fig, axes = plt.subplots(1, 2, figsize=FIGURE_SIZE_WIDE)
        apply_academic_style()

        algorithm = result.get('algorithm', 'N/A').replace('_', ' ').title()

        # --- 左图：关键性能指标 ---
        metrics = ['R² Score', 'CV R²']
        values = [result.get('r2_score', 0), result.get('cv_mean', 0)]
        errors = [0, result.get('cv_std', 0)]  # CV R² 带有标准差误差棒
        colors = [get_color(0), get_color(1)]

        bars = axes[0].bar(metrics, values, color=colors, edgecolor='white',
                           linewidth=0.8, width=0.5, yerr=errors, capsize=5,
                           error_kw={'linewidth': 1, 'color': '#666666'})
        for bar, val in zip(bars, values):
            axes[0].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.02,
                         f'{val:.4f}', ha='center', va='bottom',
                         fontsize=FONT_SIZE_ANNOTATION, fontweight='bold')
        axes[0].set_ylabel('Score')
        axes[0].set_title('Model Performance', fontweight='bold')
        axes[0].grid(True, axis='y', alpha=0.3, linestyle='-')

        # --- 右图：特征重要性/系数水平条形图 ---
        feature_importance = result.get('feature_importance')
        if feature_importance:
            # 按绝对值降序排序，取前 10 个
            sorted_features = sorted(feature_importance.items(), key=lambda x: abs(x[1]), reverse=True)
            feat_names = [f[0] for f in sorted_features[:10]]
            feat_vals = [f[1] for f in sorted_features[:10]]
            # 正值使用蓝色，负值使用红色
            feat_colors = [get_color(0) if v >= 0 else '#E41A1C' for v in feat_vals]

            axes[1].barh(range(len(feat_names)), feat_vals, color=feat_colors,
                         edgecolor='white', linewidth=0.8, height=0.6)
            axes[1].set_yticks(range(len(feat_names)))
            axes[1].set_yticklabels(feat_names, fontsize=FONT_SIZE_ANNOTATION)
            axes[1].set_xlabel('Coefficient / Importance')
            axes[1].set_title('Feature Importance (Top 10)', fontweight='bold')
            axes[1].invert_yaxis()
            axes[1].axvline(x=0, color='#333333', linewidth=0.8)  # 绘制零值参考线
            axes[1].grid(True, axis='x', alpha=0.3, linestyle='-')
        else:
            axes[1].text(0.5, 0.5, 'No feature importance\navailable for this model',
                         ha='center', va='center', transform=axes[1].transAxes,
                         fontsize=11, color='#999999', style='italic')
            axes[1].set_title('Feature Importance', fontweight='bold')

        # 在图表底部添加模型信息摘要
        rmse = result.get('rmse', 0)
        mse = result.get('mse', 0)
        info_text = (f'Algorithm: {algorithm}\n'
                     f'RMSE: {rmse:.4f}  |  MSE: {mse:.4f}\n'
                     f'Features: {result.get("n_features", "N/A")}  |  '
                     f'Samples: {result.get("n_samples", "N/A")}')
        fig.text(0.5, -0.05, info_text, ha='center', fontsize=FONT_SIZE_ANNOTATION,
                 family='monospace',
                 bbox=dict(boxstyle='round,pad=0.4', facecolor='#F5F5F5',
                           edgecolor='#CCCCCC', alpha=0.9))

        fig.suptitle('Regression Analysis Results', fontweight='bold', fontsize=14, y=1.02)
        fig.tight_layout()
        return fig

    @staticmethod
    def _clustering_ml_chart(result: dict) -> plt.Figure:
        """
        生成聚类模型散点图

        使用降维后的前两个维度绘制聚类结果的二维散点图。
        不同聚类使用不同颜色，噪声点（DBSCAN）使用灰色叉号标记。

        Args:
            result (dict): 聚类分析结果字典，需包含：
                - transformed_data (list): 降维后的二维数据
                - labels (list): 聚类标签列表（-1 表示噪声点）
                - feature_columns (list): 使用的特征列名
                - algorithm (str): 算法名称
                - n_clusters (int): 聚类数
                - silhouette_score (float, optional): 轮廓系数

        Returns:
            Optional[plt.Figure]: 生成的图表对象；数据为空时返回 None
        """
        transformed_data = result.get('transformed_data', [])  # 降维后的数据
        labels = result.get('labels', [])                      # 聚类标签
        feature_columns = result.get('feature_columns', [])    # 特征列名
        algorithm = result.get('algorithm', 'N/A').replace('_', ' ').title()
        n_clusters = result.get('n_clusters', 0)               # 聚类数
        silhouette = result.get('silhouette_score')            # 轮廓系数

        if not transformed_data or not labels:
            return None

        fig, ax = create_figure(figsize=FIGURE_SIZE_DEFAULT)

        data = np.array(transformed_data)
        labels = np.array(labels)

        # 使用前两个维度作为 X/Y 坐标
        if data.shape[1] >= 2:
            x_data, y_data = data[:, 0], data[:, 1]
        else:
            x_data = data[:, 0]
            y_data = np.zeros_like(x_data)  # 只有一维时 Y 轴设为 0

        # 获取所有有效聚类标签（排除噪声标签 -1）
        unique_labels = sorted(set(labels) - {-1})
        colors = get_colors(len(unique_labels))

        # 绘制各聚类的散点
        for i, label in enumerate(unique_labels):
            mask = labels == label  # 筛选当前聚类的数据点
            color = colors[i % len(colors)]
            ax.scatter(x_data[mask], y_data[mask], c=[color], s=30, alpha=0.7,
                       edgecolors='white', linewidth=0.5,
                       label=f'Cluster {label} (n={mask.sum()})')

        # 绘制噪声点（DBSCAN 算法中标签为 -1 的点）
        if -1 in labels:
            mask = labels == -1
            ax.scatter(x_data[mask], y_data[mask], c=['#999999'], s=15, alpha=0.4,
                       marker='x', label=f'Noise (n={mask.sum()})')

        # 在左上角标注算法信息
        info_text = f'Algorithm: {algorithm}\nClusters: {n_clusters}'
        if silhouette is not None:
            info_text += f'\nSilhouette: {silhouette:.3f}'
        ax.annotate(
            info_text, xy=(0.03, 0.95), xycoords='axes fraction',
            fontsize=FONT_SIZE_ANNOTATION, ha='left', va='top', family='monospace',
            bbox=dict(boxstyle='round,pad=0.4', facecolor='white',
                      edgecolor='#377EB8', alpha=0.95),
        )

        ax.set_xlabel('Component 1')  # 第一主成分/维度
        ax.set_ylabel('Component 2')  # 第二主成分/维度
        ax.set_title('Clustering Analysis', fontweight='bold', pad=15)
        ax.legend(frameon=True, edgecolor='#CCCCCC', fontsize=FONT_SIZE_ANNOTATION,
                  loc='lower right')
        ax.grid(True, alpha=0.3, linestyle='-')
        fig.tight_layout()
        return fig

    @staticmethod
    def _dimensionality_reduction_chart(result: dict) -> plt.Figure:
        """
        生成降维可视化散点图

        将高维数据通过降维算法（如 PCA、t-SNE）映射到二维空间后绘制散点图。
        如果提供了方差解释比，会在坐标轴标签和信息框中显示。

        Args:
            result (dict): 降维分析结果字典，需包含：
                - transformed_data (list): 降维后的数据（至少两列）
                - algorithm (str): 降维算法名称
                - n_components (int): 降维后的维度数
                - explained_variance_ratio (list, optional): 各主成分的方差解释比
                - feature_columns (list): 原始特征列名
                - original_dimensions (int, optional): 原始维度数

        Returns:
            Optional[plt.Figure]: 生成的图表对象；数据为空时返回 None
        """
        transformed_data = result.get('transformed_data', [])  # 降维后的数据
        algorithm = result.get('algorithm', 'N/A').upper()     # 算法名称（大写）
        n_components = result.get('n_components', 2)           # 降维维度数
        explained_variance = result.get('explained_variance_ratio', [])  # 方差解释比
        feature_columns = result.get('feature_columns', [])    # 原始特征列名

        if not transformed_data:
            return None

        data = np.array(transformed_data)

        fig, ax = create_figure(figsize=FIGURE_SIZE_DEFAULT)

        # 使用前两个维度作为 X/Y 坐标
        if data.shape[1] >= 2:
            x_data, y_data = data[:, 0], data[:, 1]
        else:
            x_data = data[:, 0]
            y_data = np.zeros_like(x_data)

        color = get_color(0)
        ax.scatter(x_data, y_data, c=color, s=25, alpha=0.6,
                   edgecolors='white', linewidth=0.3)

        # 构建信息框文本
        info_text = f'Algorithm: {algorithm}\nComponents: {n_components}\n'
        info_text += f'Original dims: {result.get("original_dimensions", "N/A")}\n'
        info_text += f'Samples: {len(data)}'
        # 如果有方差解释比，显示总解释方差和各主成分的解释比
        if explained_variance:
            total_var = sum(explained_variance)
            info_text += f'\nExplained variance: {total_var:.1%}'
            for i, ev in enumerate(explained_variance):
                info_text += f'\n  PC{i + 1}: {ev:.1%}'

        ax.annotate(
            info_text, xy=(0.03, 0.95), xycoords='axes fraction',
            fontsize=FONT_SIZE_ANNOTATION, ha='left', va='top', family='monospace',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='white',
                      edgecolor='#377EB8', alpha=0.95),
        )

        # 坐标轴标签中包含方差解释比（如果可用）
        ax.set_xlabel(f'Component 1{f" ({explained_variance[0]:.1%})" if explained_variance else ""}')
        ax.set_ylabel(f'Component 2{f" ({explained_variance[1]:.1%})" if explained_variance and len(explained_variance) > 1 else ""}')
        ax.set_title(f'Dimensionality Reduction ({algorithm})', fontweight='bold', pad=15)
        ax.grid(True, alpha=0.3, linestyle='-')
        fig.tight_layout()
        return fig

    @staticmethod
    def _model_selection_chart(result: dict) -> plt.Figure:
        """
        生成模型选择（网格搜索）结果图

        绘制网格搜索中各参数组合的交叉验证得分柱状图，
        最佳得分用橙色高亮显示，并在右侧标注最佳参数。

        Args:
            result (dict): 模型选择结果字典，需包含：
                - cv_results (dict): 交叉验证结果，包含：
                    - mean_test_score (list): 各参数组合的平均测试得分
                    - std_test_score (list): 各参数组合的测试得分标准差
                    - params (list): 各参数组合的参数字典
                - algorithm (str): 算法名称
                - task_type (str): 任务类型（'classification' 或 'regression'）
                - best_params (dict): 最佳参数组合
                - best_score (float): 最佳得分

        Returns:
            Optional[plt.Figure]: 生成的图表对象；数据为空时返回 None
        """
        cv_results = result.get('cv_results', {})       # 交叉验证结果
        algorithm = result.get('algorithm', 'N/A').replace('_', ' ').title()
        task_type = result.get('task_type', 'classification').title()
        best_params = result.get('best_params', {})     # 最佳参数
        best_score = result.get('best_score', 0)        # 最佳得分

        mean_scores = cv_results.get('mean_test_score', [])  # 各参数组合的平均得分
        std_scores = cv_results.get('std_test_score', [])    # 各参数组合的得分标准差
        params = cv_results.get('params', [])                # 各参数组合

        if not mean_scores:
            return None

        fig, ax = create_figure(figsize=FIGURE_SIZE_WIDE)

        x_pos = range(len(mean_scores))
        colors = get_colors(len(mean_scores))

        # 高亮最佳得分（橙色），其余使用蓝色
        best_idx = int(np.argmax(mean_scores))  # 找到得分最高的索引
        bar_colors = ['#FF7F00' if i == best_idx else '#377EB8' for i in x_pos]

        bars = ax.bar(x_pos, mean_scores, color=bar_colors, edgecolor='white',
                      linewidth=0.8, width=0.6,
                      yerr=std_scores, capsize=4,  # 误差棒表示得分波动范围
                      error_kw={'linewidth': 1, 'color': '#666666'})

        # 在柱体顶部标注得分值，最佳得分前加星号
        for i, (bar, score) in enumerate(zip(bars, mean_scores)):
            label = f'{score:.3f}'
            if i == best_idx:
                label = f'★ {score:.3f}'  # 星号标记最佳得分
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + max(std_scores) * 0.5 + 0.005,
                    label, ha='center', va='bottom',
                    fontsize=FONT_SIZE_ANNOTATION,
                    fontweight='bold' if i == best_idx else 'normal',
                    color='#FF7F00' if i == best_idx else '#333333')

        # X 轴使用简短标签（P1, P2, ...），详细参数显示在底部
        short_labels = [f'P{i + 1}' for i in range(len(params))]
        ax.set_xticks(x_pos)
        ax.set_xticklabels(short_labels, fontsize=FONT_SIZE_ANNOTATION)

        # 在右上角标注最佳参数详情
        params_text = 'Best Parameters:\n' + '\n'.join(f'  {k}: {v}' for k, v in best_params.items())
        ax.annotate(
            params_text, xy=(0.98, 0.95), xycoords='axes fraction',
            fontsize=FONT_SIZE_ANNOTATION, ha='right', va='top', family='monospace',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='#FFF9E6',
                      edgecolor='#FF7F00', alpha=0.95),
        )

        # 根据任务类型选择 Y 轴标签
        scoring = 'Accuracy' if task_type == 'Classification' else 'R²'
        ax.set_ylabel(f'CV {scoring} Score')
        ax.set_title(f'Model Selection: Grid Search ({algorithm})', fontweight='bold', pad=15)
        ax.grid(True, axis='y', alpha=0.3, linestyle='-')

        # 在图表底部显示各参数组合的完整参数详情
        param_details = ' | '.join([f'P{i + 1}: {p}' for i, p in enumerate(params)])
        fig.text(0.5, -0.06, param_details, ha='center', fontsize=max(6, 9 - len(params) // 2),
                 family='monospace', wrap=True,
                 bbox=dict(boxstyle='round,pad=0.3', facecolor='#F5F5F5',
                           edgecolor='#CCCCCC', alpha=0.9))

        fig.tight_layout()
        return fig
