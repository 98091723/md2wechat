# md2wechat

**微信公众号富文本排版转换器** — 将 Markdown 自动转换为微信公众号支持的 HTML 格式。

无需第三方编辑工具，无需会员，直接复制粘贴即可拥有精美排版。

---

## 特性

- **零依赖第三方排版工具** — 纯 Python 实现，仅需 `markdown` 库
- **微信公众号原生兼容** — 输出纯 HTML，可直接粘贴到公众号后台
- **代码块精美呈现** — 仿 Mac 窗口风格，配色方案、行号、语言标签
- **中文阅读优化** — 行高 1.9、首行缩进、标点符号兼容性
- **多种元素支持** — 标题、列表、表格、引用、代码块、图片
- **环境变量可配置** — 无需修改代码，通过环境变量自定义

---

## 排版效果预览

### 标题样式

**H1** — 居中 + 底部深蓝粗边框

**H2** — 居中 + 底部细边框

**H3** — 左侧蓝色竖线 + 浅蓝背景

### 代码块

```python
import torch
from open_mythos.main import OpenMythos

model = OpenMythos(cfg)
logits = model(ids, n_loops=4)
```

### 强调文字

这是 **加粗高亮** 效果，这是 `行内代码` 效果。

### 引用块

> 这是一段引用文字，带有左侧蓝色边框和浅蓝背景，适合引用重要观点或外部内容。

### 列表

- 第一个列表项
- 第二个列表项
- 第三个列表项

### 表格

| 模型 | 参数量 | 特点 |
|------|--------|------|
| GPT-4 | 1.8T | 多模态 |
| Claude | 1T | 长上下文 |
| GPT-3.5 | 175B | 快速推理 |

---

## 安装

```bash
pip install markdown
```

或者克隆仓库：

```bash
git clone https://github.com/yourusername/md2wechat.git
cd md2wechat
```

---

## 使用方法

### 命令行

```bash
python3 md2wechat.py input.md output.html
```

### Python 调用

```python
from md2wechat import convert_file
from pathlib import Path

title, output_path = convert_file(
    Path("input.md"),
    Path("output.html")
)
print(f"标题: {title}")
print(f"输出: {output_path}")
```

---

## 环境变量配置

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `MD2WECHAT_FIRST_LINE_INDENT` | `0` | 设为 `1` 启用中文段落首行缩进 |
| `MD2WECHAT_BODY_FONT_SIZE` | `15px` | 正文字体大小 |
| `MD2WECHAT_LINE_HEIGHT` | `1.9` | 正文行高 |

**示例：**

```bash
MD2WECHAT_FIRST_LINE_INDENT=1 MD2WECHAT_BODY_FONT_SIZE=16px python3 md2wechat.py input.md output.html
```

---

## 工作流程

1. 用任意 Markdown 编辑器写好文章
2. 运行 `md2wechat.py` 转换为 HTML
3. 用浏览器打开 HTML 文件
4. 全选（Ctrl+A）→ 复制（Ctrl+C）
5. 打开微信公众号后台富文本编辑器
6. 直接粘贴（Ctrl+V）

---

## 项目结构

```
md2wechat/
├── md2wechat.py          # 核心转换脚本
├── README.md              # 说明文档
└── example/
    ├── input.md           # 示例输入
    └── output.html        # 示例输出
```

---

## 支持的元素

| Markdown 元素 | 转换效果 |
|--------------|---------|
| `# 标题` | H1 居中带底部边框 |
| `## 标题` | H2 带装饰线 |
| `### 标题` | H3 带左侧竖线 |
| `**加粗**` | 黄色高亮背景 |
| `` `代码` `` | 橙红色内联代码块 |
| ` ```代码块``` ` | 仿 Mac 窗口代码块 |
| `> 引用` | 左侧蓝色边框引用块 |
| `- 列表` | 蓝色圆点列表 |
| `1. 有序列表` | 蓝色数字列表 |
| `| 表格 |` | 蓝色表头表格 |
| `---` | 居中装饰分隔线 |

---

## 技术细节

- **Python 版本**：3.8+
- **依赖库**：`markdown`
- **编码支持**：UTF-8、UTF-8-BOM、GB18030、GBK 自动识别
- **输出格式**：纯 HTML（无外部 CSS/JS 引用）

---

## License

MIT License

---

## 致谢

灵感来源于微信公众号运营者的排版需求，用技术让内容创作更高效。
