<template>
  <view class="page">
    <view class="header">
      <view class="header-left" @click="goBack">
        <text class="back-icon">←</text>
        <text class="title">历史记录</text>
      </view>
      <view class="clear-btn" @click="clearHistory">
        <text>清空</text>
      </view>
    </view>
    
    <!-- 统计卡片 -->
    <view class="stats-card" v-if="historyList.length > 0">
      <view class="stat-item">
        <text class="stat-num">{{ stats.totalBooks }}</text>
        <text class="stat-label">阅读(本)</text>
      </view>
      <view class="stat-item">
        <text class="stat-num">{{ stats.totalWords }}</text>
        <text class="stat-label">生词(个)</text>
      </view>
      <view class="stat-item">
        <text class="stat-num category-text">{{ stats.favoriteCategory }}</text>
        <text class="stat-label">最爱分类</text>
      </view>
    </view>
    
    <scroll-view scroll-y class="list-container">
      <view v-if="historyList.length === 0" class="empty-state">
        <text class="empty-text">暂无历史记录</text>
      </view>
      
      <view 
        v-for="item in historyList" 
        :key="item.id" 
        class="history-item"
        @click="viewDetail(item)"
      >
        <!-- 书籍类型 -->
        <view v-if="item.type === 'book'" class="item-content book-item">
          <image 
            v-if="item.cover_url" 
            :src="item.cover_url" 
            mode="aspectFill" 
            class="item-cover"
          ></image>
          <view class="item-info">
            <view class="item-header">
              <text class="item-tag book-tag">书籍</text>
              <text class="item-date">{{ formatDate(item.timestamp) }}</text>
            </view>
            <text class="item-title">{{ item.title }}</text>
            <text class="item-subtitle">{{ item.author }}</text>
          </view>
        </view>
        
        <!-- 单词类型 -->
        <view v-else class="item-content word-item">
          <view class="item-info">
            <view class="item-header">
              <text class="item-tag word-tag">生词</text>
              <text class="item-date">{{ formatDate(item.timestamp) }}</text>
            </view>
            <text class="item-title">{{ item.word }}</text>
            <text class="item-subtitle">{{ item.translation }}</text>
          </view>
        </view>
        
        <view class="delete-btn" @click.stop="deleteItem(item.id)">×</view>
      </view>
    </scroll-view>
  </view>
</template>

<script>
import { HistoryManager } from '@/utils/history.js';

export default {
  data() {
    return {
      historyList: [],
      stats: {
        totalBooks: 0,
        totalWords: 0,
        favoriteCategory: '--',
        recentCount: 0
      }
    };
  },
  onShow() {
    this.refreshList();
  },
  methods: {
    async refreshList() {
      uni.showLoading({ title: '加载中' });
      this.historyList = await HistoryManager.fetchList();
      this.stats = HistoryManager.getStats(this.historyList);
      uni.hideLoading();
    },
    goBack() {
      uni.navigateBack();
    },
    clearHistory() {
      uni.showModal({
        title: '提示',
        content: '确定要清空所有记录吗？',
        success: async (res) => {
          if (res.confirm) {
            await HistoryManager.clear();
            this.refreshList();
          }
        }
      });
    },
    async deleteItem(id) {
       uni.showModal({
        title: '提示',
        content: '确定删除这条记录吗？',
        success: async (res) => {
          if (res.confirm) {
            await HistoryManager.delete(id);
            this.refreshList();
          }
        }
      });
    },
    formatDate(timestamp) {
      if (!timestamp) return '';
      const date = new Date(timestamp);
      return `${date.getMonth() + 1}/${date.getDate()} ${date.getHours()}:${String(date.getMinutes()).padStart(2, '0')}`;
    },
    viewDetail(item) {
      // 简单的处理：跳回首页并带上数据
      // 实际项目中可以跳转到详情页
      uni.setStorageSync('temp_detail', item);
      uni.navigateBack();
    }
  }
};
</script>

<style lang="scss" scoped>
.page {
  background: radial-gradient(circle at top left, #1e293b, #0f172a);
  min-height: 100vh;
  padding: 0 30rpx;
  color: $app-text-main;
  box-sizing: border-box;
}

.header {
  height: 88rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: 60rpx; // Adapt for status bar
  margin-bottom: 40rpx;
}

.header-left {
  display: flex;
  align-items: center;
}

.back-icon {
  font-size: 40rpx;
  margin-right: 20rpx;
  color: $app-text-main;
}

.title {
  font-size: 36rpx;
  font-weight: 700;
  letter-spacing: 1rpx;
}

.clear-btn {
  font-size: 26rpx;
  color: $app-text-sub;
  padding: 10rpx 20rpx;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 999rpx;
  
  &:active {
    background: rgba(255, 255, 255, 0.1);
  }
}

.stats-card {
  @include glass-effect;
  border-radius: 24rpx;
  padding: 30rpx;
  margin-bottom: 30rpx;
  display: flex;
  justify-content: space-around;
  border: 1px solid rgba(139, 92, 246, 0.2);
  background: linear-gradient(135deg, rgba(30, 41, 59, 0.6), rgba(15, 23, 42, 0.8));
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.stat-num {
  font-size: 44rpx;
  font-weight: 800;
  color: #fff;
  margin-bottom: 8rpx;
  text-shadow: 0 4rpx 10rpx rgba(0,0,0,0.3);
}

.category-text {
  font-size: 30rpx;
  max-width: 160rpx;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  line-height: 60rpx;
  color: $uni-color-primary;
}

.stat-label {
  font-size: 22rpx;
  color: $app-text-muted;
  text-transform: uppercase;
  letter-spacing: 1rpx;
}


.list-container {
  height: calc(100vh - 400rpx);
}

.empty-state {
  display: flex;
  justify-content: center;
  padding-top: 200rpx;
}

.empty-text {
  color: $app-text-muted;
  font-size: 28rpx;
}

.history-item {
  @include glass-effect;
  border-radius: 20rpx;
  margin-bottom: 24rpx;
  padding: 24rpx;
  position: relative;
  transition: transform 0.2s;
  
  &:active {
    transform: scale(0.98);
  }
}

.item-content {
  display: flex;
  align-items: center;
}

.item-cover {
  width: 100rpx;
  height: 140rpx;
  border-radius: 12rpx;
  margin-right: 24rpx;
  background: #334155;
  box-shadow: 0 4rpx 10rpx rgba(0,0,0,0.3);
}

.item-info {
  flex: 1;
}

.item-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10rpx;
}

.item-tag {
  font-size: 20rpx;
  padding: 4rpx 12rpx;
  border-radius: 8rpx;
  font-weight: 500;
}

.book-tag {
  background: rgba(34, 197, 94, 0.15);
  color: #4ade80;
  border: 1px solid rgba(34, 197, 94, 0.2);
}

.word-tag {
  background: rgba(129, 140, 248, 0.15);
  color: #818cf8;
  border: 1px solid rgba(129, 140, 248, 0.2);
}

.item-date {
  font-size: 22rpx;
  color: $app-text-muted;
}

.item-title {
  font-size: 32rpx;
  font-weight: 600;
  display: block;
  margin-bottom: 8rpx;
  color: $app-text-main;
}

.item-subtitle {
  font-size: 26rpx;
  color: $app-text-sub;
  display: block;
}

.delete-btn {
  position: absolute;
  top: 24rpx;
  right: 24rpx;
  color: $app-text-muted;
  font-size: 36rpx;
  padding: 0 10rpx;
  opacity: 0.6;
}
</style>
