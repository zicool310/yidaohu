# 一道弧 Yidaohu

**一条弧线，串起一座城市。**

给 AI 城市短片用的分镜提示词 + 弧线校准工具：全片只有一道浅凸圆弧，
弧顶锁死在同一条水平线上（默认画面高度 50%），每一镜匹配硬切时
弧顶不动、只换弧面材质——地标 → 传统文化 → 地域美食，轮换推进。

> Yidaohu is a storyboard-prompt and arc-calibration toolkit for AI city
> films. One shallow arc stays locked to the same horizontal line in every
> shot; only the material under the arc changes on each match cut.

![校准线示意：红线为弧顶锁定线，黄线为标准弧](docs/calibration-guide.svg)

## 为什么需要它

用 AI 生成这类城市圆弧短片时，最容易翻车的三件事：

1. **弧顶一镜高一镜低**，切镜时整条弧线上下跳；
2. **元素尺度不对**——太远显得小气，微距贴满又没质感；
3. **建筑被弯成球面**，透视诡异，或者借前景水面硬凑一道弧。

一道弧把这三件事写成可复用的规则和工具：弧线几何是算出来的，
每镜提示词自动带上锁定参数，生成完的静帧可以叠校准线逐张验收。

## 功能

- **逐镜提示词生成**：分镜 JSON → 可整段复制的 Markdown / CSV 提示词，
  每镜自动包含弧顶锁定、构图、色调与禁止项
- **弧线校准图**：生成透明 PNG 校准层（弧顶线 + 标准弧 + 中心线），
  或直接把校准线画到静帧上验收
- **分镜检查**：空镜、标题重复、地标/文化/美食三类数量是否均衡
- **内置示例**：《沈阳 · 一道弧》21 镜（地标 / 文化 / 美食各 7 镜）
- 核心零依赖（Python ≥ 3.10 标准库）；只有画校准图需要 Pillow

## 快速开始

```bash
git clone https://github.com/<你的用户名>/yidaohu.git
cd yidaohu
pip install -e ".[image]"        # 只用提示词功能可省略 [image]

# 导出沈阳示例，检查，生成逐镜提示词
yidaohu example shenyang -o examples/shenyang.json
yidaohu validate examples/shenyang.json
yidaohu prompts examples/shenyang.json -o storyboard.md

# 生成校准图，或把校准线画到一张静帧上
yidaohu guide -o guide.png
yidaohu overlay still-01.png -o still-01-checked.png
```

不安装也可以直接跑：`python -m yidaohu --help`。

## 做你自己城市的分镜

复制 [`examples/template.json`](examples/template.json)，把镜头换成你的城市：

```json
{
  "title": "深圳 · 一道弧",
  "city": "深圳",
  "spec": {"width": 1920, "height": 1080, "apex_y": 0.5, "edge_y": 0.72},
  "shots": [
    {
      "title": "华润大厦",
      "title_en": "CHINA RESOURCES TOWER",
      "category": "landmark",
      "arc_surface": "塔楼弯曲玻璃幕墙的肩部就是那道弧，弧下整块是竖肋幕墙",
      "peek": "收尖的塔尖居中探出",
      "duration": 1.9
    }
  ]
}
```

`category` 三选一：`landmark`（地标建筑）/ `culture`（传统文化）/
`food`（地域美食）。建议三类等量、交替出现，节奏最稳。

## 构图规则（实测踩坑总结）

- **只有一道弧**。弧面横贯全宽、实心填满下半部，弧下不露天空/地面/桌面；
  弧上留白，弧顶后只小比例探出一个元素（占高 10%–18%）。
- **地标用建筑自身的弧**：塔楼圆盘、穹顶、桥拱、幕墙肩部。
  先看实拍定形态，再取它自己的一道弧，不要把建筑弯变形，
  也不要借前景水面凑弧。
- **文化和美食选天然带弧的物件**：宫灯、鼓面、扇面、玉器、面碗、冻梨。
- **尺度取中**：主体核心约占画面宽度 25%–45%、轮廓完整。
  小于 20% 太小气；大于 60% 微距糊满、质感反而丢。
- **正面平视、左右对称、长焦压缩**，禁止斜角度和广角畸变。
- **验收**：逐镜叠校准线，弧顶偏离锁定线超过 ±0.5% 就裁切校准或重生成。

## 弧线几何

弧顶在 `(W/2, apex_y·H)`，弧线在左右边缘 `edge_y·H` 处出画，
三点定圆。默认 1920×1080、弧顶 50%、边缘 72% 时，
圆心约 `(960, 2598)`、半径约 `2058px`。改 `spec` 里的比例即可换一套锁定线，
所有镜头的提示词和校准图会同步更新。

## 路线图

- [ ] 批量验收：一文件夹静帧 → 带校准线的总览拼图 + 偏离报告
- [ ] 动态预演：静帧按时长拼成匹配硬切的 animatic 视频
- [ ] 更多城市模板（深圳、西安、成都……欢迎 PR 投稿你的城市）
- [ ] 网页版：拖入静帧即时叠线、在线编辑分镜

## 参与贡献

欢迎提 Issue 和 PR，尤其是：

- 你城市的 21 镜分镜（放进 `examples/`，附一两张生成效果图更好）
- 构图规则的实测修正（请附对比图，说明哪条规则在什么情况下失效）
- 路线图里的功能

开发：`python -m unittest discover -s tests -v` 全部通过再提交。
细节见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可

[MIT](LICENSE)。用它做出的视频、提示词和分镜归你自己。
