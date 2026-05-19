# 慢慢买爬虫

## 项目简介
这是一个针对慢慢买比价网站的爬虫，可以搜索商品并提取价格、平台、时间等信息，支持价格分析。

## 功能特点
- 🔍 关键词搜索商品
- 📊 价格统计分析（最低/最高/平均价）
- 💾 支持JSON和CSV导出
- 🛡️ 反爬策略（User-Agent、Referer等）
- ⚡ 降级方案保证稳定性

## 使用方法

### 安装依赖
```bash
pip install requests beautifulsoup4
```

### 运行
```bash
python maker5.py
```

### 参数说明
- `keyword`: 搜索关键词（默认：iphone）
- `max_items`: 爬取数量（默认：20）

## 输出文件
- `crawler_output/*.html` - 原始HTML页面
- `crawler_output/*.json` - JSON格式结果
- `crawler_output/*.csv` - CSV格式结果（可用Excel打开）

## 技术栈
- Python 3.x
- requests - HTTP请求
- BeautifulSoup4 - HTML解析
