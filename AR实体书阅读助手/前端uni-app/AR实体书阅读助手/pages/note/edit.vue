<template>
  <view class="container">
    <view class="header">
      <view class="back-btn" @click="goBack">
        <text class="back-icon">←</text>
      </view>
      <text class="title">读书笔记</text>
      <view class="save-btn" @click="save">
        <text class="save-text">保存</text>
      </view>
    </view>
    
    <view class="book-info" v-if="book">
      <text class="book-title">《{{ book.title }}》</text>
    </view>
    
    <textarea 
      class="note-input" 
      v-model="content" 
      placeholder="写下你的读书感悟..." 
      maxlength="-1"
      :focus="true"
    />
    
    <view class="loading-mask" v-if="loading">
      <text class="loading-text">加载中...</text>
    </view>
  </view>
</template>

<script>
import { getNotes, saveNote } from '../../utils/api.js';

export default {
  data() {
    return {
      book: null,
      content: '',
      userInfo: null,
      loading: false
    };
  },
  onLoad(options) {
    // 检查登录
    const userInfo = uni.getStorageSync('userInfo');
    if (!userInfo) {
      uni.showModal({
        title: '提示',
        content: '请先登录后使用笔记功能',
        showCancel: false,
        success: () => {
          uni.redirectTo({ url: '/pages/login/index' });
        }
      });
      return;
    }
    this.userInfo = userInfo.data; // 注意 api返回的结构 {data: {id, username}}
    
    if (options.book) {
      try {
        this.book = JSON.parse(decodeURIComponent(options.book));
        this.fetchMyNote();
      } catch (e) {
        console.error(e);
      }
    }
  },
  methods: {
    goBack() {
      uni.navigateBack();
    },
    
    async fetchMyNote() {
      this.loading = true;
      try {
        // 获取所有笔记并在前端过滤 (KISS)
        // 优化点：后端增加 book_title 筛选
        const notes = await getNotes(this.userInfo.id);
        const myNote = notes.find(n => n.book_title === this.book.title);
        if (myNote) {
          this.content = myNote.content;
        }
      } catch (err) {
        uni.showToast({ title: '获取笔记失败', icon: 'none' });
      } finally {
        this.loading = false;
      }
    },
    
    async save() {
      if (!this.content.trim()) {
        uni.showToast({ title: '笔记内容不能为空', icon: 'none' });
        return;
      }
      
      uni.showLoading({ title: '保存中...' });
      try {
        await saveNote({
          user_id: this.userInfo.id,
          book_title: this.book.title,
          content: this.content
        });
        uni.hideLoading();
        uni.showToast({ title: '已保存', icon: 'success' });
        
        setTimeout(() => {
          uni.navigateBack();
        }, 1000);
      } catch (err) {
        uni.hideLoading();
        uni.showToast({ title: err, icon: 'none' });
      }
    }
  }
};
</script>

<style lang="scss" scoped>
.container {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: #0f172a; // Match App bg
}

.header {
  height: 88rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 60rpx 24rpx 20rpx;
  background: rgba(15, 23, 42, 0.95);
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}

.back-btn {
  padding: 10rpx;
}

.back-icon {
  font-size: 40rpx;
  color: #fff;
}

.title {
  font-size: 34rpx;
  font-weight: 600;
  color: #fff;
}

.save-btn {
  padding: 10rpx 20rpx;
  background: $uni-color-primary;
  border-radius: 8rpx;
}

.save-text {
  font-size: 28rpx;
  color: #fff;
}

.book-info {
  padding: 20rpx 30rpx;
  background: rgba(30, 41, 59, 0.5);
}

.book-title {
  font-size: 28rpx;
  color: $app-text-muted;
}

.note-input {
  flex: 1;
  width: 100%;
  padding: 30rpx;
  box-sizing: border-box;
  font-size: 30rpx;
  color: #e2e8f0;
  line-height: 1.6;
}

.loading-mask {
  position: absolute;
  top: 0; 
  left: 0; right: 0; bottom: 0;
  background: rgba(0,0,0,0.3);
  display: flex;
  align-items: center;
  justify-content: center;
}
.loading-text {
  color: #fff;
}
</style>
