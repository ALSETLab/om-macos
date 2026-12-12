#!/usr/bin/env python3
"""Check syntax, local documentation links and accidental secrets.

Does not import runners, install dependencies, build or run simulations.
"""
import argparse
import ast
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bash', default='/bin/bash',
                        help='Bash executable for syntax checks (use Git Bash on Windows)')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    files = sorted(p for p in root.rglob('*') if p.is_file()
                   and not {'.git', '__pycache__'}.intersection(p.relative_to(root).parts))
    errors = []
    counts = {'python': 0, 'shell': 0, 'json': 0, 'markdown_links': 0, 'files': len(files)}
    patterns = {
        'GitHub credential': re.compile(r'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})\b'),
        'AWS access key': re.compile(r'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b'),
        'private key': re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'),
        'personal home path': re.compile(r'/' + r'Users/(?!(?:USER|Shared)(?:/|\b)|\*)([^/\s"\\]+)'),
        'personal Windows path': re.compile(r'''[A-Za-z]:[/\\]+Users[/\\]+(?!(?:USER|Public|runneradmin)(?:[/\\]|["']|$))[^/\\\s"']+'''),
    }
    for p in files:
        relative = p.relative_to(root).as_posix()
        try:
            text = p.read_text(encoding='utf-8')
        except UnicodeDecodeError:
            errors.append(f'{relative}: unexpected non-text file')
            continue
        for label, pattern in patterns.items():
            if pattern.search(text):
                errors.append(f'{relative}: possible {label}; inspect locally')
        try:
            if p.suffix == '.py':
                ast.parse(text, filename=relative)
                counts['python'] += 1
            elif p.suffix == '.sh':
                subprocess.run([args.bash, '-n', p.as_posix()], check=True, capture_output=True)
                counts['shell'] += 1
            elif p.suffix == '.json':
                json.loads(text)
                counts['json'] += 1
        except (SyntaxError, ValueError, OSError, subprocess.CalledProcessError) as error:
            errors.append(f'{relative}: {type(error).__name__}')
        if p.suffix == '.md':
            for target in re.findall(r'\]\(([^)]+)\)', text):
                if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', target) or target.startswith('#'):
                    continue
                target = unquote(target.split('#', 1)[0].strip('<>'))
                counts['markdown_links'] += 1
                if not (p.parent/target).exists():
                    errors.append(f'{relative}: missing local link {target}')
    print(json.dumps({'status': 'FAIL' if errors else 'PASS', 'scope': 'Static repository checks only; no build or numerical rerun', 'counts': counts, 'errors': errors}, indent=2))
    return bool(errors)


if __name__ == '__main__':
    sys.exit(main())
