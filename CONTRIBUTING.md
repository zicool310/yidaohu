# 参与贡献

感谢你愿意让「一道弧」多串起一座城市。

## 最受欢迎的贡献

1. **城市分镜**：把你城市的镜头写成 `examples/<city>.json`
   （格式参考 `examples/template.json`），地标 / 文化 / 美食尽量等量。
   如果已经用它生成过静帧，附 1–2 张效果图在 PR 说明里。
2. **规则修正**：构图规则来自实测，也会被实测推翻。
   提修正时请附对比图，说明旧规则在什么情况下失效。
3. **功能**：路线图见 README。动手前先开 Issue 聊一句，避免白做。

## 开发流程

```bash
git clone https://github.com/<你的用户名>/yidaohu.git
cd yidaohu
pip install -e ".[image]"
python -m unittest discover -s tests -v
```

- 核心逻辑（`yidaohu/core.py`）保持零依赖；图片相关只放 `overlay.py`。
- 新功能请带测试；改提示词措辞请说明理由（最好有生成对比）。
- 提交信息一句话说清做了什么即可，中英文都行。

## 提 Issue 时请包含

- 你在做什么（哪座城市、哪个镜头、用的什么生成工具）
- 期望效果 vs 实际效果，最好有图
- 如果是校准问题，附上叠了校准线的静帧
