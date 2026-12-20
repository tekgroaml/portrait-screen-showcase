# 5 英寸竖屏安装和 SSH 操作

[English](raspberry-pi-ssh_EN.md) · [五场景总览](../README_CN.md)

## 树莓派准备

使用已装好 Raspberry Pi OS 桌面版的树莓派。复制应用即可，已有系统和 TF 卡可以继续使用。先接好屏幕、供电并让树莓派联网，打开 SSH。以同一个普通用户登录 Wayland 桌面和 SSH，保持桌面登录。程序会寻找该用户唯一的 Wayland 会话。若有多个，请从桌面终端确认实际的 `WAYLAND_DISPLAY` 并在 SSH 中设置相同的值。

版本 0.1.0 对应单块矩形 720×1280 竖屏，缩放 100%，输出方向正常，接受 60 Hz 或约 60.399 Hz，容差 0.1 Hz。渲染目标 24 帧/秒。板标 HDMI0、HDMI1 对应命令中的接口 1、2。下文按接口②举例，换口请统一改为 `--port 1`。已有的屏幕测试软件为可选工具。程序仅检查当前信号，保持 EDID 和输出时序。

## 在 Mac 上复制

在包含 portrait-screen-showcase 目录的父目录运行。将示例中的 pi 和 raspberrypi.local 分别替换为自己的桌面用户和主机名或 IP。

```bash
ssh pi@raspberrypi.local 'mkdir -p ~/apps/portrait-screen-showcase'
rsync -av --exclude=.git --exclude=.venv --exclude=__pycache__ --exclude=private portrait-screen-showcase/ pi@raspberrypi.local:~/apps/portrait-screen-showcase/
ssh pi@raspberrypi.local
```

项目当前从本地副本安装。日后发布到 GitHub 后，也可以从发布页下载完整 ZIP，解压后将项目内容放到同一目录。不要只复制一个场景文件。

## 在树莓派 SSH 终端安装并启动

```bash
cd ~/apps/portrait-screen-showcase
chmod +x app setup.sh demos/demo
./setup.sh --install-only
./app --version
./app info --json
./demos/demo check --port 2
./demos/demo start --port 2
```

安装脚本按需用 sudo 安装发行版 Python 3、GTK3、Cairo、GTK layer-shell 和 wlr-randr。运行演示使用普通用户。后台启动完成时应看到 `running` 与 `ok`。退出 SSH 后仍播放，注销桌面或重启会结束应用，未配置开机自启。

## 管理播放

按需单独执行以下命令。日志跟随按 Ctrl+C 退出。

```bash
./demos/demo status --port 2
./demos/demo logs --port 2 --follow
./demos/demo restart --port 2
./demos/demo stop --port 2
```

前台调试先停止后台播放，再运行 `./demos/demo run --port 2`，Ctrl+C 或 Esc 退出。标准入口也可直接选择单个页面，将 `printer` 换成 `pc`、`home`、`frame`、`storage` 或完整循环 `showcase`。

```bash
./app start --port 2 --shape rect --panels 1 --input none --view printer --data-source demo --replace
./demos/demo start --port 2 --replace
```

两条命令分别用于单独播放打印机和返回循环。同版本、本项目允许显式替换。其他应用占口时先使用对应的停止命令。若是可选的 screen-test 正在运行，先执行 `screen-test stop --screen 2`。

## 换图与文案

[播放列表](../demos/playlist.json) 控制 3 秒介绍、10 秒效果、标题、副标题和色值，固定五段顺序。编辑后停止并重新启动。演示全部离线，当前仅支持 demo 模拟数据和本地图片。相框默认轮播三幅内置画作，可以在树莓派自行创建 `~/private-gallery/frame.json`，将文件与自己的 PNG 放在同一目录。

```json
{"config_version":1,"fps":24,"pictures":["lake.png","garden.png"]}
```

```bash
./demos/demo start --port 2 --config ~/private-gallery/frame.json --replace
```

每幅不超过 16 MiB 和 420 万像素，单边不超过 4096，数量 1 到 6 张，推荐 9:16。相框按中心裁切填满画面。配置支持 10 到 30 帧/秒。只改帧率参考[配置示例](../examples/demo.json)。图片文件路径相对配置文件解析。不要将私人照片放入公共项目。

## 排查和升级

桌面会话缺失时先登录图形桌面。检查失败时核对目标接口、当前分辨率、缩放和旋转，解除系统镜像显示。换线后先重新检查再启动。权限或缺包问题可检查文件可执行权限并重新运行安装脚本。使用 `./app status --port 2` 查看连接器、帧数、场景和阶段。界面会自动变化，无需点击。

升级先用旧版停止本项目各端口的实例，备份目录，保留外部配置。重新复制完整项目，运行安装脚本，确认版本，再次 check 和 start。回退时停止新版，恢复旧目录再显式启动。[验证范围](verification.md)包括接口②运行检查，实物可见效果仍需现场观察。
