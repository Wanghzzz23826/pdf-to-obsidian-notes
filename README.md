# PDF to Obsidian Notes

一个面向 Codex 的本地 Skill：读取 PDF，生成中文、结构化、带页级证据的 Obsidian Markdown 笔记。

它尤其适合处理学术论文、教材章节、技术报告、课程材料和方法文档。

## 功能

- 自动检查 PDF 类型、页数、元数据和文本抽取质量
- 默认生成中文笔记，保留论文标题、作者、DOI 和必要的英文术语
- 根据文档类型选择 `literature`、`deep`、`exam` 或 `implementation` 阅读模式
- 为主要论点提供 PDF 页码证据
- 总结研究问题、方法、关键结果、局限性和后续问题
- 生成“文章意义”章节，包括领域、理论、方法和研究启发
- 识别论文中唯一的主要总览图，并从 PDF 页面渲染截图后嵌入 Obsidian
- 自动清理 Windows 文件名，并避免覆盖已有笔记
- 保留原始 PDF，不移动、不重命名、不修改

## 输出示例

生成的笔记通常包含：

```markdown
---
title: "Paper title"
authors:
  - "Author"
doi: "..."
pdf_path: "..."
note_path: "..."
reading_mode: "literature"
---

# Paper title

> [!summary]
> 中文摘要

## 图像摘录

![[_asset/pdf-overview-figures/example/overview.png]]

## 文章意义

## 关键结果

## 页级证据
```

## 安装

### 安装到 Codex 自动发现目录

在 PowerShell 中运行：

```powershell
git clone https://github.com/Wanghzzz23826/pdf-to-obsidian-notes.git `
  "$env:USERPROFILE\.codex\skills\pdf-to-obsidian-notes"
```

安装后重新打开 Codex，或新建一个会话。然后可以通过 `$pdf-to-obsidian-notes` 调用。

### 作为项目内 Skill 使用

也可以将目录放入项目：

```text
your-project/
└── .agents/
    └── skills/
        └── pdf-to-obsidian-notes/
```

不同 Codex 版本对项目内 Skill 的自动发现能力可能不同。若无法发现，请安装到：

```text
~/.codex/skills/pdf-to-obsidian-notes
```

## 依赖

### Python

推荐使用 Python 3.10 或更高版本。

安装 Python 依赖：

```powershell
python -m pip install pypdf pillow
```

主要用途：

- `pypdf`：提取 PDF 文本、页级内容和元数据
- `Pillow`：裁剪总览图截图、读取图片信息

### pdftocairo

`extract_overview_figure.py` 使用 `pdftocairo` 将 PDF 页面渲染成真实截图，避免直接抽取透明图片对象时出现黑底、丢失图层或排版异常。

确认是否已安装：

```powershell
pdftocairo -v
```

Windows 用户可以通过 Poppler 或 TeX Live 安装 `pdftocairo`。如果它不在 `PATH` 中，可以在运行脚本时指定：

```powershell
python scripts\extract_overview_figure.py "paper.pdf" `
  --vault "D:\Obsidian\MyVault" `
  --page 3 `
  --pdftocairo "D:\path\to\pdftocairo.exe"
```

## 配置默认 Obsidian Vault

编辑：

```text
references/local-paths.md
```

示例：

````markdown
# Local path defaults

## Default Obsidian vault

```text
D:\Obsidian\MyVault
```
````

如果不配置默认 vault，每次调用时应明确提供 `Obsidian vault` 路径。

> [!warning]
> `references/local-paths.md` 可能包含个人电脑路径。公开上传仓库前，请删除或替换其中的私人路径。

## 使用方法

### 文献阅读笔记

```text
Use $pdf-to-obsidian-notes.

PDF path:
C:\Users\Username\Downloads\paper.pdf

Obsidian vault:
D:\Obsidian\MyVault

Mode:
literature
```

### 课程或教材笔记

```text
Use $pdf-to-obsidian-notes.

PDF path:
C:\Users\Username\Downloads\lecture.pdf

Obsidian vault:
D:\Obsidian\MyVault

Mode:
exam
```

### 方法或算法论文

```text
Use $pdf-to-obsidian-notes.

PDF path:
C:\Users\Username\Downloads\method-paper.pdf

Obsidian vault:
D:\Obsidian\MyVault

Mode:
implementation
```

## 阅读模式

