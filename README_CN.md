# TEKGROAML 5 英寸竖屏演示

面向单块 720×1280、无触摸的 HDMI 竖屏。五段演示共用一个全屏窗口，每段先展示品牌、图标与用途 3 秒，再播放 10 秒动态画面。65 秒后从头开始。

[English](README.md) · [安装到树莓派和 SSH 操作](docs/raspberry-pi-ssh.md) · [完整动画](docs/loop.gif) · [验证记录](docs/verification.md)

![五段预览，上排介绍，下排效果](docs/showcase.jpg)

| 时间 | 单独运行的 view | 展示内容 |
| --- | --- | --- |
| 0–13 秒 | `pc` | 机箱风扇、CPU 与 GPU 负载折线、温度、内存和功耗 |
| 13–26 秒 | `home` | 客厅灯光、温湿度与空调用电联动 |
| 26–39 秒 | `frame` | 山湖、海湾、极光三幅原创插画缓慢推近和切换，可换自己的 PNG |
| 39–52 秒 | `printer` | 3D 打印喷头移动、花瓶逐层成型，层数、温度、进度与剩余时间变化 |
| 52–65 秒 | `storage` | 光伏、电池、家庭负载之间的功率和能量流向，显示充电和放电 |

四个数据页面标有 SIMULATION，全部离线运行。演示不会读取传感器、发送设备指令或播放声音。工业画面用于展示屏幕用途。

在树莓派项目根目录启动整套演示

```bash
./demos/demo check --port 2
./demos/demo start --port 2
```

停止播放用 `./demos/demo stop --port 2`。切换到单个场景时使用标准入口，例如单独展示打印机

```bash
./app start --port 2 --shape rect --panels 1 --input none --view printer --data-source demo --replace
```

单独播放从第 1 层开始。串联演示从打印过程的 65% 开始，便于短时间内看清模型和喷头。按需用表中其他 view 替换 `printer`。恢复循环用 `./demos/demo start --port 2 --replace`。

[demos/playlist.json](demos/playlist.json) 定义五段文案、主题色与时长。[scenes](scenes) 下每个用途一个独立模块，公共绘图在 art.py，播放调度在 schedule.py 和 show.py。scene_app 负责 SSH 启停、端口锁与窗口定位。项目可独立复制运行。
