<div align="center">

# Jiaocai-Downloader

国家中小学智慧教育平台电子教材 PDF 免登录下载工具（Windows）。

[![Release](https://img.shields.io/github/v/release/MRMZSoft/Jiaocai-Downloader?style=flat-square)](https://github.com/MRMZSoft/Jiaocai-Downloader/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/MRMZSoft/Jiaocai-Downloader/total?style=flat-square)](https://github.com/MRMZSoft/Jiaocai-Downloader/releases)
[![License](https://img.shields.io/github/license/MRMZSoft/Jiaocai-Downloader?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)

[下载预构建版](https://github.com/MRMZSoft/Jiaocai-Downloader/releases/latest) · [功能特性](#功能特性) · [源码运行与打包](#源码运行与打包) · [免责声明](#免责声明)

<br />

![Jiaocai-Downloader 界面预览](demo.png)

</div>

## 功能特性

- [x] 免登录解析普通电子教材、专题教材及同步课堂 / 精品课资源包 PDF（优先源文件）
- [x] 覆盖小学、初中（含五·四学制）、高中及特殊教育全学段
- [x] 多存储节点自动回退与瞬时错误重试；多 PDF 资源包支持最多 3 路并发下载
- [x] 自动按标题命名并清理非法字符 / Windows 保留名；批量下载同名自动追加 `(2)`，不覆盖已有文件
- [x] 先写入 `.jiaocai-*.part` 临时文件，校验 HTTP 状态、PDF 文件头、文件大小及 MD5 后原子落盘
- [x] 支持随时点击 `STOP` 取消任务，自动清理未完成临时文件并保留已完成文件

## 下载与使用

- **Windows 预构建版**：前往 [Releases](https://github.com/MRMZSoft/Jiaocai-Downloader/releases/latest) 获取最新 `*_x64.zip`（内置运行环境，无需安装 Python）。
- **网址格式**：粘贴平台资源详情页完整地址（例如 `https://basic.smartedu.cn/tchMaterial/detail?contentType=assets_document&contentId=<资源ID>`）；单 PDF 弹出文件保存框，多 PDF 资源包弹出目录选择框批量保存。
- **取消行为**：点击 `STOP` 会在当前请求返回或收到下一块数据时响应，暂不支持断点续传。

## 源码运行与打包

环境要求：Windows、Python `3.10+`（需包含 Tcl/Tk）、依赖见 [requirements.txt](requirements.txt)。

```powershell
git clone https://github.com/MRMZSoft/Jiaocai-Downloader.git
cd Jiaocai-Downloader
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe Jiaocai-Downloader.py
```

构建单文件可执行程序（产物位于 `dist/Jiaocai-Downloader.exe`）：

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onefile --windowed --name Jiaocai-Downloader --icon icon.ico --add-data "icon.ico;." --collect-data ttkbootstrap Jiaocai-Downloader.py
```

## 免责声明

> [!IMPORTANT]
> - 本项目为非官方开源工具，与国家中小学智慧教育平台及教材出版方无隶属或合作关系。
> - 程序仅从平台地址下载至用户本地，不托管、存储或分发任何教材内容；教材版权归各自权利人所有，本软件许可不包含内容授权。
> - 请仅下载和使用有权使用的资源，并遵守平台服务条款及适用法律。

## 致谢与许可

- 资源详情路由、文件选择规则与匿名请求头参考 [tchMaterial-parser v4.4](https://github.com/happycola233/tchMaterial-parser/tree/v4.4)，上游 MIT 许可完整保留在 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
- 本项目基于 [MIT License](LICENSE) 开源（Copyright © 2023-2026 [MRMZSoft](https://github.com/MRMZSoft)）。
