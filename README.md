# Pelican Cycle Lab

一个无依赖的静态 HTML/SVG 模型实验归档站，主题是“鹈鹕骑自行车”。每次实验都是独立 HTML，便于复查、对比和在 GitHub Pages 上访问。

- GitHub：<https://github.com/contione/pelican-cycle-lab>
- 在线访问：<https://contione.github.io/pelican-cycle-lab/>

## 下一次测试提示词

```text
创建一个 HTML，用 SVG 绘制鹈鹕骑自行车的 2D 动画，标注测试时间和模型版本：gpt-6.3-astra。
```

下次只换模型名，不需要补充排版要求。`AGENTS.md` 规定从空白画布独立创作，不参考历史 SVG。模板固定标题、画布、下方控制栏和档案信息。“日期 · 模型”位于控制栏右侧，手机端排在控件下方。

## 实验流程

1. 新建草稿：

   ```powershell
   rtk proxy python tools/experiment.py new "模型名称"
   ```

   在项目根目录创建 `draft.html`，并自动记录上海时间（`+08:00`）作为本次实验的开工时间。

2. 编辑 `draft.html`：只在六个 `EDIT` 区域写标题、简介、图注、SVG 和动画逻辑。模板 `templates/experiment.html` 自带播放器和归档布局。先预览草稿，移除两处 TODO，确认动画可用。

3. 完成本次实验后归档：

   ```powershell
   rtk proxy python tools/experiment.py finish
   ```

   命令负责本地归档、追加 `versions.json`、更新首页；不执行 Git 操作。历史原件不修改。

4. 检查一致性：

   ```powershell
   rtk proxy python tools/experiment.py check
   ```

`versions.json` 是唯一维护的版本目录。工具自动把当时的选项写入 HTML，方便离线打开；在线时会读取最新目录。归档文件名包含日期、时分和模型名，已存在的文件不会被覆盖。旧实验保留原始排版。

## 本地预览

项目无需安装依赖。在根目录运行：

```powershell
rtk proxy python -m http.server 4173
```

然后打开 <http://localhost:4173/>。请在桌面和移动尺寸下检查动画、暂停/继续、速度、重启、历史链接和减少动态效果；页面显示的模型标签只是实验记录，不独立证明后端实际模型身份。
