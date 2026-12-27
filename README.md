# 心灵终结单位图鉴

本地可运行的 **Mental Omega（心灵终结）** 单位百科，数据来自 [mentalomega.com 中文官网](https://mentalomega.com/ch/) 的步兵与载具页面（版本 **3.3.6.1.1**）。

## 功能

- 收录四大阵营 **盟军、苏联、厄普西隆、焚风** 的步兵、载具、英雄，以及各阵营 **防御建筑** 与地图 **中立科技防御**
- 按阵营 / 类型 / 兵种 / **科技等级（T1–T4）** 筛选，支持名称与属性搜索
- 点击卡片查看造价、耐久、武器、背景与附加信息
- 单位 **图标 / 立绘** 来自官网（`mentalomega.com` 的 cameo 与 `images/inf`、`images/units`），卡片显示图标，详情页显示官网渲染图

## 使用方式

浏览器无法从 `file://` 直接读取 JSON，需要先启动本地 HTTP 服务：

```bash
cd "/home/hmx/桌面/心灵终结"
python3 -m http.server 8765
```

浏览器打开：**http://localhost:8765**

## 公开访问（互联网上的地址）

本仓库已配置 **GitHub Pages**：推送到 `main` 后，任何人可在浏览器打开：

**https://87475523.github.io/mental-omega/**

首次启用请打开仓库 **Settings → Pages**：

1. **Build and deployment → Source** 选 **Deploy from a branch**
2. **Branch** 选 **gh-pages**，文件夹选 **/ (root)**，保存

（`main` 推送后会由 GitHub Actions 自动更新 `gh-pages` 分支内容。）仓库若为私有，页面仍可对外公开访问，但源码权限取决于你的账号与仓库设置。

若暂时不想部署、只想让别人看一下本机正在跑的预览，可使用内网穿透（需本机保持 `http.server` 运行），例如：

```bash
# 安装 cloudflared 后
cloudflared tunnel --url http://127.0.0.1:8765
```

终端会打印一条 `*.trycloudflare.com` 临时公网链接（关闭进程后失效）。

## 背景音乐

顶栏 **「音乐」** 按钮可播放焚风主题曲 **World Beyond - THE LAST LINE OF DEFENCE**（循环、可调节音量，设置会保存在浏览器本地）。

音频文件路径：`assets/audio/the-last-line-of-defence.mp3`。若缺失，可执行：

```bash
pip install yt-dlp
python3 scripts/fetch_bgm.py
```

曲源：[B 站官方 MV](https://www.bilibili.com/video/BV1c2421c76Y/)（版权归原权利人所有，仅供个人学习交流）。

## 更新数据

若官网有修订，可重新抓取：

```bash
python3 scripts/fetch_units.py
```

仅更新防御建筑（不重抓全部单位）：

```bash
python3 scripts/merge_defenses.py
```

仅更新渗透步兵 + 渗透科技单位：

```bash
python3 scripts/merge_infiltrators.py
```

仅更新常规建筑与中立科技建筑：

```bash
python3 scripts/merge_structures.py
```

脚本会写入 `data/units.json`。

科技等级根据官网「训练/生产前提」与史诗单位特性自动推断：T1 基础兵营/工厂，T2 二级科技建筑，T3 实验室/枢纽组件/英雄等，T4 百夫长、M.A.D.M.A.N. 等史诗单位。

战役专属单位（悖论引擎、冥府守护者、超级天启坦克等）由 `scripts/add_special_units.py` 维护，资料来自 [Mental Omega Wiki](https://moapyr.miraheze.org/wiki/)。图鉴中归属 **大阵营通用**，科技筛选含 **「战役」** 档位。

```bash
python3 scripts/add_special_units.py
```

## 说明

本项目为爱好者学习交流用途，单位版权归 **Speeder / Mentalmeisters** 及 **EA** 所有。详细设定请以官网为准。