<template>
  <view class="container">
    <view class="header">
      <view class="back-btn" @click="goBack">
        <text class="back-icon">←</text>
      </view>
    </view>
    
    <view class="content">
      <text class="title">{{ isRegister ? '创建账号' : '欢迎回来' }}</text>
      <text class="subtitle">{{ isRegister ? '注册后开启云端同步之旅' : '登录以同步您的笔记和阅读记录' }}</text>
      
      <view class="form">
        <input 
          class="input" 
          type="text" 
          v-model="username" 
          placeholder="用户名" 
          placeholder-class="input-placeholder"
        />
        <input 
          class="input" 
          type="text" 
          password 
          v-model="password" 
          placeholder="密码" 
          placeholder-class="input-placeholder"
        />
        
        <button class="submit-btn" @click="handleSubmit" :loading="loading">
          {{ isRegister ? '注册' : '登录' }}
        </button>
      </view>
      
      <view class="footer">
        <text class="switch-text">{{ isRegister ? '已有账号？' : '还没有账号？' }}</text>
        <text class="switch-btn" @click="toggleMode">{{ isRegister ? '去登录' : '去注册' }}</text>
      </view>
    </view>
  </view>
</template>

<script>
import { login, register } from '../../utils/api.js';

export default {
  data() {
    return {
      isRegister: false,
      username: '',
      password: '',
      loading: false
    };
  },
  methods: {
    goBack() {
      uni.navigateBack();
    },
    toggleMode() {
      this.isRegister = !this.isRegister;
    },
    async handleSubmit() {
      if (!this.username || !this.password) {
        uni.showToast({ title: '请输入用户名和密码', icon: 'none' });
        return;
      }
      
      this.loading = true;
      try {
        let res;
        if (this.isRegister) {
          res = await register(this.username, this.password);
          uni.showToast({ title: '注册成功，请登录', icon: 'success' });
          this.isRegister = false; // Switch to login
        } else {
          res = await login(this.username, this.password);
          // 保存用户信息 (包装成统一格式)
          uni.setStorageSync('userInfo', { data: res });
          
          // 同步云端历史记录
          this.syncCloudHistory(res.id);
          
          uni.showToast({ title: '登录成功', icon: 'success' });
          
          setTimeout(() => {
            uni.navigateBack();
          }, 1500);
        }
      } catch (err) {
        uni.showToast({ title: err, icon: 'none' });
      } finally {
        this.loading = false;
      }
    },
    async syncCloudHistory(userId) {
      try {
        const { getHistory } = require('../../utils/api.js');
        const cloudHistory = await getHistory(userId);
        
        // 获取本地历史
        const HISTORY_KEY = 'scan_history';
        const localHistory = JSON.parse(uni.getStorageSync(HISTORY_KEY) || '[]');
        
        // 合并：云端记录优先，去重
        const mergedHistory = [...cloudHistory];
        const cloudIds = new Set(cloudHistory.map(h => h.id));
        
        localHistory.forEach(localItem => {
          if (!cloudIds.has(localItem.id)) {
            mergedHistory.push(localItem);
          }
        });
        
        // 按时间排序
        mergedHistory.sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp));
        
        // 保存合并后的历史
        uni.setStorageSync(HISTORY_KEY, JSON.stringify(mergedHistory));
        
        console.log('云端历史同步成功', mergedHistory.length);
      } catch (err) {
        console.error('同步云端历史失败', err);
        // 失败不影响登录流程
      }
    }
  }
};
</script>

<style lang="scss" scoped>
.container {
  padding: 0 40rpx;
  height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  height: 88rpx;
  padding-top: 60rpx;
  display: flex;
  align-items: center;
}

.back-icon {
  font-size: 40rpx;
  color: $app-text-main;
}

.content {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding-bottom: 200rpx;
}

.title {
  font-size: 56rpx;
  font-weight: bold;
  color: #fff;
  margin-bottom: 20rpx;
}

.subtitle {
  font-size: 28rpx;
  color: $app-text-muted;
  margin-bottom: 80rpx;
}

.form {
  width: 100%;
}

.input {
  background: rgba(30, 41, 59, 0.6);
  height: 100rpx;
  border-radius: 24rpx;
  border: 1px solid rgba(148, 163, 184, 0.2);
  margin-bottom: 30rpx;
  padding: 0 40rpx;
  color: #fff;
  font-size: 30rpx;
  
  &:focus {
    border-color: $uni-color-primary;
  }
}

.input-placeholder {
  color: #64748b;
}

.submit-btn {
  margin-top: 60rpx;
  background: linear-gradient(135deg, $uni-color-primary, #6366f1);
  color: #fff;
  height: 100rpx;
  line-height: 100rpx;
  border-radius: 50rpx;
  font-size: 32rpx;
  font-weight: 600;
  box-shadow: 0 8rpx 20rpx rgba(99, 102, 241, 0.4);
  
  &:active {
    transform: scale(0.98);
  }
}

.footer {
  margin-top: 40rpx;
  display: flex;
  justify-content: center;
}

.switch-text {
  color: $app-text-muted;
  font-size: 28rpx;
}

.switch-btn {
  color: $uni-color-primary;
  font-size: 28rpx;
  margin-left: 10rpx;
  font-weight: 600;
}
</style>
