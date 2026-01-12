<template>
  <view class="loading-overlay" v-if="show">
    <view class="loading-content">
      <view class="spinner-wrapper">
        <view class="spinner"></view>
      </view>
      <text class="loading-text">{{ text }}</text>
    </view>
  </view>
</template>

<script>
export default {
  name: 'Loading',
  props: {
    show: {
      type: Boolean,
      default: false
    },
    text: {
      type: String,
      default: '加载中...'
    }
  }
};
</script>

<style lang="scss" scoped>
.loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(15, 23, 42, 0.7); // Darker overlay
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
  backdrop-filter: blur(12rpx);
}

.loading-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 48rpx 64rpx;
  @include glass-effect; // Use global mixin
  border-radius: 30rpx;
  box-shadow: 0 24rpx 60rpx rgba(0, 0, 0, 0.6);
  animation: scaleIn 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275);
}

@keyframes scaleIn {
  from { opacity: 0; transform: scale(0.9); }
  to { opacity: 1; transform: scale(1); }
}

.spinner-wrapper {
  position: relative;
  width: 80rpx;
  height: 80rpx;
}

.spinner {
  width: 100%;
  height: 100%;
  border: 6rpx solid rgba(34, 197, 94, 0.2);
  border-top-color: #22c55e;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.loading-text {
  margin-top: 24rpx;
  font-size: 28rpx;
  color: #e5e7eb;
  font-weight: 500;
}
</style>
