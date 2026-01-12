<template>
  <view class="container">
    <!-- Header -->
    <view class="header">
      <view class="avatar">
        <text class="avatar-text">{{ userInitial }}</text>
      </view>
      <text class="username">{{ username }}</text>
      <text class="join-date">加入于 {{ joinDate }}</text>
    </view>

    <!-- 阅读统计 -->
    <view class="stats-section">
      <view class="section-title">阅读统计</view>
      <view class="stats-grid">
        <view class="stat-item">
          <text class="stat-number">{{ stats.totalBooks }}</text>
          <text class="stat-label">已读书籍</text>
        </view>
        <view class="stat-item">
          <text class="stat-number">{{ stats.totalNotes }}</text>
          <text class="stat-label">笔记数量</text>
        </view>
        <view class="stat-item">
          <text class="stat-number">{{ stats.readingDays }}</text>
          <text class="stat-label">阅读天数</text>
        </view>
      </view>
    </view>

    <!-- 功能列表 -->
    <view class="menu-section">
      <view class="menu-item" @click="goToHighlights">
        <text class="menu-icon">📖</text>
        <text class="menu-label">书摘收藏</text>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item" @click="showPasswordDialog = true">
        <text class="menu-icon">🔒</text>
        <text class="menu-label">修改密码</text>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item" @click="logout">
        <text class="menu-icon">🚪</text>
        <text class="menu-label">退出登录</text>
        <text class="menu-arrow">›</text>
      </view>
    </view>

    <!-- 修改密码弹窗 -->
    <view class="modal" v-if="showPasswordDialog" @click="showPasswordDialog = false">
      <view class="modal-content" @click.stop>
        <text class="modal-title">修改密码</text>
        <input class="modal-input" type="text" password v-model="oldPassword" placeholder="旧密码" />
        <input class="modal-input" type="text" password v-model="newPassword" placeholder="新密码" />
        <view class="modal-actions">
          <button class="modal-btn cancel" @click="showPasswordDialog = false">取消</button>
          <button class="modal-btn confirm" @click="changePassword">确认</button>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
import { getNotes, changePassword } from '../../utils/api.js';
import { HistoryManager } from '../../utils/history.js';

export default {
  data() {
    return {
      userInfo: null,
      stats: {
        totalBooks: 0,
        totalNotes: 0,
        readingDays: 0
      },
      showPasswordDialog: false,
      oldPassword: '',
      newPassword: ''
    };
  },
  computed: {
    username() {
      return this.userInfo?.username || '未登录';
    },
    userInitial() {
      return this.username[0]?.toUpperCase() || 'U';
    },
    joinDate() {
      // 简化版，实际应该从后端获取
      return '2025年12月';
    }
  },
  onLoad() {
    this.loadUserData();
    this.loadStats();
  },
  methods: {
    loadUserData() {
      const stored = uni.getStorageSync('userInfo');
      if (stored && stored.data) {
        this.userInfo = stored.data;
      } else {
        uni.showModal({
          title: '提示',
          content: '请先登录',
          showCancel: false,
          success: () => {
            uni.redirectTo({ url: '/pages/login/index' });
          }
        });
      }
    },
    async loadStats() {
      if (!this.userInfo) return;
      
      try {
        // 获取笔记数量
        const notes = await getNotes(this.userInfo.id);
        this.stats.totalNotes = notes.length;
        
        // 获取阅读历史统计
        const historyStats = HistoryManager.getStats();
        this.stats.totalBooks = historyStats.totalBooks;
        this.stats.readingDays = historyStats.recentCount;
      } catch (err) {
        console.error('加载统计数据失败', err);
      }
    },
    async changePassword() {
      if (!this.oldPassword || !this.newPassword) {
        uni.showToast({ title: '请填写完整', icon: 'none' });
        return;
      }
      
      if (this.newPassword.length < 6) {
        uni.showToast({ title: '新密码至少6位', icon: 'none' });
        return;
      }
      
      try {
        uni.showLoading({ title: '修改中...' });
        
        // 调用API
        await changePassword(this.userInfo.username, this.oldPassword, this.newPassword);
        
        uni.hideLoading();
        uni.showToast({ title: '密码修改成功', icon: 'success' });
        
        // 关闭弹窗并清空输入
        this.showPasswordDialog = false;
        this.oldPassword = '';
        this.newPassword = '';
        
      } catch (err) {
        uni.hideLoading();
        // 确保err是字符串
        const errorMsg = typeof err === 'string' ? err : (err.message || err.msg || '修改失败');
        uni.showToast({ 
          title: errorMsg, 
          icon: 'none',
          duration: 2000
        });
      }
    },
    goToHighlights() {
      uni.navigateTo({
        url: '/pages/highlights/index'
      });
    },
    logout() {
      uni.showModal({
        title: '确认退出',
        content: '确定要退出登录吗？',
        success: (res) => {
          if (res.confirm) {
            uni.removeStorageSync('userInfo');
            uni.showToast({ title: '已退出', icon: 'none' });
            setTimeout(() => {
              uni.reLaunch({ url: '/pages/index/index' });
            }, 1000);
          }
        }
      });
    }
  }
};
</script>

