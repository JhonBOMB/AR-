// API 接口封装
import { BASE_URL } from '../config.js';

// 封面识别
export function recognizeCover(filePath) {
  return new Promise((resolve, reject) => {
    uni.uploadFile({
      url: BASE_URL + '/api/recognize',
      filePath,
      name: 'image',
      success(res) {
        try {
          const data = JSON.parse(res.data);
          if (data.code === 0) {
            resolve(data.data);
          } else {
            reject(data.msg || '识别失败');
          }
        } catch (e) {
          reject('返回数据解析失败');
        }
      },
      fail() {
        reject('网络错误，请检查后端是否已启动');
      }
    });
  });
}

/**
 * 修改密码
 */
export function changePassword(username, oldPassword, newPassword) {
  return new Promise((resolve, reject) => {
    uni.request({
      url: BASE_URL + '/api/auth/change-password',
      method: 'POST',
      header: {
        'Content-Type': 'application/json'
      },
      data: {
        username,
        oldPassword,
        newPassword
      },
      success(res) {
        if (res.data && res.data.code === 0) {
          resolve(res.data);
        } else {
          reject((res.data && res.data.msg) || '修改密码失败');
        }
      },
      fail() {
        reject('网络错误，请检查后端是否已启动');
      }
    });
  });
}

// OCR文字识别（用于生词查询）
export function recognizeText(filePath) {
  return new Promise((resolve, reject) => {
    uni.uploadFile({
      url: BASE_URL + '/api/ocr',
      filePath,
      name: 'image',
      success(res) {
        try {
          const data = JSON.parse(res.data);
          if (data.code === 0) {
            resolve(data.data);
          } else {
            reject(data.msg || 'OCR识别失败');
          }
        } catch (e) {
          reject('返回数据解析失败');
        }
      },
      fail() {
        reject('网络错误，请检查后端是否已启动');
      }
    });
  });
}

// 生词翻译
export function translateWord(word) {
  return new Promise((resolve, reject) => {
    uni.request({
      url: BASE_URL + '/api/translate',
      method: 'POST',
      header: {
        'Content-Type': 'application/json'
      },
      data: { word },
      success(res) {
        if (res.data && res.data.code === 0) {
          resolve(res.data.data);
        } else {
          reject((res.data && res.data.msg) || '查询失败');
        }
      },
      fail() {
        reject('网络错误，请检查后端是否已启动');
      }
    });
  });
}

// 获取推荐书籍
export function getRecommendations(query) {
  return new Promise((resolve, reject) => {
    uni.request({
      url: BASE_URL + '/api/recommend',
      method: 'POST',
      header: {
        'Content-Type': 'application/json'
      },
      data: { query },
      success(res) {
        if (res.data && res.data.code === 0) {
          resolve(res.data.data);
        } else {
          resolve([]);
        }
      },
      fail() {
        resolve([]);
      }
    });
  });
}

// --- Auth API ---

export function register(username, password) {
  return request('/api/auth/register', 'POST', { username, password });
}

export function login(username, password) {
  return request('/api/auth/login', 'POST', { username, password });
}

// --- Notes API ---

export function getNotes(userId) {
  return request(`/api/notes?user_id=${userId}`, 'GET');
}

export function saveNote(data) {
  // data: { user_id, book_title, content }
  return request('/api/notes', 'POST', data);
}

export function deleteNote(noteId) {
  return request(`/api/notes/${noteId}`, 'DELETE');
}

// --- History API ---

export function getHistory(userId) {
  return request(`/api/history?user_id=${userId}`, 'GET');
}

export function saveHistory(data) {
  // data: { user_id, type, ...item }
  return request('/api/history', 'POST', data);
}

export function deleteHistory(historyId) {
  return request(`/api/history/${historyId}`, 'DELETE');
}

export function clearHistory(userId) {
  return request('/api/history/clear', 'POST', { user_id: userId });
}

//--- Highlights API ---

export function getHighlights(userId, bookTitle = '') {
  const query = bookTitle ? `user_id=${userId}&book_title=${encodeURIComponent(bookTitle)}` : `user_id=${userId}`;
  return request(`/api/highlights?${query}`, 'GET');
}

export function saveHighlight(data) {
  // data: { user_id, book_title, content, page_number }
  return request('/api/highlights', 'POST', data);
}

export function deleteHighlight(highlightId) {
  return request(`/api/highlights/${highlightId}`, 'DELETE');
}

// 通用请求封装
function request(url, method, data = {}) {
  return new Promise((resolve, reject) => {
    uni.request({
      url: BASE_URL + url,
      method: method,
      header: {
        'Content-Type': 'application/json'
      },
      data: data,
      success(res) {
        if (res.data && res.data.code === 0) {
          resolve(res.data.data || res.data.msg);
        } else {
          reject((res.data && res.data.msg) || '请求失败');
        }
      },
      fail() {
        reject('网络错误');
      }
    });
  });
}
