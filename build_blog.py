"""Build trusted posts with Python 3.8+ and Pandoc. No network required."""
import re, shutil, subprocess, sys
from datetime import date, datetime
from pathlib import Path
from html import escape as esc
from itertools import groupby

root = Path(__file__).resolve().parent
blog = root / 'blog'
(blog / 'images').mkdir(parents=True, exist_ok=True)
if not shutil.which('pandoc'):
    sys.exit('Install Pandoc first: sudo apt install pandoc')
posts = []
for f in sorted((root / 'posts').glob('*.md'), reverse=True):
    if f.name.startswith('_'):
        continue
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}-[a-z0-9-]+', f.stem):
        sys.exit('Expected YYYY-MM-DD-short-title.md: ' + f.name)
    day = date.fromisoformat(f.name[:10])
    title, _, body = f.read_text(encoding='utf8').strip().partition('\n')
    if not title.startswith('# ') or not body.strip():
        sys.exit('Start with # Title followed by a blank line and your post: ' + f.name)
    title = esc(title[2:].strip())
    source = re.search(r'<!-- Original: (https://xillicis.blogspot.com/\S+) \| (\S+) -->', body)
    stamp, original = day.isoformat(), ''
    label = day.strftime('%B %d, %Y').replace(' 0', ' ')
    if source:
        url, stamp = source.groups()
        label += datetime.fromisoformat(stamp).strftime(' · %I:%M %p')
        original = f'<p class="origin"><a href="{esc(url)}">Original on Blogspot ↗</a></p>'
        body = body.replace(source.group(), '')
    content = subprocess.run(['pandoc','-f','gfm','-t','html5','--wrap=none'],
                             input=body, text=True, encoding='utf8', capture_output=True, check=True).stdout
    posts.append((day.year, f.stem+'.html', title, f'<time datetime="{stamp}">{label}</time>', content, original))
if not posts:
    sys.exit('No posts found.')

author_note = '<p class="author-note">I write every post on this blog myself, without using AI. <span>— Xillicis</span></p>'

def page(title, content, prefix=''):
    return f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | Xillicis’ Corner</title>
<link rel="stylesheet" href="{prefix}style.css">
<link rel="stylesheet" href="{prefix}blog/reading.css">
<link rel="icon" href="{prefix}art/blog.svg">
<style>
.author-note {{font:0.93rem/1.55 system-ui,sans-serif;color:#d1cbe7;margin:1rem 6%}}
.author-note span {{white-space:nowrap;color:#ffdc99}}
article .author-note {{margin:1.5rem 0 0;padding-top:1rem;border-top:1px solid #494370}}
</style>
</head><body><main id="top">
<header><a href="{prefix}index.html"><img src="{prefix}art/logo.svg" alt="Xillicis’ Corner"></a></header>
{content}
<footer><a href="{prefix}index.html">◀ Main menu</a> ✦ <a href="#top">Back to top ↑</a></footer>
</main></body></html>
'''

index = '<h1 class="label">Xillicis’ Blog</h1>' + author_note + '<div class="archive">'
for year, group in groupby(posts, key=lambda p:p[0]):
    index += f'<h2>{year}</h2>'
    for _, name, title, stamp, _, _ in group:
        index += f'<a class="entry" href="blog/{name}"><span>{stamp}<strong>{title}</strong></span><b aria-hidden="true">▶</b></a>\n'
index += '</div><p><a href="https://xillicis.blogspot.com/">Visit the original Blogspot archive ↗</a></p>'
for i, (_, name, title, stamp, content, original) in enumerate(posts):
    links = []
    for j, direction in [(i+1,'← Older'), (i-1,'Newer →')]:
        if 0 <= j < len(posts):
            links.append(f'<a href="{posts[j][1]}">{direction}<br>{posts[j][2]}</a>')
    html = f'''<article>
<a href="../blog.html">◀ All posts</a>
<h1>{title}</h1>{stamp}
<div class="prose">{content}</div>
{author_note}
{original}</article>
<nav aria-label="More posts">{''.join(links)}</nav>'''
    (blog / name).write_text(page(title, html, '../'), encoding='utf8')
(root / 'blog.html').write_text(page('Blog', index), encoding='utf8')
print('Built', len(posts), 'posts and blog.html')
