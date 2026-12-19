# project-create

一个用于初始化和整理科研项目的 Codex Skill。新项目可以直接生成中文文档和目录骨架。已有项目可以按代码、实验、参考资料和研究笔记重新归档，并检查迁移后的路径和运行入口。

## 安装

需要 Git、Python 3.9 或以上版本，以及能读取本仓库的 GitHub SSH 密钥。两个辅助脚本只依赖 Python 标准库。以下命令适用于 Bash，资源链接需要文件系统支持软链接。

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
git clone git@github.com:hua-zi/project-create.git \
  "${CODEX_HOME:-$HOME/.codex}/skills/project-create"
```

如果目标目录已经存在，请先检查它的来源，避免覆盖本地修改。通过上面的方式安装过的用户可直接[更新](#更新)。

## 在 Codex 中使用

在目标项目里打开 Codex，从下面的示例中选择一条发送。若技能列表尚未刷新，重新打开 Codex 再试。

| 想做什么 | 发送给 Codex 的指令 |
|---|---|
| 初始化空目录 | `$project-create 初始化当前项目，项目名为 VideoQA，研究目标是减少视频问答的推理开销。` |
| 整理已有项目 | `$project-create 重新整理当前项目，保留已有代码、文档和实验结果。` |
| 指定路径 | `$project-create 整理 /path/to/project，把历史评测结果归档到 experiments 下。` |
| 检查并修正 | `$project-create 检查当前项目是否符合规范，不符合的地方重新整理一下。` |
| 只看方案 | `$project-create 只列出建议的路径映射和迁移风险，不修改文件。` |

**已有项目默认会实际移动文件。** 若希望先审阅方案，请明确要求只读检查。建议先备份重要的未提交内容和被 Git 忽略的数据。

## 生成的项目结构

```text
project/
├── AGENTS.md                # 工作约定与接手顺序
├── README.md                # 项目介绍与导航
├── .gitignore
├── docs/
│   ├── README.md            # 正式文档索引
│   ├── HANDOFF.md           # 当前状态、验证结果和下一步
│   ├── DATASET.md           # 数据来源、划分与评测口径
│   ├── ALGORITHMS.md        # 方法与实现入口
│   ├── BASELINES.md         # 对照方法和比较条件
│   ├── ENV.md               # 环境、资源与启动命令
│   └── spec/                # 已定稿方案
├── data/                    # 默认指向 ~/softwares/data
├── hf_model/                # 默认指向 ~/softwares/hf_model
├── experiments/
│   └── <name>/              # 有具体实验时创建
│       ├── results.md       # 首屏 Current Summary
│       └── runs.md          # 命令、版本、参数与日志
├── notes/
│   ├── cur_mainline.md      # 当前研究假设与待定决策
│   └── archive/             # 过期草案
├── ref-papers/              # 论文 LaTeX 源码，只读
├── ref-repos/               # 参考实现与上游快照
└── workspace/               # 自研代码、脚本、配置和测试
    └── tmp/                 # 按任务分目录存放临时文件
```

新对话从 [AGENTS.md 模板](assets/AGENTS.md) 指定的入口接手。把已验证的结论和下一步写入 [HANDOFF.md](assets/docs/HANDOFF.md)，完整实验过程留在 runs.md。研究假设先放 notes，定稿后再进入 docs。

资源目标不存在时会跳过并提示。已有真实目录或软链接会保留，失效链接由检查脚本报告。实验结果默认存放在项目内，大型历史目录可保留在原位置并通过链接访问。

## 已有项目如何迁移

Codex 根据 [技能指令](SKILL.md) 和 [迁移指南](references/migration.md) 盘点项目，判断文件归属、修复路径、整合文档并检查关键入口。遇到同名冲突或可能丢失数据的情况，会保留相关内容并询问。默认不提交或推送项目，也不启动服务。

脚本只执行明确给出的移动映射，补齐缺失模板并追加缺少的忽略规则。重复初始化不会覆盖已有文档。移动后旧路径可能在 Git 中显示为删除，新路径显示为未跟踪，提交前应核对两侧内容。

## 直接使用命令行

也可以独立调用脚本。下列示例使用同一个 Shell，请先把 ROOT 换成实际的项目路径。

```bash
SKILL="${CODEX_HOME:-$HOME/.codex}/skills/project-create"
ROOT="/path/to/project"
```

**初始化并检查项目**

```bash
python3 "$SKILL/scripts/init_project.py" "$ROOT" \
  --name VideoQA --direction 视频理解 --goal 降低推理开销
python3 "$SKILL/scripts/verify_project.py" "$ROOT"
```

**给已有项目添加实验记录**

```bash
python3 "$SKILL/scripts/init_project.py" "$ROOT" --experiment baseline
python3 "$SKILL/scripts/verify_project.py" "$ROOT" --experiment baseline
```

**预览目录迁移**

假设根目录已有 src 和 tests，且对应目标尚不存在。先预览，确认后去掉 `--dry-run` 执行一次。

```bash
python3 "$SKILL/scripts/init_project.py" "$ROOT" --dry-run \
  --move src=workspace/src --move tests=workspace/tests
```

移动只支持同一文件系统内的根目录条目。脚本不自动改写导入、启动参数或 CI，也不提供整批回滚。执行中断后先核对已完成的移动。检查脚本覆盖目录、核心文档链接、资源入口和指定实验，迁移后仍需运行项目自己的最小验证命令。

## 更新

仅在通过 Git 克隆安装的技能目录内执行。

```bash
git -C "${CODEX_HOME:-$HOME/.codex}/skills/project-create" pull --ff-only
```

更新技能不会自动修改以前整理过的项目。

## 参考资料

- [从Vibe Coding到Vibe Research：Harness做减法，Human把握关键](https://mp.weixin.qq.com/s/lMTRAGGL72QwKJ1wwTpO_A?click_id=143014818)
