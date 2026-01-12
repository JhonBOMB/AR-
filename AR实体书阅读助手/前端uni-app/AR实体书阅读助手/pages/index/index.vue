<template>
  <view class="page-container">
    <scroll-view 
      class="page" 
      scroll-y 
      :scroll-with-animation="true"
      :enable-back-to-top="true"
    >
      <!-- 顶部标题 -->
      <view class="header">
          <view class="app-info">
            <text class="app-title">AR Reading</text>
            <text class="app-subtitle">智能实体书伴侣</text>
          </view>
          <view class="header-actions">
            <view class="icon-btn" @click="goToBookshelf" hover-class="hover-btn">
              <text style="font-size: 36rpx">📚</text>
            </view>
            <view class="icon-btn" @click="goToHistory" hover-class="hover-btn">
              <text style="font-size: 36rpx">🕒</text>
            </view>
            <view class="icon-btn user-btn" @click="goToLogin" hover-class="hover-btn">
              <text style="font-size: 32rpx">{{ userInfo ? userInfo.username[0].toUpperCase() : '👤' }}</text>
            </view>
          </view>

      </view>

      <!-- 模式切换：封面识别 / 生词查询 -->
      <view class="mode-switch">
        <view
          class="mode-btn"
          :class="{ active: mode === 'cover' }"
          @click="mode = 'cover'"
        >
          封面识别
        </view>
        <view
          class="mode-btn"
          :class="{ active: mode === 'word' }"
          @click="mode = 'word'"
        >
          生词查询
        </view>
      </view>

      <!-- 摄像头预览区域（H5 不支持时可降级为占位图） -->
      <view class="camera-wrapper">
        <!-- 小程序 / App 端可直接使用 camera 组件 -->
        <!-- 这里先使用 chooseImage 拍照，再在下方展示 -->
        <view class="scan-line" v-if="!previewImage && mode === 'cover'"></view>
        
        <!-- 四角取景框 -->
        <view class="corner corner-tl"></view>
        <view class="corner corner-tr"></view>
        <view class="corner corner-bl"></view>
        <view class="corner corner-br"></view>
        
        <view class="camera-placeholder" v-if="!previewImage">
          <text class="camera-icon">📷</text>
          <text class="camera-tip">
            点击下方按钮拍摄{{ mode === 'cover' ? '书籍封面' : '生词详情' }}
          </text>
        </view>
        <image
          v-else
          :src="previewImage"
          mode="aspectFit"
          class="preview-image"
        ></image>
      </view>

      <!-- 操作按钮区 -->
      <view class="actions">
        <button
          class="primary-btn"
          type="primary"
          @click="handleShoot"
        >
          {{ loading ? '正在处理...' : (mode === 'cover' ? '拍照并识别封面' : '拍照并查询生词') }}
        </button>
      </view>

      <!-- 加载组件 (骨架屏或Overlay) -->
      <!-- <Loading :show="loading" :text="loadingText" /> -->
      
      <!-- 骨架屏加载 -->
      <SkeletonCard v-if="loading" />

      <!-- 识别结果：封面模式下的书籍信息浮动卡片 -->
      <BookCard v-if="mode === 'cover' && bookInfo && !loading" :book="bookInfo" class="fade-in" />

      <!-- 生词查询：OCR结果 -->
      <TextOCRResult 
        v-if="mode === 'word' && ocrResult && !loading" 
        ref="ocrResultRef"
        :text="ocrResult.text"
        :words="ocrResult.words"
        @word-click="handleWordClick"
        @translate-all="handleTranslateAll"
        class="fade-in"
      />
      
      <!-- 生词查询：单词详情卡片 -->
      <WordCard v-if="mode === 'word' && wordResult && !loading" :result="wordResult" class="fade-in" />
      
      <!-- 底部安全区域 -->
      <view class="safe-area-bottom"></view>
    </scroll-view>
  </view>
</template>

