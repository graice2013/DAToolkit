/**
 * UI Utilities - UI 工具模块
 * 
 * 提供常用的 UI 交互功能：Toast 提示、模态框、加载状态等
 */

const UIUtils = {
    /**
     * 显示 Toast 提示
     * @param {string} message - 提示消息
     * @param {string} type - 类型：success/error/info/warning
     * @param {number} duration - 显示时长（毫秒）
     */
    showToast(message, type = 'info', duration = 3000) {
        const container = document.getElementById('toastContainer') || this._createToastContainer();
        
        const icons = {
            success: '✓',
            error: '✕',
            info: 'ℹ',
            warning: '⚠'
        };
        
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.innerHTML = `
            <div class="toast-icon">${icons[type]}</div>
            <div class="toast-message">${message}</div>
        `;
        
        container.appendChild(toast);
        
        // 触发动画
        requestAnimationFrame(() => {
            toast.classList.add('show');
        });
        
        // 自动移除
        setTimeout(() => {
            toast.classList.remove('show');
            setTimeout(() => toast.remove(), 300);
        }, duration);
    },

    /**
     * 创建 Toast 容器
     */
    _createToastContainer() {
        const container = document.createElement('div');
        container.id = 'toastContainer';
        container.className = 'toast-container';
        document.body.appendChild(container);
        return container;
    },

    /**
     * 显示确认对话框
     * @param {string} title - 标题
     * @param {string} message - 消息内容
     * @param {Function} onConfirm - 确认回调
     * @param {Function} onCancel - 取消回调
     */
    showConfirm(title, message, onConfirm, onCancel) {
        const modal = document.createElement('div');
        modal.className = 'modal-overlay';
        modal.innerHTML = `
            <div class="modal-dialog">
                <div class="modal-header">
                    <h3>${title}</h3>
                    <button class="modal-close">&times;</button>
                </div>
                <div class="modal-body">
                    <p>${message}</p>
                </div>
                <div class="modal-footer">
                    <button class="btn btn-secondary" data-action="cancel">取消</button>
                    <button class="btn btn-primary" data-action="confirm">确认</button>
                </div>
            </div>
        `;
        
        document.body.appendChild(modal);
        
        // 事件处理
        const closeModal = () => modal.remove();
        
        modal.querySelector('.modal-close').addEventListener('click', () => {
            closeModal();
            onCancel?.();
        });
        
        modal.querySelector('[data-action="cancel"]').addEventListener('click', () => {
            closeModal();
            onCancel?.();
        });
        
        modal.querySelector('[data-action="confirm"]').addEventListener('click', () => {
            closeModal();
            onConfirm?.();
        });
        
        // 点击遮罩关闭
        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                closeModal();
                onCancel?.();
            }
        });
    },

    /**
     * 显示加载状态
     * @param {string} message - 加载提示消息
     * @returns {Object} 控制器对象，包含 close 方法
     */
    showLoading(message = '加载中...') {
        const overlay = document.createElement('div');
        overlay.className = 'loading-overlay';
        overlay.innerHTML = `
            <div class="loading-spinner">
                <div class="spinner"></div>
                <p>${message}</p>
            </div>
        `;
        
        document.body.appendChild(overlay);
        
        return {
            close: () => overlay.remove(),
            updateMessage: (msg) => {
                const p = overlay.querySelector('p');
                if (p) p.textContent = msg;
            }
        };
    },

    /**
     * 格式化文件大小
     * @param {number} bytes - 字节数
     * @returns {string} 格式化后的字符串
     */
    formatFileSize(bytes) {
        if (bytes === 0) return '0 B';
        const units = ['B', 'KB', 'MB', 'GB'];
        const k = 1024;
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + units[i];
    },

    /**
     * 格式化数字
     * @param {number} num - 数字
     * @returns {string} 格式化后的字符串
     */
    formatNumber(num) {
        if (num === null || num === undefined) return '-';
        return num.toLocaleString('zh-CN');
    },

    /**
     * 格式化日期时间
     * @param {string|Date} date - 日期
     * @param {string} format - 格式
     * @returns {string} 格式化后的字符串
     */
    formatDateTime(date, format = 'yyyy-MM-dd HH:mm') {
        const d = new Date(date);
        if (isNaN(d.getTime())) return '-';
        
        const pad = (n) => n.toString().padStart(2, '0');
        
        const map = {
            'yyyy': d.getFullYear(),
            'MM': pad(d.getMonth() + 1),
            'dd': pad(d.getDate()),
            'HH': pad(d.getHours()),
            'mm': pad(d.getMinutes()),
            'ss': pad(d.getSeconds())
        };
        
        return format.replace(/yyyy|MM|dd|HH|mm|ss/g, match => map[match]);
    },

    /**
     * 生成唯一 ID
     * @returns {string} 唯一 ID
     */
    generateId() {
        return 'id_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    },

    /**
     * 防抖函数
     * @param {Function} func - 目标函数
     * @param {number} wait - 等待时间
     * @returns {Function} 防抖后的函数
     */
    debounce(func, wait = 300) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    },

    /**
     * 节流函数
     * @param {Function} func - 目标函数
     * @param {number} limit - 限制时间
     * @returns {Function} 节流后的函数
     */
    throttle(func, limit = 300) {
        let inThrottle;
        return function executedFunction(...args) {
            if (!inThrottle) {
                func(...args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        };
    }
};

// 导出
window.UIUtils = UIUtils;
