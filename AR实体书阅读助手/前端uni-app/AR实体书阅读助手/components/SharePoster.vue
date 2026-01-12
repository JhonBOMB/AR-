<template>
  <view class="share-poster-modal" v-if="show" @click.stop="close">
    <view class="poster-container" @click.stop>
      <canvas 
        canvas-id="shareCanvas" 
        id="shareCanvas" 
        class="poster-canvas"
        :style="{width: canvasWidth + 'px', height: canvasHeight + 'px'}"
      ></canvas>
      
      <view class="poster-actions">
        <button class="action-btn save" @click="saveImage">
          <text>保存到相册</text>
        </button>
        <button class="action-btn close" @click="close">
          <text>关闭</text>
        </button>
      </view>
    </view>
  </view>
</template>

<script>
export default {
  name: 'SharePoster',
  props: {
    book: {
      type: Object,
      required: true
    },
    show: {
      type: Boolean,
      default: false
    }
  },
  data() {
    return {
      canvasWidth: 300,
      canvasHeight: 500,
      ctx: null
    };
  },
  watch: {
    show(val) {
      if (val) {
        this.$nextTick(() => {
          this.drawPoster();
        });
      }
    }
  },
  methods: {
    close() {
      this.$emit('close');
    },
    
    async drawPoster() {
      uni.showLoading({ title: '生成海报中...' });
      
      try {
        const ctx = uni.createCanvasContext('shareCanvas', this);
        this.ctx = ctx;
        
        const W = this.canvasWidth;
        const H = this.canvasHeight;
        
        // 1. 绘制背景
        ctx.fillStyle = '#1e293b'; // 深色背景
        ctx.fillRect(0, 0, W, H);
        
        // 2. 绘制封面图片
        // 需要先下载图片到本地，否则canvas无法绘制网络图片
        let coverPath = '/static/book_placeholder.png';
        if (this.book.cover_url) {
          try {
            const res = await uni.downloadFile({ url: this.book.cover_url });
            if (res.statusCode === 200) {
              coverPath = res.tempFilePath;
            }
          } catch(e) {
            console.error('封面下载失败', e);
          }
        }
        
        // 绘制封面 (居中)
        const coverW = 200;
        const coverH = 300;
        const coverX = (W - coverW) / 2;
        const coverY = 40;
        
        ctx.drawImage(coverPath, coverX, coverY, coverW, coverH);
        
        // 3. 绘制文字
        ctx.setTextAlign('center');
        
        // 书名
        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold 18px sans-serif';
        this.drawText(ctx, this.book.title, W/2, coverY + coverH + 30, W - 40);
        
        // 作者
        ctx.fillStyle = '#94a3b8';
        ctx.font = '14px sans-serif';
        ctx.fillText(this.book.author || '未知作者', W/2, coverY + coverH + 55);
        
        // 间隔线
        ctx.strokeStyle = '#334155';
        ctx.beginPath();
        ctx.moveTo(40, H - 70);
        ctx.lineTo(W - 40, H - 70);
        ctx.stroke();
        
        // 底部 Footer
        ctx.fillStyle = '#818cf8';
        ctx.font = '12px sans-serif';
        ctx.fillText('AR 实体书阅读助手', W/2, H - 40);
        
        ctx.draw(false, () => {
          uni.hideLoading();
        });
        
      } catch (err) {
        uni.hideLoading();
        uni.showToast({ title: '海报生成失败', icon: 'none' });
        console.error(err);
      }
    },
    
    // 文本换行辅助函数
    drawText(ctx, str, x, y, maxWidth) {
      if (!str) return;
      let lineWidth = 0;
      let lastSubStrIndex = 0;
      
      // 简单处理，如果太长就截断加省略号
      if (ctx.measureText(str).width > maxWidth) {
        // 二分法或简单截取
        let currentText = str;
        while (ctx.measureText(currentText + '...').width > maxWidth && currentText.length > 0) {
          currentText = currentText.substring(0, currentText.length - 1);
        }
        ctx.fillText(currentText + '...', x, y);
      } else {
        ctx.fillText(str, x, y);
      }
    },
    
    saveImage() {
      uni.canvasToTempFilePath({
        canvasId: 'shareCanvas',
        success: (res) => {
          uni.saveImageToPhotosAlbum({
            filePath: res.tempFilePath,
            success: () => {
              uni.showToast({ title: '已保存到相册', icon: 'success' });
              this.close();
            },
            fail: () => {
              uni.showToast({ title: '保存失败，请授权', icon: 'none' });
            }
          });
        },
        fail: (err) => {
          console.error(err);
          uni.showToast({ title: '生成图片失败', icon: 'none' });
        }
      }, this);
    }
  }
};
</script>

<style lang="scss" scoped>
.share-poster-modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(15, 23, 42, 0.85); // Slate 900 with high opacity
  backdrop-filter: blur(8px);
  z-index: 999;
  display: flex;
  justify-content: center;
  align-items: center;
  animation: fadeIn 0.3s ease-out;
}

.poster-canvas {
  background: #1e293b;
  border-radius: 20rpx;
  box-shadow: 0 20rpx 50rpx rgba(0,0,0,0.6);
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.poster-actions {
  margin-top: 40rpx;
  display: flex;
  gap: 30rpx;
}

.action-btn {
  font-size: 28rpx;
  padding: 0 40rpx;
  height: 88rpx;
  line-height: 88rpx;
  border-radius: 44rpx;
  font-weight: 500;
  border: 1px solid transparent;
  width: 200rpx;
  text-align: center;
  
  &.save {
    background: $uni-color-primary;
    color: white;
    box-shadow: 0 8rpx 20rpx rgba(99, 102, 241, 0.4);
  }
  
  &.close {
    background: rgba(255, 255, 255, 0.1);
    border-color: rgba(255, 255, 255, 0.1);
    color: white;
    
    &:active {
      background: rgba(255, 255, 255, 0.2);
    }
  }
}
</style>
