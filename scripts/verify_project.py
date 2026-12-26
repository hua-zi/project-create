"""Check the project layout, core document links and local resource entries."""
import argparse
import os
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

from init_project import ASSETS, DIRS, RESOURCES, files
from project_rules import git_checks, link_rules, missing_instructions


def main():
    """Return nonzero for missing core structure, invalid links or empty files."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--experiment', action='append', default=[])
    args = parser.parse_args()
    root = args.root.expanduser().resolve()
    errors = []
    for name in DIRS:
        if not (root / name).is_dir():
            errors.append(f'缺少目录 {name}')
    for name in RESOURCES:
        path = root / name
        if path.is_dir():
            print(name, '->', path.resolve())
        elif os.path.lexists(path) or (Path.home() / 'softwares' / name).is_dir():
            errors.append(f'资源入口不可用 {path}')
        else:
            print('跳过缺失的本机资源', name)
    for name, _, _ in [*files(args.experiment), ('.gitignore', '', '')]:
        path = root / name
        if not path.is_file():
            errors.append(f'缺少文件 {name}')
            continue
        content = path.read_text(encoding='utf-8')
        if not content.strip():
            errors.append(f'文件为空 {name}')
        if name.endswith('results.md') and 'Current Summary' not in content[:500]:
            errors.append(f'首屏缺少 Current Summary {name}')
        if name.endswith('.md'):
            prose = re.sub(r'^```.*?^```', '', content, flags=re.M | re.S)
            for raw in re.findall(r'\]\(([^)]+)\)', prose):
                link = urlsplit(raw.strip('<>'))
                if not link.scheme and not link.netloc and link.path:
                    if not (path.parent / unquote(link.path)).exists():
                        errors.append(f'链接失效 {name} -> {raw}')
    agents = root / 'AGENTS.md'
    if agents.is_file() and missing_instructions(
            (ASSETS / 'AGENTS.md').read_text(encoding='utf-8'), agents.read_text(encoding='utf-8')):
        errors.append('AGENTS.md 缺少文档汇报或 Git 提交规则')
    links = link_rules(root, {})
    ignore = root / '.gitignore'
    if ignore.is_file():
        patterns = set(ignore.read_text(encoding='utf-8').splitlines())
        required = {'/ref-papers/', '/ref-repos/', *links.values()}
        required.update('/' + name for name in RESOURCES if not os.path.lexists(root / name))
        for rule in sorted(required - patterns):
            errors.append(f'.gitignore 缺少 {rule}')
    errors.extend(git_checks(root, links))
    if errors:
        parser.exit(1, '\n'.join(errors) + '\n')
    print('结构与核心文档检查通过', root)


if __name__ == '__main__':
    main()
