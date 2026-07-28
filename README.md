# 搜狗拼音 → Typeless 词库转换

把**搜狗拼音备份 `.bin`**（新版 `SGPU` 格式）转成 **Typeless 可导入的词表**：一行一个中文词，不含词频、不含拼音。

本仓库是可复用工具包 + Cursor Agent Skill。**不包含**任何人的真实个人词库。

## 流程

```text
搜狗词库备份_YYYY_M_D.bin
        │
        ▼  scripts/parse_sogou_bin.py
   words.tsv  （词 / 词频 / 拼音）
        │
        ▼  scripts/filter_terms.py  (--mode strict)
   filtered.tsv  （行业词 + 地名 + 人名）
        │
        ▼  scripts/export_typeless.py
   typeless_words.csv  （一行一词）
```

## 环境要求

- Python 3.10+
- 安装依赖：`pip install -r requirements.txt`  
  国内推荐镜像：`pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple`

## 快速开始

1. 在 Windows 搜狗输入法中：**属性设置 → 词库 → 用户词库管理 → 导出**  
   优先使用形如 `搜狗词库备份_*.bin` 的备份文件（文件头魔数为 `SGPU`）。
2. 运行：

```powershell
python scripts/parse_sogou_bin.py -i path\to\搜狗词库备份_xxxx.bin -o out\words.tsv
python scripts/filter_terms.py -i out\words.tsv -o out\filtered.tsv --mode strict --config config.example.json
python scripts/export_typeless.py -i out\filtered.tsv -o out\typeless_words.csv
```

或一键：

```powershell
python scripts/run_pipeline.py -i path\to\backup.bin -o out --config config.example.json
```

3. 在 Typeless 桌面端导入 `typeless_words.csv`（一行一词）。

## 过滤模式

| 模式 | 保留内容 |
| --- | --- |
| `strict`（推荐，适配 Typeless 容量限制） | 配置中的行业词标记 + 地名白名单 + 人名词启发式 |
| `broad` | 再用 `wordfreq` zipf 阈值去掉极常见虚词（结果更大） |

请复制 `config.example.json` 为 `config.json`，填入**你自己的**行业关键词与城市。公开 fork 时不要提交真实人名/敏感地名列表。

`config.example.json` 与 `examples/` 里只有占位示例词，需自行替换。

## Agent Skill

仓库内路径：

`.cursor/skills/sogou-to-typeless/SKILL.md`

协助用户做搜狗 → Typeless 转换时，请按该清单执行。

## 致谢与许可证

- 搜狗 `SGPU` 备份解析逻辑改编自 [studyzy/imewlconverter](https://github.com/studyzy/imewlconverter) 的 `SougouBinParser.NewParser`（nopdan / 社区），**GPL-3.0**。
- 本仓库其余胶水代码：MIT（见 `LICENSE`）。

若分发解析脚本，请对派生文件（`scripts/parse_sogou_bin.py`）遵守 GPL-3.0。

## 隐私

- 不包含真实用户词库。
- `examples/` 仅为**合成占位**样例。
- 请勿把生产环境导出文件贴到公开 Issue / PR。
