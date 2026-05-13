/**
 * State Manager - 全局状态管理模块
 * 
 * 提供集中式的应用状态管理，支持状态订阅和变更通知
 */

class StateManager {
    constructor() {
        this._state = {
            // 认证状态
            auth: {
                isAuthenticated: false,
                user: null,
                token: null
            },
            // 当前页面
            ui: {
                currentPage: 'welcome',
                sidebarCollapsed: false,
                theme: 'light'
            },
            // 数据状态
            data: {
                projects: [],
                datasets: [],
                analyses: [],
                reports: [],
                conversations: []
            },
            // 选中项
            selection: {
                project: null,
                dataset: null,
                analysis: null,
                conversation: null
            }
        };
        
        this._listeners = new Map();
        this._initFromStorage();
    }

    /**
     * 从本地存储初始化状态
     */
    _initFromStorage() {
        const savedToken = localStorage.getItem('accessToken');
        const savedUser = localStorage.getItem('user');
        
        if (savedToken) {
            this._state.auth.token = savedToken;
            this._state.auth.isAuthenticated = true;
        }
        
        if (savedUser) {
            try {
                this._state.auth.user = JSON.parse(savedUser);
            } catch (e) {
                console.warn('Failed to parse saved user:', e);
            }
        }
    }

    /**
     * 获取状态
     * @param {string} path - 状态路径，如 'auth.user'
     * @returns {any} 状态值
     */
    get(path) {
        if (!path) return this._state;
        
        const keys = path.split('.');
        let value = this._state;
        
        for (const key of keys) {
            if (value === null || value === undefined) return undefined;
            value = value[key];
        }
        
        return value;
    }

    /**
     * 设置状态
     * @param {string} path - 状态路径
     * @param {any} value - 新值
     * @param {boolean} notify - 是否通知监听器
     */
    set(path, value, notify = true) {
        const keys = path.split('.');
        let target = this._state;
        
        for (let i = 0; i < keys.length - 1; i++) {
            if (!(keys[i] in target)) {
                target[keys[i]] = {};
            }
            target = target[keys[i]];
        }
        
        const lastKey = keys[keys.length - 1];
        const oldValue = target[lastKey];
        target[lastKey] = value;
        
        if (notify) {
            this._notify(path, value, oldValue);
        }
    }

    /**
     * 订阅状态变更
     * @param {string} path - 状态路径
     * @param {Function} callback - 回调函数
     * @returns {Function} 取消订阅函数
     */
    subscribe(path, callback) {
        if (!this._listeners.has(path)) {
            this._listeners.set(path, new Set());
        }
        
        this._listeners.get(path).add(callback);
        
        // 返回取消订阅函数
        return () => {
            this._listeners.get(path)?.delete(callback);
        };
    }

    /**
     * 通知监听器
     */
    _notify(path, newValue, oldValue) {
        // 通知精确路径的监听器
        if (this._listeners.has(path)) {
            this._listeners.get(path).forEach(cb => {
                try {
                    cb(newValue, oldValue, path);
                } catch (e) {
                    console.error('State listener error:', e);
                }
            });
        }
        
        // 通知父路径的监听器
        const parentPath = path.split('.').slice(0, -1).join('.');
        if (parentPath) {
            this._notify(parentPath, this.get(parentPath), null);
        }
    }

    /**
     * 设置认证状态
     * @param {Object} user - 用户信息
     * @param {string} token - 访问令牌
     */
    setAuth(user, token) {
        this.set('auth.user', user);
        this.set('auth.token', token);
        this.set('auth.isAuthenticated', true);
        
        localStorage.setItem('accessToken', token);
        localStorage.setItem('user', JSON.stringify(user));
    }

    /**
     * 清除认证状态
     */
    clearAuth() {
        this.set('auth.user', null);
        this.set('auth.token', null);
        this.set('auth.isAuthenticated', false);
        
        localStorage.removeItem('accessToken');
        localStorage.removeItem('refreshToken');
        localStorage.removeItem('user');
    }

    /**
     * 设置当前页面
     * @param {string} page - 页面名称
     */
    setPage(page) {
        this.set('ui.currentPage', page);
    }

    /**
     * 设置选中项目
     * @param {string} type - 类型（project/dataset/analysis/conversation）
     * @param {any} item - 选中项
     */
    setSelection(type, item) {
        this.set(`selection.${type}`, item);
    }

    /**
     * 更新数据列表
     * @param {string} type - 数据类型
     * @param {Array} items - 数据项
     */
    setData(type, items) {
        this.set(`data.${type}`, items);
    }
}

// 创建全局状态管理器实例
const stateManager = new StateManager();

// 导出
window.StateManager = StateManager;
window.stateManager = stateManager;
