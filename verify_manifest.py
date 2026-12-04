"""Check evidence hashes, normalising text line endings as documented."""
import hashlib
import json
from pathlib import Path
import sys


def main():
    manifest=json.loads(Path('audit_manifest.json').read_text(encoding='utf-8'))
    failures=[]
    for name,expected in manifest['sha256'].items():
        path=Path(name)
        if not path.is_file():
            failures.append(f'missing: {name}');continue
        content=path.read_bytes()
        if path.suffix in ('.py','.md','.txt','.json','.csv'):
            content=content.replace(b'\r\n',b'\n')
        if hashlib.sha256(content).hexdigest()!=expected:
            failures.append(f'hash mismatch: {name}')
    if failures:
        print('\n'.join(failures));return 1
    print(f'Manifest verified: {len(manifest["sha256"])} files');return 0


if __name__=='__main__':sys.exit(main())
