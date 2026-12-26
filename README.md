# project-create

一个用于初始化和整理科研项目的 Codex Skill。新项目可以直接生成中文文档和目录骨架。已有项目可以按代码、实验、参考资料和研究笔记重新归档，并检查迁移后的路径和运行入口。

## 安装

在 Codex 对话框中发送以下消息，使用内置的 Skill Installer 安装。

```text
$skill-installer 从 https://github.com/hua-zi/project-create 的 main 分支安装技能。SKILL.md 位于仓库根目录（.），安装名称为 project-create。
```

安装时需要有该仓库的读取权限。使用时，Codex 会自动运行依赖 Python 3.9 或更高版本的辅助脚本。

## 在 Codex 中使用

在目标项目里打开 Codex，在对话框中输入 `$project-create`，后面写上具体需求。例如

```text
$project-create 检查当前项目是否符合规范，不符合的地方重新整理一下。
```

若技能列表尚未刷新，重新打开 Codex 再试。

| 想做什么 | 发送给 Codex 的指令 |
|---|---|
| 初始化空目录 | `$project-create 初始化当前项目，项目名为 VideoQA，研究目标是减少视频问答的推理开销。` |
| 整理已有项目 | `$project-create 重新整理当前项目，保留已有代码、文档和实验结果。` |
| 指定路径 | `$project-create 整理 /path/to/project，把历史评测结果归档到 experiments 下。` |
| 添加实验记录 | `$project-create 为当前项目添加 baseline 实验记录，保留已有结果。` |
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
│       ├── results.md       # Current Summary
│       └── runs.md          # 命令、版本、参数与日志
├── notes/
│   ├── cur_mainline.md      # 当前研究假设与待定决策
│   └── archive/             # 过期草案
├── ref-papers/              # 论文 LaTeX 源码，只读
├── ref-repos/               # 参考实现与上游快照，只读
└── workspace/               # 自研代码、脚本、配置和测试
    └── tmp/                 # 按任务分目录存放临时文件
```

新对话从 [AGENTS.md 模板](assets/AGENTS.md) 指定的入口接手。把已验证的结论和下一步写入 [HANDOFF.md](assets/docs/HANDOFF.md)，完整实验过程留在 runs.md。研究假设先放 notes，定稿后再进入 docs。

资源目标不存在时会跳过并提示。已有真实目录或软链接会保留，失效链接由检查脚本报告。实验结果默认存放在项目内，大型历史目录可保留在原位置并通过链接访问。

## 已有项目如何迁移

Codex 根据 [技能指令](SKILL.md) 和 [迁移指南](references/migration.md) 盘点项目，判断文件归属、修复路径、整合文档并检查关键入口。遇到同名冲突或可能丢失数据的情况，会保留相关内容并询问。默认不提交或推送项目，也不启动服务。

脚本只执行明确给出的移动映射，补齐缺失模板，并向已有 AGENTS.md 和 .gitignore 追加缺少的规则。重复初始化保留已有文档。移动后旧路径可能在 Git 中显示为删除，新路径显示为未跟踪，提交前应核对两侧内容。

自动移动仅支持同一文件系统内的项目根目录条目。迁移无法整批回滚，若执行中断，请先核对已移动的文件。迁移后还需用项目自身的测试或启动命令验证关键入口。

## 文档汇报与 Git 提交

初始化和整理都会在 AGENTS.md 中写入长期约定。每轮对话若文档有变动，最终回复会逐项列出文档相对路径和改动摘要，移动时注明原路径和新路径。无需在项目中另存对话日志。

ref-papers/ 和 ref-repos/ 仅供本地只读参考。初始化脚本按路径忽略项目中的软链接，包括失效链接，不进入链接目标或嵌套仓库。新建或移动链接后，可重新运行初始化脚本补齐规则。若链接以后换成普通文件，需检查对应忽略规则是否仍适用。

检查脚本会报告 Git 已跟踪的参考资料和软链接。请在提交前核对这些路径，确认后再取消跟踪。脚本保留本地文件和 Git 索引。

## 更新

Skill Installer 遇到同名目录会停止安装。需要更新时，可在 Codex 中发送以下消息。

```text
$skill-installer 请先检查已安装的 project-create，若有本地修改请暂停并告知我。否则将旧版备份到技能目录之外，再从 https://github.com/hua-zi/project-create 的 main 分支根目录（.）安装新版，名称为 project-create。
```

更新技能不会自动修改以前整理过的项目。

## 参考资料

- [从Vibe Coding到Vibe Research：Harness做减法，Human把握关键](https://mp.weixin.qq.com/s/lMTRAGGL72QwKJ1wwTpO_A?click_id=143014818)