| 模式             | 适用场景                 | 重点                             |
| ---------------- | ------------------------ | -------------------------------- |
| `quick`          | 快速判断是否值得阅读     | 主题、核心结论、相关性           |
| `deep`           | 书籍章节、报告、技术文档 | 结构、论证、概念、证据           |
| `literature`     | 学术论文                 | 问题、方法、结果、局限、引用价值 |
| `exam`           | 课程材料、教材           | 定义、机制、比较、考试问题       |
| `implementation` | 方法和算法论文           | pipeline、参数、数据集、复现风险 |

## 总览图截图

Skill 默认只选择论文中最能概括全文方法、任务设计、模型架构或实验流程的一张总览图。

它不会机械选择第一张图片，也不会默认选择 Figure 1。只有当 Figure 1 本身就是总览图时才会使用。

手动截图指定 PDF 页面：

```powershell
python scripts\extract_overview_figure.py "paper.pdf" `
  --vault "D:\Obsidian\MyVault" `
  --page 3 `
  --prefix "Paper Overview"
```

如果总览图只占页面的一部分，可以用比例坐标裁剪：

```powershell
python scripts\extract_overview_figure.py "paper.pdf" `
  --vault "D:\Obsidian\MyVault" `
  --page 3 `
  --crop 0.10,0.20,0.90,0.75 `
  --prefix "Paper Overview"
```

`--crop` 顺序为：

```text
left,top,right,bottom
```

当数值都在 `0-1` 之间时，表示相对页面尺寸的比例。

## 脚本说明

| 文件                                 | 用途                                     |
| ------------------------------------ | ---------------------------------------- |
| `scripts/extract_pdf_text.py`        | 提取页级文本、元数据、caption 和抽取质量 |
| `scripts/extract_overview_figure.py` | 渲染 PDF 页面并裁剪总览图截图            |
| `scripts/extract_pdf_images.py`      | 页面截图失败时，降级提取 PDF 内嵌图片    |
| `scripts/create_obsidian_note.py`    | 创建带 YAML frontmatter 的 Obsidian 笔记 |
| `scripts/sanitize_filename.py`       | 清理 Windows 非法文件名字符              |

## 手动测试

检查文本提取：

```powershell
python scripts\extract_pdf_text.py "paper.pdf" --out "paper.extract.json"
```

检查笔记目标路径，不实际写入：

```powershell
python scripts\create_obsidian_note.py `
  --pdf "paper.pdf" `
  --vault "D:\Obsidian\MyVault" `
  --mode literature `
  --title "Test Note" `
  --dry-run
```

## 输出目录

默认情况下：

```text
<vault>\Literature Notes\*.md
<vault>\_asset\pdf-overview-figures\*\*.png
```

其他文档类型可能写入：

```text
Reading Notes
Course Notes
Method Notes
```

## 常见问题

### Codex 找不到 Skill

确认目录结构为：

```text
%USERPROFILE%\.codex\skills\pdf-to-obsidian-notes\SKILL.md
```

然后重新打开 Codex 或新建会话。

### 无法提取 PDF 文本

PDF 可能是扫描件、图片型 PDF、受密码保护或字体编码异常。此时需要 OCR；Skill 会标记抽取质量，不应伪造页码证据。

### 总览图出现黑底或图层异常

这通常发生在直接抽取 PDF 内嵌图片对象时。优先使用：

```text
extract_overview_figure.py
```

它会渲染 PDF 页面后截图，能够保留页面背景和矢量排版。

### 找不到 pdftocairo

将 `pdftocairo` 加入 `PATH`，或使用 `--pdftocairo` 显式指定可执行文件路径。

### 已有同名笔记

默认不会覆盖已有笔记，而是创建带数字后缀的新文件。只有明确传入 `--overwrite` 时才覆盖。

## 隐私与发布检查

公开上传或分享 Skill 前，请检查：

- `references/local-paths.md` 中是否包含私人 vault 路径
- 文档、截图和示例中是否包含用户名或本地绝对路径
- 是否包含未授权分享的 PDF、论文截图或附件
- Git 历史中是否曾提交敏感路径或文件

本 Skill 生成的笔记和图片会保存在用户指定的 Obsidian vault 中，不会移动或修改原始 PDF。

## 项目结构

```text
pdf-to-obsidian-notes/
├── SKILL.md
├── README.md
├── agents/
│   └── openai.yaml
├── references/
│   └── local-paths.md
└── scripts/
    ├── create_obsidian_note.py
    ├── extract_overview_figure.py
    ├── extract_pdf_images.py
    ├── extract_pdf_text.py
    └── sanitize_filename.py
```
