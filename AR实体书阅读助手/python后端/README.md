# AR实体书阅读助手 - 后端项目

## 📁 项目结构

```
python后端/
├── app.py              # 主应用文件
├── config.py           # 配置文件（需从config_example.py复制）
├── requirements.txt    # 依赖包
├── services/           # 服务模块
│   ├── __init__.py
│   ├── book_service.py      # 书籍识别服务
│   ├── ocr_service.py        # OCR服务
│   └── translate_service.py # 翻译服务
├── utils/              # 工具模块
│   ├── __init__.py
│   ├── image_utils.py  # 图片处理工具
│   └── cache.py        # 缓存工具
└── api/                # API路由模块
    ├── __init__.py
    └── routes.py       # 路由定义
```

## 🚀 快速开始

### 1. 配置API密钥

复制配置文件：
```bash
copy config_example.py config.py  # Windows
# 或
cp config_example.py config.py    # Linux/Mac
```

编辑 `config.py`，填入你的API密钥：
- 百度OCR的 `APP_ID`、`API_KEY`、`SECRET_KEY`
- 百度翻译的 `APP_ID`、`APP_KEY`

### 2. 安装依赖

```bash
venv\Scripts\activate  # 激活虚拟环境
pip install -r requirements.txt
```

### 3. 启动服务

```bash
python app.py
```

### 4. 测试

访问 http://127.0.0.1:5000/api/health 应该看到 `{"status":"ok"}`

## 📡 API接口

所有接口都在 `/api` 前缀下：

- `GET /api/health` - 健康检查
- `POST /api/recognize` - 书籍封面识别
- `POST /api/translate` - 生词翻译

## 🔧 模块说明

### services/ - 服务模块
- `ocr_service.py`: 百度OCR文字识别服务
- `book_service.py`: 豆瓣图书API服务
- `translate_service.py`: 百度翻译API服务

### utils/ - 工具模块
- `image_utils.py`: 图片处理工具（base64转换、大小验证）
- `cache.py`: 缓存工具（内存缓存，可扩展为Redis）

### api/ - API路由
- `routes.py`: 定义所有API路由和业务逻辑

## 📝 注意事项

1. 确保已配置 `config.py` 中的API密钥
2. 豆瓣图书API无需密钥，但有调用频率限制
3. 生产环境建议使用Redis替代内存缓存
4. 部署时建议使用Gunicorn等WSGI服务器

