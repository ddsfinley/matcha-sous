"""Build the public copy of the static site.
Usage: build_public.py <source dir> <output dir>

Only the file types and places listed here are published, so a new internal
file in site/ stays private unless it is added on purpose. HTML comments are
stripped, assets no page uses are left out, and every page gets a content
security policy that allows its own inline scripts and nothing else."""
import base64, hashlib, pathlib, re, shutil, sys

PUBLIC = ('*.html', 'journal/*.html', 'robots.txt', 'sitemap.xml', 'favicon.svg', 'apple-touch-icon.png',
          'assets/css/*.css', 'assets/fonts/*.woff2', 'assets/img/*.webp', 'assets/img/*.png', 'assets/img/*.jpg',
          'assets/img/*.svg', 'assets/vid/*.webm', 'assets/vid/*.mp4', 'assets/docs/*.pdf')

src, out = map(pathlib.Path, sys.argv[1:3])
if out.exists():
    shutil.rmtree(out)
files = sorted({f for p in PUBLIC for f in src.glob(p) if f.is_file()})
if not files:
    sys.exit(f'nothing to publish in {src}')
for f in files:
    to = out / f.relative_to(src)
    to.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(f, to)


def policy(html):
    if re.search(r'<[^>]+\son[a-z]+\s*=', html, re.I):
        sys.exit('inline event handler found: the security policy would block it')
    scripts = re.findall(r'<script>(.*?)</script>', html, re.S)
    hashes = ' '.join("'sha256-%s'" % base64.b64encode(hashlib.sha256(s.encode()).digest()).decode() for s in scripts)
    return ("default-src 'none'; script-src %s; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
            "font-src 'self'; media-src 'self'; form-action 'none'; base-uri 'none'" % (hashes or "'none'"))


for f in out.rglob('*.html'):
    s = re.sub(r'<!--.*?-->\n?', '', f.read_text(encoding='utf-8'), flags=re.S)
    meta = (f'<meta http-equiv="Content-Security-Policy" content="{policy(s)}">\n'
            '<meta name="referrer" content="strict-origin-when-cross-origin">\n')
    s, n = re.subn(r'(<meta charset="utf-8">\n)', lambda m: m.group(1) + meta, s, count=1)
    if n != 1:
        sys.exit(f'{f}: no <meta charset="utf-8"> to anchor the security policy to')
    f.write_text(s, encoding='utf-8', newline='')

text = '\n'.join(f.read_text(encoding='utf-8') for p in ('*.html', '*.css', '*.xml') for f in out.rglob(p))
for f in sorted((out / 'assets').rglob('*')):
    if f.is_file() and f.suffix != '.css' and f.name not in text:
        f.unlink()

print('published:', *sorted(str(f.relative_to(out)) for f in out.rglob('*') if f.is_file()), sep='\n  ')
