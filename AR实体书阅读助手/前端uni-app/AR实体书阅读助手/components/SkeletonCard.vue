<template>
  <view class="skeleton-card">
    <view class="skeleton-header">
      <view class="skeleton-label pulse"></view>
    </view>
    <view class="skeleton-cover pulse"></view>
    <view class="skeleton-body">
      <view class="skeleton-title pulse"></view>
      <view class="skeleton-text pulse" style="width: 60%"></view>
      <view class="skeleton-text pulse" style="width: 40%"></view>
      <view class="skeleton-text pulse" style="width: 90%"></view>
      <view class="skeleton-tags">
        <view class="skeleton-tag pulse"></view>
        <view class="skeleton-tag pulse"></view>
        <view class="skeleton-tag pulse"></view>
      </view>
    </view>
  </view>
</template>

<script>
export default {
  name: 'SkeletonCard'
};
</script>

<style lang="scss" scoped>
.skeleton-card {
  margin-top: 20rpx;
  padding: 18rpx 20rpx;
  border-radius: 20rpx;
  background: rgba(15, 23, 42, 0.92);
  border: 1px solid rgba(148, 163, 184, 0.2);
}

.skeleton-label {
  width: 120rpx;
  height: 24rpx;
  border-radius: 4rpx;
  background: rgba(148, 163, 184, 0.2);
  margin-bottom: 20rpx;
}

.skeleton-cover {
  width: 100%;
  height: 300rpx;
  border-radius: 12rpx;
  background: rgba(148, 163, 184, 0.2);
  margin-bottom: 24rpx;
}

.skeleton-title {
  width: 70%;
  height: 40rpx;
  border-radius: 8rpx;
  background: rgba(148, 163, 184, 0.2);
  margin-bottom: 16rpx;
}

.skeleton-text {
  height: 24rpx;
  border-radius: 4rpx;
  background: rgba(148, 163, 184, 0.2);
  margin-bottom: 12rpx;
}

.skeleton-tags {
  display: flex;
  margin-top: 20rpx;
}

.skeleton-tag {
  width: 80rpx;
  height: 32rpx;
  border-radius: 999rpx;
  background: rgba(148, 163, 184, 0.2);
  margin-right: 12rpx;
}

.pulse {
  animation: pulse 1.5s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}
</style>
