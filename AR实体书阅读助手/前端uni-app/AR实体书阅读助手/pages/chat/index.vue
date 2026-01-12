<template>
  <view class="container">
    <view class="header">
      <view class="back-btn" @click="goBack">
        <text class="back-icon">←</text>
      </view>
      <text class="title">与书对话</text>
      <view class="placeholder"></view>
    </view>
    
    <!-- 聊天内容区域 -->
    <scroll-view 
      class="chat-list" 
      scroll-y 
      :scroll-top="scrollTop"
      :scroll-with-animation="true"
    >
      <view class="padding-space"></view>
      
      <view class="message-item" v-for="(msg, index) in messages" :key="index">
        <!-- 时间戳 (每5分钟显示一次) -->
        <view class="time-stamp" v-if="shouldShowTime(index)">
          {{ formatTime(msg.timestamp) }}
        </view>
        
        <view class="msg-row" :class="msg.role === 'user' ? 'msg-right' : 'msg-left'">
          <!-- 头像 -->
          <view class="avatar" v-if="msg.role === 'assistant'">
            <image :src="bookCover || '/static/book_placeholder.png'" mode="aspectFill" class="avatar-img"></image>
          </view>
          
          <!-- 消息气泡 -->
          <view class="bubble" :class="msg.role">
            <text class="content">{{ msg.content }}</text>
            <view class="loading-dots" v-if="msg.loading">
              <text class="dot">.</text><text class="dot">.</text><text class="dot">.</text>
            </view>
          </view>
          
          <!-- 用户头像 -->
          <view class="avatar" v-if="msg.role === 'user'">
            <view class="user-avatar">我</view>
          </view>
        </view>
      </view>
      
      <view class="padding-bottom"></view>
    </scroll-view>
    
    <!-- 底部输入框 -->
    <view class="input-area">
      <input 
        class="input-box" 
        type="text" 
        v-model="inputText" 
        confirm-type="send"
        @confirm="sendMessage"
        placeholder="问问关于这本书的问题..." 
        :disabled="isSending"
      />
      <button 
        class="send-btn" 
        :class="{ disabled: !inputText.trim() || isSending }"
        @click="sendMessage"
      >
        发送
      </button>
    </view>
  </view>
</template>

<script>
import { BASE_URL } from '@/config.js';

export default {
  data() {
    return {
      book: {},
      bookCover: '',
      messages: [],
      inputText: '',
      scrollTop: 0,
      isSending: false
    };
  },
  onLoad(options) {
    if (options.book) {
      try {
        this.book = JSON.parse(decodeURIComponent(options.book));
        this.bookCover = this.book.cover_url;
        
        // 开场白
        this.addMessage('assistant', `你好！我是《${this.book.title}》的导读助手。你可以问我任何关于这本书的问题，或者让我给你讲讲书中的精彩故事。`);
      } catch (e) {
        console.error('书籍参数解析失败', e);
      }
    }
  },
  methods: {
    goBack() {
      uni.navigateBack();
    },
    
    addMessage(role, content, loading = false) {
      this.messages.push({
        role,
        content,
        timestamp: new Date().getTime(),
        loading
      });
      this.scrollToBottom();
    },
    
    updateLastMessage(content) {
      const lastMsg = this.messages[this.messages.length - 1];
      if (lastMsg && lastMsg.role === 'assistant') {
        lastMsg.content = content;
        lastMsg.loading = false;
        this.scrollToBottom();
      }
    },
    
    scrollToBottom() {
      this.$nextTick(() => {
        this.scrollTop = this.messages.length * 1000;
      });
    },
    
    async sendMessage() {
      const text = this.inputText.trim();
      if (!text || this.isSending) return;
      
      this.inputText = '';
      this.isSending = true;
      this.addMessage('user', text);
      
      // 添加助手加载态消息
      this.addMessage('assistant', '', true);
      
      // 准备请求数据
      // 过滤掉 loading 状态和 timestamp
      const history = this.messages
        .filter(m => !m.loading)
        .map(m => ({ role: m.role, content: m.content }));
        
      try {
        const requestTask = uni.request({
          url: BASE_URL + '/api/chat',
          method: 'POST',
          header: {
            'Content-Type': 'application/json'
          },
          data: {
            book: this.book,
            messages: history
          },
          timeout: 60000, // AI回复可能较慢，增加超时
          success: (res) => {
            if (res.data && res.data.code === 0) {
                // 更新消息内容
                this.updateLastMessage(res.data.data);
            } else {
                this.updateLastMessage('抱歉，AI 暂时无法回答。' + (res.data.msg || ''));
            }
          },
          fail: (err) => {
             console.error('Request failed', err);
             this.updateLastMessage('抱歉，网络连接出了点问题。');
          },
          complete: () => {
             this.isSending = false;
          }
        });
        
      } catch (e) {
        this.updateLastMessage('发生错误: ' + e.message);
        this.isSending = false;
      }

    },
    
    shouldShowTime(index) {
      if (index === 0) return true;
      const current = this.messages[index].timestamp;
      const prev = this.messages[index - 1].timestamp;
      return current - prev > 5 * 60 * 1000;
    },
    
    formatTime(timestamp) {
      const date = new Date(timestamp);
      return `${date.getHours()}:${String(date.getMinutes()).padStart(2, '0')}`;
    }
  }
};
</script>

