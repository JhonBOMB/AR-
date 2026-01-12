<template>
  <view class="word-card" v-if="result">
    <view class="header">
      <text class="label">生词查询结果</text>
    </view>
    <view class="body">
      <text class="word">{{ result.word }}</text>
      <text class="phonetic" v-if="result.phonetic">
        /{{ result.phonetic }}/
      </text>
      <text class="translation">{{ result.translation }}</text>
    </view>
  </view>
</template>

<script>
export default {
  name: 'WordCard',
  props: {
    result: {
      type: Object,
      default: null
    }
  }
};
</script>

<style lang="scss" scoped>
.word-card {
  margin-top: 20rpx;
  padding: 24rpx;
  border-radius: 24rpx;
  @include glass-effect;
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

.body {
  margin-top: 4rpx;
}

.word {
  font-size: 32rpx;
  font-weight: 600;
}

.phonetic {
  margin-top: 4rpx;
  font-size: 24rpx;
  color: #a5b4fc;
}

.translation {
  margin-top: 8rpx;
  font-size: 26rpx;
  color: #e5e7eb;
}
</style>