<script>
import BookCard from '@/components/BookCard.vue';
import WordCard from '@/components/WordCard.vue';
import TextOCRResult from '@/components/TextOCRResult.vue';
import Loading from '@/components/Loading.vue';
import SkeletonCard from '@/components/SkeletonCard.vue';
import { recognizeCover, recognizeText, translateWord } from '@/utils/api.js';
import { HistoryManager } from '@/utils/history.js';
import { compressImage } from '@/utils/image.js';

export default {
  components: {
    BookCard,
    WordCard,
    TextOCRResult,
    Loading,
    SkeletonCard
  },
  data() {
    return {
      mode: 'cover', // cover | word
      loading: false,
      loadingText: '加载中...',
      previewImage: '',
      bookInfo: null,
      ocrResult: null,  // OCR识别结果 { text, words }
      wordResult: null,  // 单词查询结果
      userInfo: null
    };
  },
  onShow() {
    // 每次显示页面时刷新用户信息 (处理登录/退出)
    const stored = uni.getStorageSync('userInfo');
    if (stored) {
      this.userInfo = stored.data;
    } else {
      this.userInfo = null;
    }
  },
  methods: {
    goToLogin() {
      if (!this.userInfo) {
        uni.navigateTo({ url: '/pages/login/index' });
      } else {
        // 已登录，跳转到个人中心
        uni.navigateTo({ url: '/pages/profile/index' });
      }
    },
    // 震动反馈
    vibrate() {
      // 检查平台支持
      uni.vibrateShort({
        fail: () => {
          // 如果短震动不支持，尝试长震动
          uni.vibrateLong();
        }
      });
    },

    goToHistory() {
      uni.navigateTo({
        url: '/pages/history/index'
      });
    },

    goToBookshelf() {
      uni.navigateTo({
        url: '/pages/bookshelf/index'
      });
    },

    // 统一拍照入口：实际是调用 chooseImage（拍照）
    handleShoot() {
      // 防止重复点击
      if (this.loading) {
        return;
      }
      
      this.vibrate(); // 按钮震动
      uni.chooseImage({
        count: 1,
        sourceType: ['camera'],
        success: async (res) => {
          const tempFilePath = res.tempFilePaths[0];
          // 预留压缩处理
          const finalPath = await compressImage(tempFilePath);
          this.previewImage = finalPath;

          if (this.mode === 'cover') {
            this.uploadForRecognize(finalPath);
          } else {
            this.uploadForWord();
          }
        },
        fail() {
          uni.showToast({
            title: '未能获取到照片',
            icon: 'none'
          });
        }
      });
    },

    // 上传封面图片，调用 /recognize
    uploadForRecognize(filePath) {
      this.loading = true;
      this.loadingText = '正在识别书籍封面...';
      this.bookInfo = null; // 清空之前的结果
      
      recognizeCover(filePath)
        .then((data) => {
          this.bookInfo = data;
          this.vibrate(); // 成功震动
          
          // 保存历史记录
          HistoryManager.save({
            type: 'book',
            ...data
          });
          
          uni.showToast({
            title: '识别成功',
            icon: 'success',
            duration: 1500
          });
        })
        .catch((msg) => {
          uni.showToast({
            title: msg,
            icon: 'none',
            duration: 2500
          });
        })
        .finally(() => {
          this.loading = false;
        });
    },

    // 上传“包含生词的页面”，当前后端只支持单词字符串
    // 上传图片进行OCR识别
    uploadForWord() {
      this.loading = true;
      this.loadingText = '正在识别文字...';
      this.ocrResult = null;
      this.wordResult = null;
      
      recognizeText(this.previewImage)
        .then((data) => {
          this.ocrResult = data;
          this.vibrate();
          
          uni.showToast({
            title: '识别成功',
            icon: 'success',
            duration: 1500
          });
        })
        .catch((msg) => {
          uni.showToast({
            title: msg,
            icon: 'none',
            duration: 2500
          });
        })
        .finally(() => {
          this.loading = false;
        });
    },
	// 处理单词点击
	handleWordClick(word) {
	  this.wordResult = null;  // 清空之前的结果
	  this.callTranslateApi(word);
	},
	// 处理全文翻译
	handleTranslateAll(text) {
	  console.log('=== 开始全文翻译 ===');
	  console.log('要翻译的文本:', text);
	  
	  // 检查ref是否存在
	  if (!this.$refs.ocrResultRef) {
	    console.error('错误: ocrResultRef引用不存在!');
	    uni.showToast({
	      title: '组件引用错误，请重新识别',
	      icon: 'none',
	      duration: 2500
	    });
	    return;
	  }
	  
	  const ocrRef = this.$refs.ocrResultRef;
	  this.loading = true;
	  this.loadingText = '正在翻译...';
	  
	  translateWord(text)
	    .then((data) => {
	      console.log('全文翻译API返回数据:', data);
	      
	      // 提取翻译文本
	      let translationText = '';
	      if (typeof data === 'string') {
	        translationText = data;
	      } else if (data && data.translation) {
	        translationText = data.translation;
	      } else if (data && data.definition) {
	        translationText = data.definition;
	      } else {
	        console.warn('未能从返回数据中提取翻译文本:', data);
	        translationText = '翻译结果格式异常';
	      }
	      
	      console.log('提取的翻译文本:', translationText);
	      
	      // 设置翻译结果
	      if (ocrRef && ocrRef.setTranslation) {
	        ocrRef.setTranslation(translationText);
	        console.log('成功调用setTranslation方法');
	        
	        this.vibrate();
	        uni.showToast({
	          title: '翻译成功',
	          icon: 'success',
	          duration: 1500
	        });
	      } else {
	        console.error('无法调用setTranslation方法');
	        uni.showToast({
	          title: '组件方法调用失败',
	          icon: 'none',
	          duration: 2500
	        });
	      }
	    })
	    .catch((msg) => {
	      console.error('翻译API调用失败:', msg);
	      
	      // 重置组件的loading状态
	      if (ocrRef && ocrRef.resetTranslating) {
	        ocrRef.resetTranslating();
	      }
	      
	      uni.showToast({
	        title: typeof msg === 'string' ? msg : '翻译失败',
	        icon: 'none',
	        duration: 2500
	      });
	    })
	    .finally(() => {
	      this.loading = false;
	      console.log('=== 全文翻译流程结束 ===');
	    });
	},
    callTranslateApi(word) {
      this.loading = true;
      this.loadingText = '正在翻译...';
      this.wordResult = null; // 清空之前的结果
      
      translateWord(word)
        .then((data) => {
          this.wordResult = data;
          this.vibrate(); // 成功震动
          
          // 保存历史记录
          HistoryManager.save({
            type: 'word',
            ...data
          });
          
          uni.showToast({
            title: '翻译成功',
            icon: 'success',
            duration: 1500
          });
        })
        .catch((msg) => {
          uni.showToast({
            title: msg,
            icon: 'none',
            duration: 2500
          });
        })
        .finally(() => {
          this.loading = false;
        });
    }
  }
};
</script>