<style lang="scss" scoped>
.container {
  background: radial-gradient(circle at top right, #1e293b, #0f172a);
  height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  height: 88rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 60rpx 24rpx 20rpx;
  // background: rgba(15, 23, 42, 0.95); // Replaced
  background: rgba(15, 23, 42, 0.7);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  z-index: 10;
}

.back-btn, .placeholder {
  width: 60rpx;
}

.back-icon {
  font-size: 40rpx;
  color: #fff;
}

.title {
  color: #fff;
  font-size: 34rpx;
  font-weight: 600;
  letter-spacing: 1rpx;
}

.chat-list {
  flex: 1;
  padding: 0 24rpx;
  box-sizing: border-box;
}

.padding-space {
  height: 20rpx;
}

.padding-bottom {
  height: 40rpx;
}

.time-stamp {
  text-align: center;
  font-size: 22rpx;
  color: $app-text-muted;
  margin: 30rpx 0;
}

.msg-row {
  display: flex;
  margin-bottom: 30rpx;
  align-items: flex-start;
}

.msg-right {
  flex-direction: row-reverse;
}

.avatar {
  width: 80rpx;
  height: 80rpx;
  border-radius: 20rpx;
  overflow: hidden;
  background: #334155;
  flex-shrink: 0;
  box-shadow: 0 4rpx 10rpx rgba(0,0,0,0.3);
}

.avatar-img {
  width: 100%;
  height: 100%;
}

.user-avatar {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, $uni-color-primary, #8b5cf6);
  color: #fff;
  font-size: 28rpx;
}

.bubble {
  max-width: 70%;
  padding: 24rpx 30rpx;
  border-radius: 24rpx;
  font-size: 28rpx;
  line-height: 1.6;
  position: relative;
  margin: 0 24rpx;
  box-shadow: 0 4rpx 12rpx rgba(0,0,0,0.1);
}

.bubble.assistant {
  background: rgba(30, 41, 59, 0.85);
  color: #e2e8f0;
  border-top-left-radius: 4rpx;
  border: 1px solid rgba(148, 163, 184, 0.1);
}

.bubble.user {
  background: linear-gradient(135deg, $uni-color-primary, #4f46e5);
  color: #fff;
  border-top-right-radius: 4rpx;
}

.input-area {
  background: rgba(15, 23, 42, 0.8);
  backdrop-filter: blur(12px);
  padding: 24rpx 24rpx 50rpx; /* 适配 iPhone X 底部 */
  display: flex;
  align-items: center;
  border-top: 1px solid rgba(255, 255, 255, 0.05);
}

.input-box {
  flex: 1;
  height: 88rpx;
  background: rgba(51, 65, 85, 0.6);
  border-radius: 44rpx;
  padding: 0 36rpx;
  color: #fff;
  font-size: 28rpx;
  margin-right: 24rpx;
  border: 1px solid rgba(255, 255, 255, 0.05);
}

.send-btn {
  width: 120rpx;
  height: 88rpx;
  line-height: 88rpx;
  background: linear-gradient(135deg, $uni-color-primary, #6366f1);
  color: #fff;
  font-size: 28rpx;
  border-radius: 44rpx;
  padding: 0;
  font-weight: 600;
  
  &.disabled {
    opacity: 0.5;
    background: #475569;
  }
}

.loading-dots {
  display: inline-block;
}

.dot {
  animation: dot 1.5s infinite;
  opacity: 0;
  margin-left: 2rpx;
}

.dot:nth-child(1) { animation-delay: 0s; }
.dot:nth-child(2) { animation-delay: 0.5s; }
.dot:nth-child(3) { animation-delay: 1s; }

@keyframes dot {
  0% { opacity: 0; }
  50% { opacity: 1; }
  100% { opacity: 0; }
}
</style>
