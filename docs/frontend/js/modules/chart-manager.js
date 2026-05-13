/**
 * Chart Manager - 图表管理模块
 * 
 * 基于 ECharts 的图表管理器，提供统一的图表创建、更新和销毁功能
 */

class ChartManager {
    constructor() {
        this.charts = new Map();
        this.defaultTheme = 'default';
        this.colorPalette = ['#4F46E5', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899'];
    }

    /**
     * 创建图表
     * @param {string} containerId - 容器元素 ID
     * @param {string} chartType - 图表类型
     * @param {Object} data - 图表数据
     * @param {Object} options - 额外选项
     * @returns {Object} ECharts 实例
     */
    create(containerId, chartType, data, options = {}) {
        const container = document.getElementById(containerId);
        if (!container) {
            console.error(`Chart container not found: ${containerId}`);
            return null;
        }

        // 销毁已有实例
        this.destroy(containerId);

        // 创建新实例
        const chart = echarts.init(container, this.defaultTheme);
        const option = this._buildOption(chartType, data, options);
        
        chart.setOption(option);
        this.charts.set(containerId, chart);

        // 响应式处理
        const resizeHandler = () => chart.resize();
        window.addEventListener('resize', resizeHandler);
        
        // 存储 resize 处理器以便清理
        chart._resizeHandler = resizeHandler;

        return chart;
    }

    /**
     * 更新图表数据
     * @param {string} containerId - 容器元素 ID
     * @param {Object} data - 新数据
     * @param {Object} options - 额外选项
     */
    update(containerId, data, options = {}) {
        const chart = this.charts.get(containerId);
        if (!chart) {
            console.warn(`Chart not found: ${containerId}`);
            return;
        }

        const chartType = options.chartType || 'line';
        const option = this._buildOption(chartType, data, options);
        chart.setOption(option, true);
    }

    /**
     * 销毁图表
     * @param {string} containerId - 容器元素 ID
     */
    destroy(containerId) {
        const chart = this.charts.get(containerId);
        if (chart) {
            if (chart._resizeHandler) {
                window.removeEventListener('resize', chart._resizeHandler);
            }
            chart.dispose();
            this.charts.delete(containerId);
        }
    }

    /**
     * 销毁所有图表
     */
    destroyAll() {
        this.charts.forEach((chart, id) => {
            this.destroy(id);
        });
    }

    /**
     * 构建图表配置
     * @param {string} chartType - 图表类型
     * @param {Object} data - 图表数据
     * @param {Object} options - 额外选项
     * @returns {Object} ECharts 配置
     */
    _buildOption(chartType, data, options) {
        const baseOption = {
            color: this.colorPalette,
            tooltip: {
                trigger: 'axis',
                backgroundColor: 'rgba(255, 255, 255, 0.95)',
                borderColor: '#E5E7EB',
                borderWidth: 1,
                textStyle: { color: '#1F2937' }
            },
            legend: {
                bottom: 0,
                textStyle: { color: '#6B7280' }
            },
            grid: {
                left: '3%',
                right: '4%',
                bottom: '15%',
                top: '10%',
                containLabel: true
            }
        };

        switch (chartType) {
            case 'bar':
                return this._buildBarOption(data, baseOption, options);
            case 'line':
                return this._buildLineOption(data, baseOption, options);
            case 'pie':
                return this._buildPieOption(data, baseOption, options);
            case 'scatter':
                return this._buildScatterOption(data, baseOption, options);
            case 'radar':
                return this._buildRadarOption(data, baseOption, options);
            default:
                return baseOption;
        }
    }

    _buildBarOption(data, baseOption, options) {
        return {
            ...baseOption,
            xAxis: {
                type: 'category',
                data: data.categories || data.labels || [],
                axisLine: { lineStyle: { color: '#E5E7EB' } },
                axisLabel: { color: '#6B7280' }
            },
            yAxis: {
                type: 'value',
                axisLine: { show: false },
                splitLine: { lineStyle: { color: '#F3F4F6' } },
                axisLabel: { color: '#6B7280' }
            },
            series: [{
                type: 'bar',
                data: data.values || data.data || [],
                itemStyle: {
                    borderRadius: [4, 4, 0, 0],
                    color: options.color || this.colorPalette[0]
                },
                barWidth: options.barWidth || '60%'
            }]
        };
    }

    _buildLineOption(data, baseOption, options) {
        return {
            ...baseOption,
            xAxis: {
                type: 'category',
                data: data.categories || data.labels || [],
                boundaryGap: false,
                axisLine: { lineStyle: { color: '#E5E7EB' } },
                axisLabel: { color: '#6B7280' }
            },
            yAxis: {
                type: 'value',
                axisLine: { show: false },
                splitLine: { lineStyle: { color: '#F3F4F6' } },
                axisLabel: { color: '#6B7280' }
            },
            series: [{
                type: 'line',
                data: data.values || data.data || [],
                smooth: options.smooth !== false,
                symbol: 'circle',
                symbolSize: 8,
                lineStyle: { width: 3 },
                areaStyle: options.showArea ? {
                    opacity: 0.1,
                    color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                        { offset: 0, color: this.colorPalette[0] },
                        { offset: 1, color: 'rgba(79, 70, 229, 0)' }
                    ])
                } : null
            }]
        };
    }

    _buildPieOption(data, baseOption, options) {
        return {
            ...baseOption,
            tooltip: { trigger: 'item' },
            legend: { ...baseOption.legend, orient: 'vertical', left: 'left' },
            series: [{
                type: 'pie',
                radius: options.donut ? ['40%', '70%'] : '70%',
                avoidLabelOverlap: false,
                itemStyle: {
                    borderRadius: 10,
                    borderColor: '#fff',
                    borderWidth: 2
                },
                label: {
                    show: true,
                    formatter: '{b}: {c} ({d}%)'
                },
                data: data.items || data.data || []
            }]
        };
    }

    _buildScatterOption(data, baseOption, options) {
        return {
            ...baseOption,
            xAxis: {
                type: 'value',
                name: data.xLabel || '',
                axisLine: { lineStyle: { color: '#E5E7EB' } },
                splitLine: { lineStyle: { color: '#F3F4F6' } }
            },
            yAxis: {
                type: 'value',
                name: data.yLabel || '',
                axisLine: { lineStyle: { color: '#E5E7EB' } },
                splitLine: { lineStyle: { color: '#F3F4F6' } }
            },
            series: [{
                type: 'scatter',
                symbolSize: options.symbolSize || 20,
                data: data.points || data.data || []
            }]
        };
    }

    _buildRadarOption(data, baseOption, options) {
        return {
            ...baseOption,
            radar: {
                indicator: data.indicators || [],
                radius: '65%',
                axisName: { color: '#6B7280' }
            },
            series: [{
                type: 'radar',
                data: data.series || data.data || [],
                areaStyle: { opacity: 0.3 }
            }]
        };
    }

    /**
     * 导出图表为图片
     * @param {string} containerId - 容器元素 ID
     * @param {string} type - 图片类型
     * @param {string} filename - 文件名
     */
    export(containerId, type = 'png', filename = 'chart') {
        const chart = this.charts.get(containerId);
        if (!chart) {
            console.warn(`Chart not found: ${containerId}`);
            return;
        }

        const url = chart.getDataURL({
            type: type,
            pixelRatio: 2,
            backgroundColor: '#fff'
        });

        const link = document.createElement('a');
        link.download = `${filename}.${type}`;
        link.href = url;
        link.click();
    }
}

// 创建全局实例
const chartManager = new ChartManager();

// 导出
window.ChartManager = ChartManager;
window.chartManager = chartManager;
