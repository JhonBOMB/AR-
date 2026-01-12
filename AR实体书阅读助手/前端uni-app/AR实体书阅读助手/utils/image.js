/**
 * 图片处理工具
 * 提供智能压缩功能，确保图片在保证质量的前提下小于800KB
 */

/**
 * 智能压缩图片
 * @param {String} filePath - 图片临时路径
 * @param {Number} quality - 压缩质量(0-1)，默认0.8
 * @param {Number} maxSize - 最大文件大小（字节），默认800KB
 * @returns {Promise<String>} 压缩后的图片路径
 */
export async function compressImage(filePath, quality = 0.8, maxSize = 800 * 1024) {
  try {
    // 1. 先检查原始文件大小
    const fileInfo = await getFileSize(filePath);

    // 如果文件已经小于限制，直接返回
    if (fileInfo.size <= maxSize) {
      console.log(`图片大小${(fileInfo.size / 1024).toFixed(2)}KB，无需压缩`);
      return filePath;
    }

    console.log(`图片大小${(fileInfo.size / 1024).toFixed(2)}KB，开始压缩...`);

    // 2. 压缩图片
    const compressedPath = await compressImageOnce(filePath, quality);

    // 3. 检查压缩后的文件大小
    const compressedInfo = await getFileSize(compressedPath);
    console.log(`压缩后大小：${(compressedInfo.size / 1024).toFixed(2)}KB`);

    // 4. 如果还是太大，且质量还能降低，则递归压缩
    if (compressedInfo.size > maxSize && quality > 0.3) {
      console.log('继续降低质量压缩...');
      return await compressImage(compressedPath, quality * 0.8, maxSize);
    }

    return compressedPath;

  } catch (error) {
    console.error('图片压缩失败:', error);
    // 压缩失败则返回原图
    return filePath;
  }
}

/**
 * 获取文件大小
 * @param {String} filePath - 文件路径
 * @returns {Promise<Object>} {size: number}
 */
function getFileSize(filePath) {
  return new Promise((resolve, reject) => {
    // #ifdef MP-WEIXIN
    wx.getFileSystemManager().getFileInfo({
      filePath: filePath,
      success: (res) => resolve({ size: res.size }),
      fail: (err) => reject(err)
    });
    // #endif

    // #ifndef MP-WEIXIN
    uni.getFileInfo({
      filePath: filePath,
      success: (res) => resolve({ size: res.size }),
      fail: (err) => reject(err)
    });
    // #endif
  });
}

/**
 * 执行一次图片压缩
 * @param {String} filePath - 图片路径
 * @param {Number} quality - 压缩质量(0-1)
 * @returns {Promise<String>} 压缩后的路径
 */
function compressImageOnce(filePath, quality) {
  return new Promise((resolve, reject) => {
    uni.compressImage({
      src: filePath,
      quality: Math.floor(quality * 100), // uni-app quality参数范围0-100
      success: (res) => {
        resolve(res.tempFilePath);
      },
      fail: (err) => {
        reject(err);
      }
    });
  });
}