<style lang="scss">
.page-container {
  width: 100%;
  height: 100vh;
  background: radial-gradient(circle at top right, #1e293b, #0f172a);
  position: relative;
}

.page {
  width: 100%;
  height: 100%;
  color: $app-text-main;
  padding: 30rpx 30rpx 40rpx;
  box-sizing: border-box;
}

.header {
  margin-top: 100rpx;
  margin-bottom: 50rpx;
  width: 100%;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20rpx;
}

.header-actions {
  display: flex;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 999rpx;
  padding: 8rpx;
}

.icon-btn {
  width: 70rpx;
  height: 70rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  
  &:active {
    background: rgba(255, 255, 255, 0.1);
  }
}

.user-btn {
  background: rgba(99, 102, 241, 0.2); // Indigo tint
  border: 1px solid rgba(99, 102, 241, 0.3);
  color: #c7d2fe;
}

.app-title {
  font-size: 44rpx;
  font-weight: 800;
  color: #fff;
  letter-spacing: 1rpx;
  background: linear-gradient(135deg, #fff 0%, #cbd5e1 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.app-subtitle {
  display: block;
  font-size: 26rpx;
  color: $app-text-sub;
  margin-top: 8rpx;
}

.mode-switch {
  display: flex;
  background: rgba(30, 41, 59, 0.5);
  padding: 8rpx;
  border-radius: 24rpx;
  border: 1px solid rgba(255, 255, 255, 0.05);
  margin-bottom: 30rpx;
}

.mode-btn {
  flex: 1;
  text-align: center;
  padding: 20rpx 0;
  border-radius: 18rpx;
  font-size: 28rpx;
  font-weight: 500;
  color: $app-text-muted;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  
  &.active {
    background: $uni-color-primary;
    color: #fff;
    box-shadow: 0 4rpx 12rpx rgba(99, 102, 241, 0.4);
    font-weight: 600;
  }
}

.camera-wrapper {
  width: 100%;
  height: 500rpx;
  position: relative;
  background: #020617;
  border-radius: 32rpx;
  border: 2rpx solid rgba(255, 255, 255, 0.1);
  overflow: hidden;
  box-shadow: inset 0 0 40rpx rgba(0, 0, 0, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 20rpx;
}

// 扫描线动画
.scan-line {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 4rpx;
  background: linear-gradient(to right, transparent, $uni-color-primary, transparent);
  box-shadow: 0 0 8rpx $uni-color-primary;
  animation: scan 3s linear infinite;
  z-index: 10;
}

@keyframes scan {
  0% { transform: translateY(0); opacity: 0; }
  10% { opacity: 1; }
  90% { opacity: 1; }
  100% { transform: translateY(600rpx); opacity: 0; }
}

//取景角标
.corner {
  position: absolute;
  width: 40rpx;
  height: 40rpx;
  border-color: rgba(255, 255, 255, 0.3);
  border-style: solid;
  border-width: 0;
  z-index: 5;
  
  &-tl { top: 30rpx; left: 30rpx; border-top-width: 4rpx; border-left-width: 4rpx; border-radius: 6rpx 0 0 0; }
  &-tr { top: 30rpx; right: 30rpx; border-top-width: 4rpx; border-right-width: 4rpx; border-radius: 0 6rpx 0 0; }
  &-bl { bottom: 30rpx; left: 30rpx; border-bottom-width: 4rpx; border-left-width: 4rpx; border-radius: 0 0 0 6rpx; }
  &-br { bottom: 30rpx; right: 30rpx; border-bottom-width: 4rpx; border-right-width: 4rpx; border-radius: 0 0 6rpx 0; }
}

.camera-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  opacity: 0.6;
}

.camera-icon {
  font-size: 64rpx;
  margin-bottom: 20rpx;
  color: $uni-color-primary;
}

.camera-tip {
  font-size: 26rpx;
  color: $app-text-muted;
}

.preview-image {
  width: 100%;
  height: 100%;
}

.actions {
  margin-top: 40rpx;
  padding-bottom: 20rpx;
}

.primary-btn {
  background: $uni-color-primary;
  height: 100rpx;
  line-height: 100rpx;
  border-radius: 50rpx;
  font-size: 32rpx;
  font-weight: 600;
  box-shadow: 0 8rpx 20rpx rgba(99, 102, 241, 0.4);
  transition: all 0.2s;
  border: none;
  
  &:active {
    transform: scale(0.96);
    box-shadow: 0 4rpx 10rpx rgba(99, 102, 241, 0.3);
  }
  
  &[disabled] {
    opacity: 0.6;
    background: #475569;
  }
}

.fade-in {
  animation: fadeIn 0.5s cubic-bezier(0.4, 0, 0.2, 1);
}

.safe-area-bottom {
  height: 100rpx;
  width: 100%;
}
</style>
