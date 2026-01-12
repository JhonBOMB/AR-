<template>
  <view class="book-card" v-if="book">
    <view class="header">
      <text class="label">识别到的图书</text>
    </view>
    <!-- 封面图片 -->
    <view class="cover-wrapper" v-if="book.cover_url">
      <image 
        :src="book.cover_url" 
        mode="aspectFit"
        class="cover-image"
      ></image>
    </view>
    <view class="body">
      <text class="title">{{ book.title }}</text>
      <text class="author">作者：{{ book.author || '未知' }}</text>
      <text class="rating">评分：{{ book.rating || '暂无' }}</text>
      <text class="summary">{{ book.summary || '暂无简介' }}</text>
      <view class="tags" v-if="book.tags && book.tags.length">
        <view
          class="tag"
          v-for="(tag, index) in book.tags"
          :key="index"
        >
          {{ tag }}
        </view>
      </view>
    </view>
    
    <!-- 推荐书籍 -->
    <view class="recommendations" v-if="recommendations.length > 0">
      <view class="rec-header">
        <text class="rec-title">猜你喜欢</text>
      </view>
      <scroll-view scroll-x="true" class="rec-list">
        <view 
          class="rec-item" 
          v-for="(item, index) in recommendations" 
          :key="index"
          @click="viewBook(item)"
        >
          <image :src="item.cover_url || '/static/book_placeholder.png'" mode="aspectFill" class="rec-cover"></image>
          <text class="rec-name">{{ item.title }}</text>
        </view>
      </scroll-view>
    </view>
    
    <view class="actions">
       <button class="action-btn chat-btn" @click="startChat">
         <text class="icon">🤖</text> 伴读
       </button>
       <button class="action-btn share-btn" @click="openPoster">
         <text class="icon">🔗</text> 分享
       </button>
       <button class="action-btn note-btn" @click="editNote">
         <text class="icon">📝</text> 笔记
       </button>
    </view>
    
    <SharePoster 
      :show="showPoster" 
      :book="book" 
      @close="showPoster = false"
    />
  </view>
</template>

<script>
import { getRecommendations } from '../utils/api.js';
import SharePoster from './SharePoster.vue';

export default {
  name: 'BookCard',
  components: {
    SharePoster
  },
  props: {
    book: {
      type: Object,
      default: null
    }
  },
  data() {
    return {
      recommendations: [],
      showPoster: false
    };
  },
  watch: {
    book: {
      handler(newVal) {
        if (newVal) {
          this.fetchRecs();
        }
      },
      immediate: true
    }
  },
  methods: {
    async fetchRecs() {
      if (!this.book || !this.book.title) return;
      // 优先用 ISBN (如果有)，否则用标题
      const query = this.book.isbn || this.book.title;
      this.recommendations = await getRecommendations(query);
    },
    viewBook(book) {
      // 点击推荐书籍，暂时只提示，后续可跳转详情
      uni.showToast({
        title: '书名: ' + book.title,
        icon: 'none'
      });
    },
    openPoster() {
      this.showPoster = true;
    },
    startChat() {
      // 传递书籍信息到聊天页面
      const bookStr = encodeURIComponent(JSON.stringify(this.book));
      uni.navigateTo({
        url: `/pages/chat/index?book=${bookStr}`
      });
    },
    editNote() {
      // 检查登录状态
      const userInfo = uni.getStorageSync('userInfo');
      if (!userInfo) {
        uni.showModal({
          title: '提示',
          content: '请先登录后使用笔记功能',
          confirmText: '去登录',
          success: (res) => {
            if (res.confirm) {
              uni.navigateTo({ url: '/pages/login/index' });
            }
          }
        });
        return;
      }
      
      const bookStr = encodeURIComponent(JSON.stringify(this.book));
      uni.navigateTo({
        url: `/pages/note/edit?book=${bookStr}`
      });
    }
  }
};
</script>

<style lang="scss" scoped>
.book-card {
  margin-top: 20rpx;
  padding: 24rpx;
  border-radius: 24rpx;
  @include glass-effect;
  // background: rgba(15, 23, 42, 0.92); // Replaced by glass-effect
  // border: 1px solid rgba(148, 163, 184, 0.6); // Replaced by glass-effect
  box-shadow: 0 20rpx 40rpx -10rpx rgba(0, 0, 0, 0.5);
  animation: slideUp 0.4s ease-out;
}

@keyframes slideUp {
  from { opacity: 0; transform: translateY(20rpx); }
  to { opacity: 1; transform: translateY(0); }
}

.header {
  margin-bottom: 8rpx;
}

.label {
  font-size: 24rpx;
  color: #a5b4fc;
}

.cover-wrapper {
  margin-top: 12rpx;
  display: flex;
  justify-content: center;
  align-items: center;
}

.cover-image {
  max-width: 100%;
  max-height: 400rpx;
  border-radius: 12rpx;
}

.body {
  margin-top: 12rpx;
}

.title {
  font-size: 32rpx;
  font-weight: 600;
}

.author,
.rating {
  margin-top: 6rpx;
  font-size: 24rpx;
  color: #d1d5db;
}

.summary {
  margin-top: 10rpx;
  font-size: 24rpx;
  color: #9ca3af;
}

.tags {
  margin-top: 12rpx;
  flex-direction: row;
  flex-wrap: wrap;
  display: flex;
}

.tag {
  padding: 4rpx 12rpx;
  border-radius: 999rpx;
  border: 1px solid rgba(129, 140, 248, 0.8);
  color: #c7d2fe;
  font-size: 20rpx;
  margin-right: 10rpx;
  margin-bottom: 6rpx;
}


.actions {
  margin-top: 24rpx;
  display: flex;
  justify-content: flex-end;
}

.action-btn {
  height: 64rpx;
  line-height: 62rpx;
  border-radius: 32rpx;
  display: flex;
  align-items: center;
  font-size: 26rpx;
  padding: 0 32rpx;
  margin-left: 20rpx;
}

.share-btn {
  background: rgba(99, 102, 241, 0.2);
  border: 1px solid rgba(129, 140, 248, 0.3);
  color: #c7d2fe;
}

.chat-btn {
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  color: #fff;
  border: none;
  box-shadow: 0 4rpx 12rpx rgba(99, 102, 241, 0.4);
}

.note-btn {
  background: rgba(34, 197, 94, 0.2);
  border: 1px solid rgba(34, 197, 94, 0.3);
  color: #4ade80;
}

.icon {
  margin-right: 8rpx;
  font-size: 24rpx;
}


/* 推荐区域样式 */
.recommendations {
  margin-top: 24rpx;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  padding-top: 20rpx;
}

.rec-title {
  font-size: 26rpx;
  color: #a5b4fc;
  margin-bottom: 12rpx;
  display: block;
}

.rec-list {
  white-space: nowrap;
  width: 100%;
}

.rec-item {
  display: inline-block;
  width: 140rpx;
  margin-right: 20rpx;
  vertical-align: top;
}

.rec-cover {
  width: 140rpx;
  height: 200rpx;
  border-radius: 8rpx;
  background-color: #1e293b;
}

.rec-name {
  display: block;
  font-size: 20rpx;
  color: #e2e8f0;
  margin-top: 8rpx;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}
</style>


