// 历史记录管理
import * as api from './api.js';

const HISTORY_KEY_PREFIX = 'scan_history_';

export const HistoryManager = {
    // 获取当前用户ID
    getCurrentUserId() {
        try {
            const userInfo = uni.getStorageSync('userInfo');
            if (userInfo && userInfo.data && userInfo.data.id) {
                return userInfo.data.id;
            }
        } catch (e) { }
        return null;
    },

    // 获取存储键名
    getStorageKey() {
        const userId = this.getCurrentUserId();
        return userId ? `${HISTORY_KEY_PREFIX}${userId}` : 'scan_history_guest';
    },

    // 保存记录
    async save(item) {
        try {
            // 添加时间戳
            item.timestamp = new Date().getTime();
            item.id = item.id || `hist_${item.timestamp}`;

            const userId = this.getCurrentUserId();

            // 如果已登录，同步到云端
            if (userId) {
                try {
                    await api.saveHistory({
                        user_id: userId,
                        ...item
                    });
                } catch (err) {
                    console.error('云端同步失败', err);
                }
            }

            // 本地保存
            const key = this.getStorageKey();
            let history = this.getLocalList(key);

            // 去重
            if (item.type === 'book') {
                history = history.filter(h => h.title !== item.title);
            } else if (item.type === 'word') {
                history = history.filter(h => h.word !== item.word);
            }

            // 添加到头部
            history.unshift(item);

            // 限制数量
            const MAX_HISTORY = 50;
            if (history.length > MAX_HISTORY) {
                history = history.slice(0, MAX_HISTORY);
            }

            uni.setStorageSync(key, JSON.stringify(history));
            return true;
        } catch (e) {
            console.error('保存历史记录失败', e);
            return false;
        }
    },

    // 获取本地列表
    getLocalList(key) {
        try {
            const value = uni.getStorageSync(key || this.getStorageKey());
            return value ? JSON.parse(value) : [];
        } catch (e) {
            return [];
        }
    },

    // 获取所有记录 (支持云端同步)
    async fetchList() {
        const userId = this.getCurrentUserId();

        // 如果未登录，直接返回本地 guest 记录
        if (!userId) {
            return this.getLocalList('scan_history_guest');
        }

        // 如果已登录，优先从云端拉取
        try {
            const res = await api.getHistory(userId);
            if (Array.isArray(res)) {
                // 更新本地缓存
                // 注意：这里简单覆盖本地缓存，或者你可以选择合并
                uni.setStorageSync(this.getStorageKey(), JSON.stringify(res));
                return res;
            }
        } catch (e) {
            console.error('获取云端历史失败', e);
        }

        // 降级：返回本地缓存
        return this.getLocalList();
    },

    // 兼容旧的同步方法，但建议迁移到 fetchList
    getAll() {
        return this.getLocalList();
    },

    // 清空记录
    async clear() {
        try {
            const userId = this.getCurrentUserId();
            const key = this.getStorageKey();

            // 清空本地
            uni.removeStorageSync(key);

            // 清空云端
            if (userId) {
                await api.clearHistory(userId);
            }
            return true;
        } catch (e) {
            return false;
        }
    },

    // 删除单条
    async delete(id) {
        try {
            const userId = this.getCurrentUserId();
            const key = this.getStorageKey();

            // 删除本地
            let history = this.getLocalList(key);
            history = history.filter(item => item.id !== id);
            uni.setStorageSync(key, JSON.stringify(history));

            // 删除云端
            if (userId && id) {
                // 注意：如果是本地生成的临时ID可能无法在云端删除，除非云端ID和本地ID同步
                // 这里假设如果是数字ID或特定格式是云端ID。
                // 简单起见，尝试调用API删除
                api.deleteHistory(id).catch(err => console.error('云端删除失败', err));
            }
            return history;
        } catch (e) {
            return false;
        }
    },

    // 获取统计数据
    getStats(historyList) {
        const history = historyList || this.getLocalList();
        const books = history.filter(h => h.type === 'book');
        const words = history.filter(h => h.type === 'word');

        // 统计最喜欢的分类
        const tagCounts = {};
        books.forEach(book => {
            if (book.tags && book.tags.length) {
                book.tags.forEach(tag => {
                    tagCounts[tag] = (tagCounts[tag] || 0) + 1;
                });
            }
        });

        let favoriteCategory = '暂无';
        let maxCount = 0;
        for (const [tag, count] of Object.entries(tagCounts)) {
            if (count > maxCount) {
                maxCount = count;
                favoriteCategory = tag;
            }
        }

        return {
            totalBooks: books.length,
            totalWords: words.length,
            favoriteCategory,
            recentCount: history.filter(h => {
                // 最近7天
                const sevenDaysAgo = new Date().getTime() - 7 * 24 * 60 * 60 * 1000;
                return h.timestamp > sevenDaysAgo;
            }).length
        };
    }
};
