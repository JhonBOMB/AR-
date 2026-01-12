<template>
  <view class="container">
    <!-- Add Highlight FAB -->
    <view class="fab" @click="showAddDialog = true">
      <text class="fab-icon">+</text>
    </view>

    <!-- Highlights List -->
    <view class="highlights-list">
      <view class="highlight-item" v-for="item in highlights" :key="item.id">
        <view class="highlight-header">
          <text class="book-title">{{ item.book_title }}</text>
          <view class="delete-btn" @click="confirmDelete(item.id)">
            <text>🗑️</text>
          </view>
        </view>
        <text class="highlight-content">"{{ item.content }}"</text>
        <text class="highlight-meta" v-if="item.page_number">页码: {{ item.page_number }}</text>
        <text class="highlight-date">{{ formatDate(item.created_at) }}</text>
      </view>
      
      <view class="empty-state" v-if="highlights.length === 0">
        <text class="empty-icon">📝</text>
        <text class="empty-text">还没有收藏书摘</text>
        <text class="empty-hint">点击右下角添加你的第一条书摘</text>
      </view>
    </view>

    <!-- Add Dialog -->
    <view class="modal" v-if="showAddDialog" @click="showAddDialog = false">
      <view class="modal-content" @click.stop>
        <text class="modal-title">添加书摘</text>
        <input class="modal-input" v-model="newHighlight.book_title" placeholder="书名" />
        <textarea class="modal-textarea" v-model="newHighlight.content" placeholder="书摘内容" maxlength="500" />
        <input class="modal-input" v-model="newHighlight.page_number" placeholder="页码（可选）" />
        <view class="modal-actions">
          <button class="modal-btn cancel" @click="showAddDialog = false">取消</button>
          <button class="modal-btn confirm" @click="addHighlight">保存</button>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
import { getHighlights, saveHighlight, deleteHighlight } from '../../utils/api.js';

export default {
  data() {
    return {
      highlights: [],
      userInfo: null,
      showAddDialog: false,
      newHighlight: {
        book_title: '',
        content: '',
        page_number: ''
      }
    };
  },
  onLoad() {
    this.loadUserData();
    this.loadHighlights();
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
    async loadHighlights() {
      if (!this.userInfo) return;
      
      try {
        this.highlights = await getHighlights(this.userInfo.id);
      } catch (err) {
        console.error('加载书摘失败', err);
      }
    },
    async addHighlight() {
      if (!this.newHighlight.book_title || !this.newHighlight.content) {
        uni.showToast({ title: '请填写书名和内容', icon: 'none' });
        return;
      }
      
      try {
        await saveHighlight({
          user_id: this.userInfo.id,
          ...this.newHighlight
        });
        uni.showToast({ title: '添加成功', icon: 'success' });
        this.showAddDialog = false;
        this.newHighlight = { book_title: '', content: '', page_number: '' };
        this.loadHighlights();
      } catch (err) {
        uni.showToast({ title: err, icon: 'none' });
      }
    },
    confirmDelete(id) {
      uni.showModal({
        title: '确认删除',
        content: '确定要删除这条书摘吗？',
        success: async (res) => {
          if (res.confirm) {
            try {
              await deleteHighlight(id);
              uni.showToast({ title: '已删除', icon: 'success' });
              this.loadHighlights();
            } catch (err) {
              uni.showToast({ title: err, icon: 'none' });
            }
          }
        }
      });
    },
    formatDate(timestamp) {
      if (!timestamp) return '';
      const date = new Date(timestamp);
      return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`;
    }
  }
};
</script>

<style lang="scss" scoped>
.container {
  min-height: 100vh;
  background: radial-gradient(circle at top center, #1e293b, #0f172a);
  padding: 30rpx;
  padding-bottom: 150rpx;
}

.fab {
  position: fixed;
  bottom: 100rpx;
  right: 40rpx;
  width: 120rpx;
  height: 120rpx;
  border-radius: 60rpx;
  background: linear-gradient(135deg, $uni-color-primary, #8b5cf6);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 8rpx 24rpx rgba(99, 102, 241, 0.6);
  z-index: 100;
  
  &:active {
    transform: scale(0.95);
  }
}

.fab-icon {
  font-size: 64rpx;
  font-weight: 300;
  color: #fff;
}

.highlights-list {
  margin-top: 20rpx;
}

.highlight-item {
  @include glass-effect;
  border-radius: 20rpx;
  padding: 30rpx;
  margin-bottom: 24rpx;
}

.highlight-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16rpx;
}

.book-title {
  font-size: 28rpx;
  font-weight: 600;
  color: $uni-color-primary;
}

.delete-btn {
  font-size: 32rpx;
  padding: 8rpx;
}

.highlight-content {
  display: block;
  font-size: 30rpx;
  line-height: 1.6;
  color: #e2e8f0;
  margin-bottom: 16rpx;
  font-style: italic;
}

.highlight-meta, .highlight-date {
  display: block;
  font-size: 24rpx;
  color: $app-text-muted;
  margin-top: 8rpx;
}

.empty-state {
  text-align: center;
  padding: 120rpx 40rpx;
}

.empty-icon {
  display: block;
  font-size: 120rpx;
  margin-bottom: 30rpx;
  opacity: 0.3;
}

.empty-text {
  display: block;
  font-size: 32rpx;
  color: $app-text-sub;
  margin-bottom: 16rpx;
}

.empty-hint {
  display: block;
  font-size: 26rpx;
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
  max-width: 600rpx;
}

.modal-title {
  display: block;
  font-size: 32rpx;
  font-weight: 600;
  color: #fff;
  margin-bottom: 30rpx;
  text-align: center;
}

.modal-input, .modal-textarea {
  background: rgba(30, 41, 59, 0.6);
  border-radius: 16rpx;
  border: 1px solid rgba(148, 163, 184, 0.2);
  margin-bottom: 24rpx;
  padding: 20rpx 24rpx;
  color: #fff;
  font-size: 28rpx;
  width: 100%;
  box-sizing: border-box;
}

.modal-input {
  height: 88rpx;
}

.modal-textarea {
  height: 240rpx;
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
