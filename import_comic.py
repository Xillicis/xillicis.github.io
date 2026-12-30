"""Import your own numbered comic images into the static reader. Python 3.8+."""
import argparse
import json
from pathlib import Path
import re
from zipfile import ZipFile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('source', type=Path, help='folder or ZIP containing only the strips')
parser.add_argument('--yes', action='store_true', help='accept the displayed order automatically')
args = parser.parse_args()
dest = Path(__file__).resolve().parent / 'comic'
dest.mkdir(exist_ok=True)
types = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.avif'}

def order(name):
    # Recognize DeviantArt filenames such as greens_test_12_by_xillicis-d123.png
    stem = Path(name).stem.lower()
    for prefix, number in {'d2zv1og-':16, 'd5l1gyz-':18, 'd5m6zh4-':19, 'green_s_test_by_xillicis_':1}.items():
        if stem.startswith(prefix):
            return (number, [stem])
    match = re.search(r'(?:test|strip|page)[ _.-]*(\d+)',stem)
    return (int(match[1]) if match else 0, [int(t) if t.isdigit() else t for t in re.split(r'(\d+)',stem)])

def load(names, read):
    items = sorted((n for n in names if Path(n).suffix.lower() in types and
                    not any(s.startswith(('.', '__MACOSX')) for s in Path(n).parts)), key=order)
    if not items:
        raise SystemExit('No supported images found.')
    for i, name in enumerate(items,1):
        print(f'{i:3}  {name}')
    if not args.yes and input('Replace the current comic with these strips in this order? [y/N] ').lower() not in ('y','yes'):
        return
    paths = []
    for i,name in enumerate(items,1):
        data = read(name)
        if not data.startswith((b'\x89PNG\r\n\x1a\n', b'\xff\xd8', b'GIF87a', b'GIF89a', b'RIFF')) and data[4:8]!=b'ftyp':
            raise SystemExit('Check image file '+name)
        paths.append((f'strip-{i:03}'+Path(name).suffix.lower(),data))
    for filename,data in paths:
        (dest/filename).write_bytes(data)
    urls=['comic/'+name for name,_ in paths]
    (dest/'pages.js').write_text('window.comicPages = '+json.dumps(urls,indent=2)+';\n', encoding='utf-8')
    print('Imported',len(paths),'strips. Open comic.html to review.')

if args.source.is_dir():
    folder=args.source.resolve()
    if dest.resolve()==folder or folder in dest.resolve().parents:
        raise SystemExit('Choose a separate folder containing the source images.')
    load((str(f.relative_to(folder)) for f in folder.rglob('*') if f.is_file()),lambda n:(folder/n).read_bytes())
else:
    with ZipFile(args.source) as archive:
        load(archive.namelist(),archive.read)
