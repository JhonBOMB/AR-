<template>
  <view class="container">
    <view class="header">
      <!-- 原生导航栏左侧返回 -->
    </view>
    
    <!-- Loading状态 -->
    <view v-if="loading" class="loading-state">
      <view class="loading-spinner"></view>
      <text class="loading-text">加载中...</text>
    </view>
    
    <!-- 空状态 -->
    <view v-else-if="books.length === 0" class="empty-state">
      <text class="empty-icon">📚</text>
      <text class="empty-title">还没有阅读记录</text>
      <text class="empty-subtitle">快去扫描书籍吧！</text>
      <button class="go-scan-btn" @click="goBack">
        <text>去扫描</text>
      </button>
    </view>
    
    <!-- 书架场景 -->
    <view v-else class="scene">
      <view class="shelf" :style="{ transform: `rotateY(${rotation}deg)` }">
        <view 
          class="book-item" 
          v-for="(book, index) in books" 
          :key="book.id || index"
          :style="getBookStyle(index)"
          @click="viewBookDetail(book)"
        >
          <image :src="book.cover_url || '/static/book_placeholder.png'" mode="aspectFill" class="book-cover"></image>
          <view class="book-spine"></view>
        </view>
      </view>
    </view>
    
    <view class="controls">
      <text class="hint">左右滑动旋转书架</text>
      <view class="selected-info" v-if="selectedBook">
        <text class="selected-title">{{ selectedBook.title }}</text>
        <text class="selected-author">{{ selectedBook.author }}</text>
      </view>
    </view>
  </view>
</template>

<script>
import { HistoryManager } from '@/utils/history.js';

export default {
  data() {
    return {
      books: [],
      rotation: 0,
      startX: 0,
      selectedIndex: 0,
      loading: true // 添加loading状态
    };
  },
  computed: {
    selectedBook() {
      return this.books[this.selectedIndex] || null;
    }
  },
  onLoad() {
    this.loadBooks();
  },
  methods: {
    loadBooks() {
      this.loading = true;
      try {
        // 从历史记录获取书籍
        const history = HistoryManager.getAll();
        this.books = history.filter(item => item.type === 'book');
        if (this.books.length > 0) {
          this.selectedIndex = Math.floor(this.books.length / 2);
        }
      } catch (error) {
        console.error('加载书架失败:', error);
        uni.showToast({
          title: '加载失败',
          icon: 'none'
        });
      } finally {
        this.loading = false;
      }
    },
    getBookStyle(index) {
      const count = this.books.length;
      const angleStep = 360 / Math.max(count, 1);
      const angle = index * angleStep;
      const radius = 260; // 半径
      
      return {
        transform: `rotateY(${angle}deg) translateZ(${radius}px)`
      };
    },
    selectBook(index) {
      this.selectedIndex = index;
      // 旋转到该书正面
      const count = this.books.length;
      const angleStep = 360 / Math.max(count, 1);
      this.rotation = - (index * angleStep);
    },
    // 新增：查看书籍详情
    viewBookDetail(book) {
      if (!book) return;
      
      // 震动反馈
      uni.vibrateShort();
      
      // 跳转到历史详情页（可以复用result页面）
      uni.showModal({
        title: book.title,
        content: `作者：${book.author || '未知'}\n\n${book.summary || '暂无简介'}`,
        confirmText: '知道了',
        showCancel: false
      });
    },
    // 返回首页
    goBack() {
      uni.navigateBack();
    }
  },
  // 简单的触摸旋转逻辑
  onTouchStart(e) {
    this.startX = e.touches[0].pageX;
  },
  onTouchMove(e) {
    const deltaX = e.touches[0].pageX - this.startX;
    this.rotation += deltaX * 0.5;
    this.startX = e.touches[0].pageX;
  }
};
</script>

<style lang="scss" scoped>
.container {
  background: radial-gradient(circle at center bottom, #1e293b 0%, #0f172a 100%);
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  perspective: 1000px;
}

.scene {
  flex: 1;
  display: flex;
  justify-content: center;
  align-items: center;
  perspective: 1200px;
  margin-top: 100rpx;
  position: relative;
  
  // 底部光晕
  &::before {
    content: '';
    position: absolute;
    bottom: -100rpx;
    left: 50%;
    transform: translateX(-50%);
    width: 600rpx;
    height: 200rpx;
    background: radial-gradient(ellipse at center, rgba(99, 102, 241, 0.3) 0%, transparent 70%);
    filter: blur(40rpx);
    pointer-events: none;
  }
}

.shelf {
  position: relative;
  width: 200rpx;
  height: 300rpx;
  transform-style: preserve-3d;
  transition: transform 0.6s cubic-bezier(0.2, 0.8, 0.2, 1);
}

.book-item {
  position: absolute;
  width: 200rpx;
  height: 300rpx;
  left: 0;
  top: 0;
  transform-style: preserve-3d;
  transition: all 0.6s ease;
}

.book-cover {
  width: 100%;
  height: 100%;
  border-radius: 6rpx;
  box-shadow: 0 4rpx 10rpx rgba(0,0,0,0.5);
  backface-visibility: hidden;
  border: 1px solid rgba(255,255,255,0.1);
  
  // 倒影效果
  -webkit-box-reflect: below 4rpx linear-gradient(transparent 60%, rgba(255,255,255,0.2));
}

.controls {
  height: 300rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: linear-gradient(to top, #0f172a, transparent);
  z-index: 10;
}

.hint {
  color: $app-text-muted;
  font-size: 24rpx;
  margin-bottom: 30rpx;
  letter-spacing: 2rpx;
  text-transform: uppercase;
  opacity: 0.7;
}

.selected-info {
  text-align: center;
  margin-top: 20rpx;
  animation: fadeIn 0.3s ease-out;
}

.selected-title {
  display: block;
  font-size: 36rpx;
  color: #fff;
  font-weight: bold;
  margin-bottom: 12rpx;
  text-shadow: 0 4rpx 8rpx rgba(0,0,0,0.5);
}

// Loading状态
.loading-state {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.loading-spinner {
  width: 80rpx;
  height: 80rpx;
  border: 4rpx solid rgba(99, 102, 241, 0.2);
  border-top-color: $uni-color-primary;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.loading-text {
  margin-top: 30rpx;
  font-size: 28rpx;
  color: $app-text-sub;
}

// 空状态
.empty-state {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60rpx;
}

.empty-icon {
  font-size: 120rpx;
  margin-bottom: 40rpx;
  opacity: 0.5;
}

.empty-title {
  font-size: 32rpx;
  color: #fff;
  font-weight: 600;
  margin-bottom: 16rpx;
}

.empty-subtitle {
  font-size: 26rpx;
  color: $app-text-sub;
  margin-bottom: 50rpx;
}

.go-scan-btn {
  background: $uni-color-primary;
  color: white;
  padding: 0 50rpx;
  height: 80rpx;
  line-height: 80rpx;
  border-radius: 40rpx;
  font-size: 28rpx;
  font-weight: 500;
  box-shadow: 0 8rpx 20rpx rgba(99, 102, 241, 0.4);
  border: none;
  
  &:active {
    transform: scale(0.95);
    opacity: 0.9;
  }
}

.selected-author {
  font-size: 26rpx;
  color: $app-text-sub;
}
</style>
