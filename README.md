<div align="center">

# Jiaocai-Downloader

国家中小学智慧教育平台电子教材 PDF 免登录下载工具，由 [MRMZSoft](https://github.com/MRMZSoft) 维护。

[![Release](https://img.shields.io/github/v/release/MRMZSoft/Jiaocai-Downloader?style=flat-square)](https://github.com/MRMZSoft/Jiaocai-Downloader/releases/latest)
[![License](https://img.shields.io/github/license/MRMZSoft/Jiaocai-Downloader?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=flat-square)](https://github.com/MRMZSoft/Jiaocai-Downloader/releases/latest)

[界面预览](#界面预览) · [功能特性](#功能特性) · [快速开始](#快速开始) · [使用方法](#使用方法) · [项目结构](#项目结构) · [免责声明](#免责声明) · [开源许可](#开源许可)

</div>

---

## 界面预览

![Jiaocai-Downloader 界面预览](demo.png)

## 功能特性

- **多类型资源解析**：免登录解析并下载国家中小学智慧教育平台的普通电子教材、专题教材及课程资源包（含同步课堂、精品课等）中的 PDF 文件，优先获取源文件。
- **全学段适配**：覆盖**小学、小学（五·四学制）、初中、初中（五·四学制）、高中及特殊教育**教材。
- **多节点回退与并发下载**：自动尝试平台多个存储节点并在瞬时网络错误时重试；包含多个 PDF 的专题或资源包支持并发下载（最多 3 个任务同时进行）。
- **自动命名与防冲突**：以资源标题作为默认文件名，自动清理路径非法字符及系统保留名；批量下载时自动为同名文件追加编号（如 `(2)`），保留已有文件不被覆盖。
- **下载完整性校验**：先写入临时文件，校验 HTTP 状态码与 PDF 文件头，并在条件允许时核对文件大小和 MD5，全部通过后再保存为最终文件。
- **进度显示与安全取消**：实时显示整体下载进度，支持随时点击 **STOP** 取消当前任务，自动清理未完成的临时文件并保留已完成文件。
- **快捷教材入口**：顶部菜单栏内置 **教材页面** 入口，可一键在浏览器中打开[国家中小学智慧教育平台教材页](https://basic.smartedu.cn/tchMaterial)。

## 快速开始

### 下载预构建版本（Windows 推荐）

无需配置 Python 环境，解压即可使用：

1. 前往 [Releases](https://github.com/MRMZSoft/Jiaocai-Downloader/releases/latest) 页面下载最新的 Windows x64 压缩包（如 `Jiaocai-Downloader_v2.0.0_x64.zip`）。
2. 解压后双击运行 `Jiaocai-Downloader.exe`。

### 从源码运行

#### 环境要求

- **操作系统**：Windows（窗口图标及默认界面字体针对 Windows 适配）
- **Python**：3.10 及以上版本
- **图形界面组件**：Tkinter（若提示缺少 `tkinter`，请检查 Python 安装时是否包含 Tcl/Tk）
- **网络**：可正常访问国家中小学智慧教育平台

#### 安装与运行

```powershell
git clone https://github.com/MRMZSoft/Jiaocai-Downloader.git
cd Jiaocai-Downloader
```

推荐使用独立的虚拟环境安装依赖并启动：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe Jiaocai-Downloader.py
```

也可以在当前 Python 环境中直接安装并运行：

```powershell
python -m pip install -r requirements.txt
python Jiaocai-Downloader.py
```

第三方依赖为 `requests` 与 `ttkbootstrap`，版本约束详见 [requirements.txt](requirements.txt)。

### 自行打包可执行文件（可选）

如需在本地构建单文件 `.exe`，可在上述虚拟环境中安装 [PyInstaller](https://pyinstaller.org/) 后执行：

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onefile --windowed --name Jiaocai-Downloader --icon icon.ico --add-data "icon.ico;." --collect-data ttkbootstrap Jiaocai-Downloader.py
```

构建完成后，可执行文件位于 `dist/Jiaocai-Downloader.exe`。

## 使用方法

1. 打开[国家中小学智慧教育平台教材页面](https://basic.smartedu.cn/tchMaterial)，或点击程序菜单栏中的 **教材页面**。
2. 选择所需教材，复制浏览器地址栏中的**资源详情页网址**。
3. 将网址粘贴到程序的 **URL** 输入框（每次输入一个页面链接）。
4. 点击 **START**，等待程序解析资源。
5. 根据资源数量选择保存位置并等待完成提示：
   - **单个 PDF**：弹出文件保存对话框，默认文件名为资源标题，可自行修改文件名与路径；同名文件由系统保存对话框确认是否覆盖。
   - **多个 PDF（专题 / 资源包）**：弹出文件夹选择对话框，按标题自动批量保存，若存在同名文件则自动加编号并保留原文件。

网址格式示例（请使用实际教材页面的地址）：

```text
https://basic.smartedu.cn/tchMaterial/detail?contentType=assets_document&contentId=资源ID
```

> [!NOTE]
> - **临时文件与清理**：程序会先在目标目录生成 `.jiaocai-*.part` 临时文件，通过完整性校验后再重命名为最终 PDF；下载失败或取消时会自动删除未完成的临时文件。
> - **停止下载**：点击 **STOP** 可取消当前任务。程序会在当前请求返回或收到下一块数据时响应取消，因此停止可能需要短暂停顿；已完成的文件会保留。暂不支持断点续传。

## 项目结构

```text
Jiaocai-Downloader/
├── Jiaocai-Downloader.py   # 图形界面入口与任务调度
├── jiaocai_core.py         # 资源解析、多节点下载与完整性校验核心
├── requirements.txt        # Python 第三方依赖声明
├── icon.ico                # 应用图标
├── demo.png                # 界面预览截图
├── LICENSE                 # MIT 开源许可证
├── THIRD_PARTY_NOTICES.md  # 第三方参考与上游许可声明
└── README.md               # 项目说明文档
```

## 反馈与贡献

- 遇到资源解析失败、下载异常或有功能建议，欢迎在 [Issues](https://github.com/MRMZSoft/Jiaocai-Downloader/issues) 中反馈，建议附上问题资源类型、报错提示及运行方式（预构建 `.exe` 或源码）。
- 欢迎提交 Pull Request 参与代码改进或文档完善。

## 致谢

本项目的资源详情接口路由、文件选择规则与匿名请求头参考了 [tchMaterial-parser v4.4](https://github.com/happycola233/tchMaterial-parser/tree/v4.4)。上游版权声明及 MIT 许可文本随项目保留在 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) 中，也可查阅[上游许可证](https://github.com/happycola233/tchMaterial-parser/blob/v4.4/LICENSE)。

## 免责声明

> [!IMPORTANT]
> - 本项目为非官方开源工具，与国家中小学智慧教育平台及教材出版方没有隶属或合作关系。
> - 程序仅从平台资源地址下载文件到用户指定的位置，不托管、存储或分发任何教材内容。教材版权及相关权利归各自权利人所有，本软件许可证不包含教材内容的授权。
> - 请仅下载、保存和使用您有权使用的资源，并遵守平台服务条款及适用法律。能够取得文件不代表已经获得下载、复制或再分发授权。

## 开源许可

本项目代码采用 [MIT License](LICENSE) 开源（Copyright © 2023-2026 [MRMZSoft](https://github.com/MRMZSoft)）；第三方参考代码的使用条件以其各自许可证为准，详见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