<style lang="scss" scoped>
.container {
  min-height: 100vh;
  background: radial-gradient(circle at top center, #1e293b, #0f172a);
  padding: 40rpx 30rpx;
}

.header {
  text-align: center;
  padding: 60rpx 0;
}

.avatar {
  width: 160rpx;
  height: 160rpx;
  border-radius: 50%;
  background: linear-gradient(135deg, $uni-color-primary, #8b5cf6);
  margin: 0 auto 30rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 8rpx 24rpx rgba(99, 102, 241, 0.4);
}

.avatar-text {
  font-size: 64rpx;
  font-weight: bold;
  color: #fff;
}

.username {
  display: block;
  font-size: 40rpx;
  font-weight: 700;
  color: #fff;
  margin-bottom: 12rpx;
}

.join-date {
  font-size: 24rpx;
  color: $app-text-muted;
}

.stats-section, .menu-section {
  margin-top: 40rpx;
}

.section-title {
  font-size: 28rpx;
  color: $app-text-sub;
  margin-bottom: 20rpx;
  padding-left: 10rpx;
}

.stats-grid {
  display: flex;
  @include glass-effect;
  border-radius: 24rpx;
  padding: 40rpx 20rpx;
}

.stat-item {
  flex: 1;
  text-align: center;
  display: flex;
  flex-direction: column;
}

.stat-number {
  font-size: 48rpx;
  font-weight: 800;
  color: $uni-color-primary;
  margin-bottom: 12rpx;
}

.stat-label {
  font-size: 24rpx;
  color: $app-text-muted;
}

.menu-item {
  @include glass-effect;
  border-radius: 20rpx;
  padding: 30rpx;
  margin-bottom: 20rpx;
  display: flex;
  align-items: center;
  transition: transform 0.2s;
  
  &:active {
    transform: scale(0.98);
  }
}

.menu-icon {
  font-size: 36rpx;
  margin-right: 24rpx;
}

.menu-label {
  flex: 1;
  font-size: 30rpx;
  color: #fff;
}

.menu-arrow {
  font-size: 48rpx;
  color: $app-text-muted;
}

.modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.7);
  backdrop-filter: blur(8rpx);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 999;
}

.modal-content {
  @include glass-effect;
  border-radius: 24rpx;
  padding: 40rpx;
  margin: 0 60rpx;
  width: 500rpx;
}

.modal-title {
  display: block;
  font-size: 32rpx;
  font-weight: 600;
  color: #fff;
  margin-bottom: 30rpx;
  text-align: center;
}

.modal-input {
  background: rgba(30, 41, 59, 0.6);
  height: 88rpx;
  border-radius: 16rpx;
  border: 1px solid rgba(148, 163, 184, 0.2);
  margin-bottom: 24rpx;
  padding: 0 24rpx;
  color: #fff;
  font-size: 28rpx;
}

.modal-actions {
  display: flex;
  gap: 20rpx;
  margin-top: 30rpx;
}

.modal-btn {
  flex: 1;
  height: 80rpx;
  line-height: 80rpx;
  border-radius: 40rpx;
  font-size: 28rpx;
  
  &.cancel {
    background: rgba(255, 255, 255, 0.1);
    color: $app-text-sub;
  }
  
  &.confirm {
    background: $uni-color-primary;
    color: #fff;
  }
}
</style>
