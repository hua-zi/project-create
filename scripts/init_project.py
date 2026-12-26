"""Initialize a research project and apply explicitly mapped same-disk moves."""
import argparse
import os
from pathlib import Path

from project_rules import git_checks, link_rules, missing_instructions

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
DIRS = ('docs', 'docs/spec', 'notes', 'notes/archive', 'workspace', 'workspace/tmp',
        'ref-papers', 'ref-repos', 'experiments')
RESOURCES = ('data', 'hf_model')
PROTECTED = {d.split('/')[0] for d in DIRS} | set(RESOURCES) | {
    '.git', '.gitignore', '.github', 'AGENTS.md', 'LICENSE', 'NOTICE'}
FILES = ('AGENTS.md', 'README.md', 'notes/cur_mainline.md',
         'docs/README.md', 'docs/HANDOFF.md', 'docs/ENV.md',
         'docs/DATASET.md', 'docs/ALGORITHMS.md', 'docs/BASELINES.md')


def component(value):
    """Require a single literal name below the given directory."""
    if value in ('', '.', '..', '.git') or Path(value).name != value:
        raise ValueError(f'无效名称 {value!r}')
    return value


def files(experiments):
    """Yield project and experiment paths with their template names."""
    for name in FILES:
        yield name, name, ''
    for exp in experiments:
        for filename in ('results.md', 'runs.md'):
            yield f'experiments/{component(exp)}/{filename}', f'experiments/{filename}', exp


def check_directory(path):
    """Reject links and collisions before writing inside a project directory."""
    if path.is_symlink() or (path.exists() and not path.is_dir()):
        raise ValueError(f'需人工核对目录 {path}')


def preflight(root, args):
    """Check target containment and all move collisions before any mutation."""
    for name in DIRS:
        check_directory(root / name)
    for exp in args.experiment:
        check_directory(root / 'experiments' / component(exp))
    for name in [n for n, _, _ in files(args.experiment)] + ['.gitignore']:
        path = root / name
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise ValueError(f'需人工核对文件 {path}')
    moves = {}
    for spec in args.move:
        old, _, new = spec.partition('=')
        src, dest = root / component(old), root / new
        parts = Path(new).parts
        if (old in PROTECTED or old.startswith('.') or len(parts) < 2
                or parts[0] not in DIRS or parts[:2] == ('workspace', 'tmp')
                or any(p.startswith('.') for p in parts)):
            raise ValueError(f'不支持的映射 {spec}')
        if src.is_symlink() or not (src.is_file() or src.is_dir()) or os.path.lexists(src / '.git'):
            raise ValueError(f'源缺失、链接或嵌套仓库 {src}')
        if new in DIRS and not src.is_dir():
            raise ValueError(f'标准目录不能替换为文件 {new}')
        if os.path.lexists(dest) or src in moves or any(
                d == dest or d in dest.parents or dest in d.parents for d in moves.values()):
            raise ValueError(f'目标冲突或重复映射 {spec}')
        parent = dest.parent
        while parent != root:
            check_directory(parent)
            parent = parent.parent
        device = next(p for p in dest.parents if p.exists()).stat().st_dev
        if src.stat().st_dev != device:
            raise ValueError(f'跨盘移动需单独处理 {src}')
        moves[src] = dest
    return moves


def initialize(args):
    """Preserve existing files and fill missing paths using the bundled templates."""
    root = args.root.expanduser().resolve()
    if root in (Path.home().resolve(), Path(root.anchor)):
        raise ValueError('请选择具体项目目录')
    check_directory(root)
    moves = preflight(root, args)
    links = link_rules(root, moves) if root.exists() else {}
    for src, dest in moves.items():
        print(f'移动 {src} -> {dest}', flush=True)
        if not args.dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            if os.path.lexists(dest):
                raise FileExistsError(dest)
            src.rename(dest)
    for name in DIRS:
        path = root / name
        check_directory(path)
        if not path.exists():
            print('建目录', name)
            if not args.dry_run:
                path.mkdir(parents=True)
    notices = []
    rules = (ASSETS / 'gitignore').read_text(encoding='utf-8').splitlines()
    for name in RESOURCES:
        link = root / name
        target = Path.home() / 'softwares' / name
        if os.path.lexists(link):
            status = '保留已有目录或链接' if link.is_dir() else '入口不可用，保留并待核对'
        elif target.is_dir():
            status = f'链接到 ~/softwares/{name}'
            if not args.dry_run:
                link.symlink_to(target, target_is_directory=True)
        else:
            status = f'缺少 ~/softwares/{name}，已跳过'
        if not os.path.lexists(link) or link.is_symlink():
            rules.append('/' + name)
        notices.append(f'- {name} 当前处理情况为{status}。')
        print(notices[-1])
    for name, template, exp in files(args.experiment):
        path = root / name
        if os.path.lexists(path):
            continue
        print('补建', name)
        if args.dry_run:
            continue
        check_directory(path.parent)
        path.parent.mkdir(parents=True, exist_ok=True)
        content = (ASSETS / template).read_text(encoding='utf-8')
        values = dict(name=args.name or root.name, direction=args.direction,
                      goal=args.goal, resources='\n'.join(notices), experiment=exp)
        for key, value in values.items():
            content = content.replace('{{' + key + '}}', value)
        with path.open('x', encoding='utf-8') as stream:
            stream.write(content)
    agents = root / 'AGENTS.md'
    if agents.exists():
        extra = missing_instructions((ASSETS / 'AGENTS.md').read_text(encoding='utf-8'),
                                     agents.read_text(encoding='utf-8'))
        if extra:
            print('补充 AGENTS.md', *extra)
            if not args.dry_run:
                with agents.open('a', encoding='utf-8') as stream:
                    stream.write('\n\n' + '\n'.join(extra) + '\n')
    rules.extend(links.values())
    ignore = root / '.gitignore'
    current = ignore.read_text(encoding='utf-8') if ignore.exists() else ''
    existing = set(current.splitlines())
    missing = [rule for rule in dict.fromkeys(rules)
               if rule and not rule.startswith('#') and rule not in existing]
    if missing:
        print('补充 .gitignore', *missing)
        if not args.dry_run:
            with ignore.open('a', encoding='utf-8') as stream:
                if current and not current.endswith('\n'):
                    stream.write('\n')
                stream.write('\n'.join(missing) + '\n')

    if not args.dry_run:
        for problem in git_checks(root, links):
            print('警告：', problem)


def main():
    """Parse an explicit project location and optional migration mappings."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--name')
    parser.add_argument('--direction', default='待补充')
    parser.add_argument('--goal', default='待补充')
    parser.add_argument('--experiment', action='append', default=[])
    parser.add_argument('--move', action='append', default=[], metavar='SRC=DEST')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    try:
        initialize(args)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
