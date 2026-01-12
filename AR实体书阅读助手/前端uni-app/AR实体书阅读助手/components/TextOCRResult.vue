<template>
  <view class="ocr-result-card">
    <!-- 识别结果/译文显示区域 -->
    <view class="text-container">
      <view class="label-row">
        <text class="label">{{ isShowingTranslation ? '译文' : '识别结果' }}</text>
        <text v-if="translation" class="switch-hint" @tap="toggleDisplay">
          {{ isShowingTranslation ? '查看原文 📖' : '查看译文 🌐' }}
        </text>
      </view>
      <view class="text-content">
        <!-- 使用v-show确保两个元素都存在，只是显隐不同 -->
        <text v-show="!isShowingTranslation" class="original-text">{{ text }}</text>
        <text v-show="isShowingTranslation" class="translation-text">{{ translation }}</text>
      </view>
    </view>
    
    <!-- 可点击的单词列表 -->
    <view v-if="words && words.length > 0" class="words-container">
      <text class="label">点击单词查看释义</text>
      <view class="words-list">
        <text 
          v-for="(word, index) in words" 
          :key="index"
          class="word-tag"
          :class="{ 'selected': selectedWord === word }"
          @tap="handleWordClick(word)"
        >
          {{ word }}
        </text>
      </view>
    </view>
    
    <!-- 操作按钮 -->
    <view class="actions">
      <button 
        class="action-btn primary" 
        @tap="handleTranslateAll"
        :loading="translating"
      >
        <text class="btn-icon">🌐</text>
        <text>全文翻译</text>
      </button>
    </view>
  </view>
</template>

<script>
export default {
  name: 'TextOCRResult',
  props: {
    text: {
      type: String,
      required: true
    },
    words: {
      type: Array,
      default: () => []
    }
  },
  data() {
    return {
      selectedWord: '',
      translation: '',
      translating: false,
      isShowingTranslation: false  // 当前是否显示译文
    };
  },
  methods: {
    handleWordClick(word) {
      this.selectedWord = word;
      this.$emit('word-click', word);
    },
    
    handleTranslateAll() {
      if (this.translating) return;
      this.translating = true;
      this.$emit('translate-all', this.text);
    },
    
    // 切换显示原文/译文
    toggleDisplay() {
      if (!this.translation) return;
      this.isShowingTranslation = !this.isShowingTranslation;
    },
    
    // 外部调用：设置翻译结果
    setTranslation(text) {
      let newTranslation = '';
      
      if (typeof text === 'object') {
        newTranslation = text.translation || text.definition || '';
      } else {
        newTranslation = String(text || '');
      }
      
      this.translation = newTranslation;
      this.translating = false;
      
      // 有译文时自动切换到显示译文
      if (this.translation) {
        this.isShowingTranslation = true;
      }
    },
    
    // 重置状态
    resetTranslating() {
      this.translating = false;
    }
  },
  watch: {
    // 监听text变化，切换回原文
    text() {
      this.isShowingTranslation = false;
      this.translation = '';
    }
  }
};
</script>

<style lang="scss" scoped>
.ocr-result-card {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 24rpx;
  padding: 32rpx;
  margin: 24rpx;
  box-shadow: 0 4rpx 16rpx rgba(0, 0, 0, 0.1);
}

.text-container {
  margin-bottom: 24rpx;
}

.label-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16rpx;
}

.label {
  font-size: 26rpx;
  color: rgba(255, 255, 255, 0.6);
  font-weight: 500;
}

.switch-hint {
  font-size: 24rpx;
  color: #6366f1;
  padding: 8rpx 16rpx;
  background: rgba(99, 102, 241, 0.1);
  border-radius: 12rpx;
}

.text-content {
  position: relative;
  min-height: 100rpx;
}

.original-text,
.translation-text {
  display: block;
  font-size: 28rpx;
  line-height: 1.8;
  color: rgba(255, 255, 255, 0.9);
  word-break: break-word;
}

.translation-text {
  color: #4ade80;
  font-weight: 600;
}

.words-container {
  margin-bottom: 24rpx;
}

.words-list {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
  margin-top: 16rpx;
}

.word-tag {
  padding: 12rpx 20rpx;
  background: rgba(99, 102, 241, 0.1);
  color: #6366f1;
  border-radius: 12rpx;
  font-size: 26rpx;
  
  &.selected {
    background: #6366f1;
    color: white;
  }
}

.actions {
  display: flex;
  gap: 16rpx;
}

.action-btn {
  flex: 1;
  height: 88rpx;
  border-radius: 16rpx;
  border: none;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12rpx;
  font-size: 28rpx;
  transition: all 0.3s;
  
  &.primary {
    background: linear-gradient(135deg, #6366f1 0%, #818cf8 100%);
    color: white;
  }
}

.btn-icon {
  font-size: 32rpx;
}
</style>
