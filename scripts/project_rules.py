"""Shared project instructions, literal symlink patterns and read-only Git checks."""
import os
from pathlib import Path
import subprocess

REFERENCES = ('ref-papers', 'ref-repos')
HEADING = '## 文档汇报与 Git 提交'


def missing_instructions(template, text):
    rules = template.split(HEADING, 1)[1].strip().splitlines()
    missing = [rule for rule in rules if rule not in text.splitlines()]
    if missing and HEADING not in text.splitlines():
        return [HEADING, '', *missing]
    return missing


def link_rules(root, moves):
    """Map links to their final names, including a preview of pending moves."""
    rules = {}
    pending = [root]
    while pending:
        directory = pending.pop()
        if directory != root and os.path.lexists(directory / '.git'):
            continue
        with os.scandir(directory) as entries:
            for entry in entries:
                if entry.name == '.git':
                    continue
                if entry.is_symlink():
                    rel = Path(entry.path).relative_to(root)
                    target = moves.get(root / rel.parts[0], root / rel.parts[0])
                    final = target.joinpath(*rel.parts[1:]).relative_to(root)
                    if final.parts[0] in REFERENCES and len(final.parts) > 1:
                        continue
                    raw = final.as_posix()
                    if '\n' in raw or '\r' in raw:
                        raise ValueError(f'链接路径含换行，无法写入 .gitignore {raw!r}')
                    rules[raw] = '/' + ''.join(
                        ('\\' if c in '\\*?[] ' else '') + c for c in raw)
                elif entry.is_dir(follow_symlinks=False):
                    path = Path(entry.path)
                    if moves.get(path, path).relative_to(root).parts[0] not in REFERENCES:
                        pending.append(path)
    return dict(sorted(rules.items()))


def git_checks(root, links):
    """Report index entries without refreshing or modifying the index."""
    def git(*args, data=None):
        return subprocess.run(['git', '-C', str(root), *args], input=data,
                              capture_output=True)

    try:
        inside = git('rev-parse', '--is-inside-work-tree')
    except FileNotFoundError:
        print('未安装 Git，跳过索引和有效忽略规则检查')
        return []
    if inside.stdout.strip() != b'true':
        return ['无法检查 Git 仓库'] if os.path.lexists(root / '.git') else []
    entries = git('ls-files', '--stage', '-z', '--', '.')
    if entries.returncode:
        return ['无法读取 Git 索引']
    tracked = set()
    for item in entries.stdout.split(b'\0'):
        if item:
            meta, raw = item.split(b'\t', 1)
            path = os.fsdecode(raw)
            if (path.split('/', 1)[0] in REFERENCES or path in links
                    or meta.startswith(b'120000 ')):
                tracked.add(path)
    for path in sorted(tracked):
        print(f'警告：Git 已跟踪 {path!r}，禁止提交或推送。保留索引和本地文件，待确认后取消跟踪。')
    paths = set(links) | {name + '/' for name in REFERENCES if name not in links}
    check = git('check-ignore', '--no-index', '-z', '--stdin',
                data=b''.join(os.fsencode(p) + b'\0' for p in paths))
    if check.returncode not in (0, 1):
        return ['无法核实 Git 忽略规则']
    ignored = {os.fsdecode(p) for p in check.stdout.split(b'\0')}
    return [f'Git 忽略规则未生效 {p!r}' for p in sorted(paths - ignored)]
