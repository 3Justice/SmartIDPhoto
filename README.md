# 智能证件照 Web

智能证件照系统已从 PyQt 桌面端重构为 Flask Web 应用。用户通过浏览器完成注册登录、上传图片、选择尺寸与背景、美颜、换装、预览和下载。

界面采用 Apple 风格设计：SF 字体栈、克制配色、圆角卡片、毛玻璃导航、轻阴影与清晰的 Material 式层级反馈。所有桌面端入口与 PyQt 依赖均已移除。

## 功能

- 浏览器端注册、登录、退出
- 用户中心：余额、充值、修改密码、修改头像
- 上传本地图片或直接选择示例人像
- 白色、红色、蓝色背景
- 一寸、大一寸、小二寸、二寸、大二寸
- 磨皮、美白、放大双眼
- 三种服装模板换装
- 实时预览、下载证件照
- 每次下载扣除 10 余额
- 处理过程在本地完成，图片不会上传到云端

## 界面设计

- Apple 风格的 SF 字体栈与紧凑字距
- 半透明毛玻璃顶部导航栏
- 大标题、宽留白和柔和渐变背景
- 圆角卡片与分层阴影
- Material 式清晰状态、按钮反馈和加载动画
- 桌面端双栏编辑器，移动端自适应单栏

## 项目结构

```text
SmartIDPhoto/
├── smart_id_photo/
│   ├── web_main.py            # Flask 路由、会话、上传与下载
│   ├── user_store.py          # 用户、余额、登录记录
│   ├── image_ops.py           # Web 端美颜与换装处理
│   ├── pipeline.py            # U2-Net 抠图、换背景、裁剪
│   ├── presets.py             # 尺寸、颜色、换装选项
│   ├── errors.py              # 共享异常
│   ├── config.py              # 统一资源与数据路径
│   ├── templates/             # 登录、注册、编辑器、用户中心
│   ├── static/                # Apple 风格 CSS 与交互 JS
│   ├── face_beauty/           # 美颜算法
│   ├── m_dlib/                # 人脸关键点与裁剪
│   ├── to_background/         # 背景替换与 trimap
│   └── u_2_net/               # U2-Net 人像分割
├── assets/
│   ├── ui/                    # 服装素材与头像占位图
│   ├── models/                # haarcascade、dlib、U2-Net 模型
│   └── samples/               # 示例人像
├── data/
│   ├── users/                 # 用户、余额、登录记录
│   ├── uploads/               # Web 上传文件与头像
│   ├── web/                   # 每个会话的预览与处理结果
│   └── runtime/               # 传统流水线临时文件
├── docs/screenshots/          # 算法效果演示
├── main.py                    # Web 启动入口
├── requirements-web.txt       # 仅启动界面所需依赖
├── requirements.txt           # 完整图片处理依赖
└── pyproject.toml
```

## 环境要求

- Python 3.9 - 3.12，推荐 Python 3.10 或 3.11
- macOS、Linux 或 Windows
- 仅浏览界面时只需要 Flask
- 完整生成证件照需要 OpenCV、NumPy、Pillow、dlib、mediapipe、pymatting、PyTorch 等

## 安装

### 1. 创建虚拟环境

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell：

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. 仅启动 Web 界面

```bash
pip install -r requirements-web.txt
```

此模式可以浏览登录、注册、编辑器、用户中心和上传/示例预览。点击“生成证件照”时会提示安装完整处理依赖。

### 3. 安装完整图片处理依赖

```bash
pip install -r requirements.txt
```

如需使用 `smart-id-photo` 命令：

```bash
pip install -e .
```

`dlib` 安装提示：

- macOS：先执行 `brew install cmake`。
- Windows：安装 Visual Studio Build Tools 的 C++ 桌面开发工作负载。
- Conda 也是安装兼容版 `dlib` 的可靠方式。

### 4. 模型文件

> 只放置模型文件还不够，生成功能还需要先完成上一步的完整图片处理依赖安装。

后续下载模型后放到以下位置：

```text
assets/models/shape_predictor_68_face_landmarks.dat
assets/models/u2net/u2net.pth
```

模型下载地址：

<https://pan.baidu.com/s/1MG8IFymIweS1KsmN-hSk3g?pwd=39pq>

提取码：`39pq`

`haarcascade_frontalface_default.xml` 已包含在仓库中。

## 启动

```bash
python main.py
```

或：

```bash
python -m smart_id_photo
```

```bash
python -m smart_id_photo.web_main
```

```bash
smart-id-photo
```

默认访问地址：

```text
http://127.0.0.1:5000/
```

可通过环境变量修改监听地址与端口：

```bash
HOST=127.0.0.1 PORT=5001 python main.py
```

## 使用流程

1. 使用示例账号登录，或注册新账号。
2. 进入编辑器，上传本地图片或点击示例缩略图。
3. 选择背景颜色和证件照尺寸。
4. 按需勾选磨皮、美白、放大双眼。
5. 按需选择服装模板。
6. 点击“生成证件照”，等待预览。
7. 点击“下载”，每次消耗 10 余额。

示例账号：

```text
用户名：bupt
密码：123456
```

## 主要路由

| 路由 | 说明 |
| --- | --- |
| `/login` | 登录 |
| `/register` | 注册 |
| `/` | 证件照编辑器 |
| `/account` | 用户中心 |
| `/api/upload` | 上传图片 |
| `/api/sample` | 使用示例图片 |
| `/api/process` | 生成证件照 |
| `/download` | 下载并扣除余额 |
| `/media/<work_id>/<filename>` | 当前会话预览图 |
| `/avatar/<username>` | 用户头像 |

## 数据说明

- 用户、密码、头像和余额保存在 `data/users/` 的纯文本文件中。
- 每个浏览器会话的图片保存在 `data/web/<work_id>/`。
- 用户上传图片与头像保存在 `data/uploads/`。
- `data/.secret_key` 用于 Flask 会话签名，已加入 `.gitignore`。

> 本项目使用明文密码和本地文件存储，仅适用于课程项目与本地演示，请勿直接用于生产环境。

## 常见问题

### 生成时提示缺少模型

把 `shape_predictor_68_face_landmarks.dat` 和 `u2net.pth` 放到 README 指定的位置后重启服务。

### 生成时提示缺少 `cv2` / `torch`

当前只安装了 Web 界面依赖，执行：

```bash
pip install -r requirements.txt
```

### 端口被占用

```bash
PORT=5001 python main.py
```

### 忘记密码

课程项目没有找回密码流程，可在 `data/users/registered_users.txt` 中重置本地测试账号。

## 算法效果

![磨皮](docs/screenshots/show_1.png)

![大眼](docs/screenshots/show_2.png)

![美白](docs/screenshots/show_3.png)

![换装](docs/screenshots/show_4.png)

## 说明

- 示例人像仅用于课程演示，如有侵权请联系删除。
- 原桌面端界面已迁移为 Web 页面，核心抠图、美颜、换装和裁剪算法继续复用。
