# 🌤️ 天气查询系统

基于 **Python + Streamlit + Open-Meteo API** 的桌面级天气查询应用。

## 功能特性

- 🔍 **城市搜索** — 支持中英文城市名称搜索（基于 Open-Meteo Geocoding API）
- 🌡️ **实时天气** — 显示当前温度、体感温度、湿度、风速风向等信息
- 🕐 **逐小时预报** — 每 1 小时一段，清晰展示未来 3 天逐小时天气
- 📅 **3 天概览** — 每日最高/最低温、降水概率、日出日落等
- 🎨 **天气图标** — 基于 WMO 天气代码的 SVG 矢量天气图标（晴/多云/雨/雪/雷暴等 20+ 种）
- 🌙 **暗色主题** — 优雅的渐变深色背景 + 毛玻璃卡片式 UI
- 📦 **可打包分发** — 支持 PyInstaller 打包为独立 exe

## 项目结构

```
projectx/
├── main.py              # 程序入口
├── weather_ui.py        # Streamlit 前端界面
├── weather_core.py      # 核心逻辑（API 通信、数据解析）
├── weather_icons.py     # 天气图标（SVG 生成）
├── config.py            # 全局配置常量
├── requirements.txt     # Python 依赖
├── build.py             # PyInstaller 构建脚本
└── WeatherApp.spec      # PyInstaller 规范文件
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 运行开发模式

```bash
streamlit run main.py
```

浏览器访问 `http://localhost:8501`

### 3. 打包为桌面应用

```bash
python build.py
```

打包产物位于 `dist/WeatherApp/`，运行 `WeatherApp.exe` 即可。

## 数据来源

所有天气数据来自 [Open-Meteo](https://open-meteo.com/)。

- 地理编码：https://geocoding-api.open-meteo.com/v1/search
- 天气预报：https://api.open-meteo.com/v1/forecast
