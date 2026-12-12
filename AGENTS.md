# Pelican Cycle Lab · 模型实验约定

用户说「创建一个 HTML，用 SVG 绘制鹈鹕骑自行车的 2D 动画，标注测试时间和模型版本：<模型名>」或「用 <模型名> 再测一次鹈鹕」就执行以下流程。**统一页面，不统一作品。** 不需要用户重复交代排版、归档、时间或交互。

## 1. 从空白开始

- 只用用户指定的模型标签，缺少且无法确定时只问模型名。标签是实验记录，不代表独立验证了后端。除用户另有要求，不给本次绘画添加额外题材约束。
- 创作前不要打开、截图、复制或检索 `index.html`、`versions/*.html`、旧提交、旧预览图或其他模型的 SVG 和动画实现。可以读 `versions.json` 的元数据。**不要把旧页面当模板。** 用户明确要求对比、维护旧作时除外。
- 在根目录执行 `rtk proxy python tools/experiment.py new "模型名"`。它仅用 `templates/experiment.html` 和清单生成 `draft.html`，按 Asia/Shanghai 记录真实开工时间（ISO 8601，`+08:00`）。草稿已存在时先确认归属，不覆盖别人的工作。

## 2. 只编辑 draft.html 的 EDIT 区域

- `heading`、`name`、`description`、`plate`：简短英文标题（可用 `<i>`）、中文标题、一两句中文说明、英文图注。保留所有标记。不要改模板、页眉、样式、控件、脚本框架或元数据。
- `svg`：从零手写原创内联 SVG，保留 `art-title` 和 `art-desc`，替换说明，移除 TODO。桌面画布 `0 0 1200 530`，手机取中央 `280 0 640 530`。主体在两种构图中都要完整。不要用位图、外链、第三方库或构建依赖。
- `motion`：独立编写动画，移除 TODO。`draw(t)` 按传入的秒数绘制，返回模拟里程（米）；`layoutScene(small)` 可调整手机构图。模板提供 `svg`、`byId`、`move`、`transform`、`pi`、`tau`、`sin`、`cos`。所有运动共用模板时钟，不另开循环、定时器或独立播放的 CSS/SMIL 动画。
- 固定顺序：刊头 → 标题与说明 → SVG 与图注 → **下方控制栏（左侧暂停/速度滑杆/重启/状态，右侧「日期 · 模型」，窄屏另起一行）** → 模型记录、测试时间、静态留档 → 页脚。不要把版本切换移到上方。

## 3. 验证并留档

1. 本地预览 `draft.html`，实测桌面和手机、连续运动、暂停/继续、0.5–2× 调速、重启归零及减少动态效果。确认后才运行 `rtk proxy python tools/experiment.py finish`。该命令消费草稿，新增 `versions/日期-时分-模型.html`，追加 `versions.json` 并同步首页；不自动提交或推送。
2. 运行 `rtk proxy python tools/experiment.py check`。核对新页面的日期、模型、`VERSION_ID`、底部选择器及离线链接。用清单和文件存在性验证历史目标，不需要打开旧作品。不要手动维护重复清单、替换历史文件或改变已有条目顺序。
3. 每版 HTML 必须自包含 HTML/CSS/SVG/JS，直接双击和 GitHub Pages 都能播放。`versions.json` 只存 `id`、`model`、`date`、`testedAt`、`path`。只在用户要求时提交、推送。
