"""Copy what the static site and the Shopify theme share from site/ into
shopify-theme/: the stylesheet, and the text of the inner pages (as snippets
that sections/main-page.liquid picks by page handle).
Run after editing site/: python3 .github/scripts/sync_theme.py"""
import pathlib, re, shutil

ROOT = pathlib.Path(__file__).resolve().parents[2]
SITE, THEME = ROOT / 'site', ROOT / 'shopify-theme'

LINKS = {
    'index.html#order': '/#order', 'index.html': '/',
    'how-to-use.html': '/pages/how-it-works', 'about.html': '/pages/our-story',
    'faq.html': '/pages/faq', 'wholesale.html': '/pages/wholesale',
    'stockists.html': '/pages/where-to-buy', 'warranty.html': '/pages/limited-warranty',
    'terms-of-sale.html': '/pages/terms-of-sale', 'privacy-policy.html': '/pages/privacy-policy',
    'accessibility.html': '/pages/accessibility',
}


def css():
    s = (SITE / 'assets/css/site.css').read_text(encoding='utf-8')
    s = re.sub(r"@font-face\{[^}]*\}\n?", '', s)
    s = re.sub(r'(?<!h1,)\.buybox h2(?=[,{])', '.buybox h1,.buybox h2', s)
    for a, b in (('.split-item h3', '.split-item h2'), ('.jhome h3', '.jhome h2')):
        s = re.sub(re.escape(a) + r'(?=[,{])', f'{b},{a}', s)
    s = s.rstrip() + '\n\n' + (ROOT / '.github/scripts/theme-only.css').read_text(encoding='utf-8')
    (THEME / 'assets/base.css').write_text(s, encoding='utf-8')


def once(s, old, new):
    if s.count(old) != 1:
        raise SystemExit(f'expected exactly one match, found {s.count(old)}: {old[:80]}')
    return s.replace(old, new)


def cut(s, start, end):
    i = s.index(start)
    return s[:i] + s[s.index(end, i) + len(end):]


def page(src, tweak=None):
    html = (SITE / src).read_text(encoding='utf-8')
    s = re.search(r'<main id="main">(.*?)</main>', html, re.S).group(1)
    s = re.sub(r'<!--.*?-->\n?', '', s, flags=re.S)
    if tweak:
        s = tweak(s)

    def asset(m):
        name = m.group(1).split('/')[-1]
        shutil.copyfile(SITE / m.group(1), THEME / 'assets' / name)
        return "{{ '" + name + "' | asset_url }}"
    s = re.sub(r'(?<=")(assets/(?:img|docs)/[^"]+)(?=")', asset, s)
    for k in sorted(LINKS, key=len, reverse=True):
        s = s.replace(f'href="{k}"', f'href="{LINKS[k]}"')
    left = re.findall(r'(?:href|src)="(?!https?:|mailto:|/|#|\{\{)[^"]*"', s)
    if left:
        raise SystemExit(f'{src}: links not converted: {left}')
    return s.strip() + '\n'


def about(s):
    return cut(s, '<section aria-label="From the Journal">', '</section>')


def stockists(s):
    s = re.sub(r'<div class="price">.*?</div>', "{%- render 'price', p: collections.all.products.first -%}", s, count=1)
    return s


def terms(s):
    return once(s, "We accept the payment methods shown at checkout once checkout is live; nothing is charged through this site today, since orders are currently placed by writing to us directly.",
                'We accept the payment methods shown at checkout.')


def accessibility(s):
    s = once(s, 'Pages still work when zoomed to 200% and on narrow phone screens.</p>',
             'Pages still work when zoomed to 200% and on narrow phone screens.</p>\n'
             '        <p>The Accessibility button in the corner of each store page lets you make text larger, raise the contrast, switch to a simpler font, underline links and stop animations. Your choices are saved in your own browser. The button isn&rsquo;t available on the checkout pages.</p>')
    return once(s, 'Orders are currently placed by email. Once online checkout opens, it will be provided by Shopify, which maintains its own accessibility program for its checkout pages.',
                'Checkout and payment are provided by Shopify, which maintains its own accessibility program for those pages.')


def wholesale(s):
    i, j = s.index('<form'), s.index('</form>') + len('</form>')
    form = s[i:j]
    form = re.sub(r'<form[^>]*>', '', form).replace('</form>', '')
    for a, b in (('name="Name"', 'name="contact[name]"'), ('name="Company"', 'name="contact[Company]"'),
                 ('name="Email"', 'name="contact[email]"'), ('name="Units"', 'name="contact[Estimated units]"'),
                 ('name="Message"', 'name="contact[body]"')):
        form = once(form, a, b)
    form = once(form, 'Submitting opens a pre-filled email from your mail app. Nothing is stored on this site.',
                'We use these details to answer your enquiry. See our <a href="/pages/privacy-policy">privacy policy</a>.')
    form = once(form, 'type="email" autocomplete="email" required>', 'type="email" autocomplete="email" required value="{{ form.email | escape }}"{% if form.errors contains \'email\' %} aria-invalid="true" aria-describedby="ws-status"{% endif %}>')
    form = once(form, '</textarea>', '{{ form.body | escape }}</textarea>')
    form = ("{% form 'contact', id: 'wsform' %}<div class=\"form formcard\">\n"
            "          {%- if form.posted_successfully? -%}<p id=\"ws-status\" role=\"status\" tabindex=\"-1\"><b>Thank you.</b> Your enquiry is on its way. We reply within one business day.</p>{%- endif -%}\n"
            "          {%- if form.errors -%}<div id=\"ws-status\" role=\"alert\" tabindex=\"-1\"><b>Your enquiry was not sent.</b> {{ form.errors | default_errors }}</div>{%- endif -%}\n"
            "          <input type=\"hidden\" name=\"contact[Type]\" value=\"Wholesale enquiry\">"
            + form + "</div>{% endform %}")
    return s[:i] + form + s[j:] + "\n<script>(function () { var s = document.getElementById('ws-status'); if (s) s.focus(); })();</script>\n"


def warranty(s):
    return s + "\n<script>document.getElementById('print-page').addEventListener('click', function () { window.print(); });</script>\n"


def privacy():
    s = (ROOT / 'shopify-pages/privacy-policy.html').read_text(encoding='utf-8')
    lead, body = s.split('</p>', 1)
    return ('<section class="pagehero">\n  <div class="wrap inner">\n    <h1 class="display">Privacy <em>policy.</em></h1>\n    '
            + lead + '</p>\n  </div>\n</section>\n<section aria-label="Privacy policy">\n  <div class="wrap">\n    <div class="article">\n'
            + body.strip() + '\n    </div>\n  </div>\n</section>\n')


css()
PAGES = {
    'our-story': page('about.html', about), 'how-it-works': page('how-to-use.html'), 'faq': page('faq.html'),
    'wholesale': page('wholesale.html', wholesale), 'where-to-buy': page('stockists.html', stockists),
    'limited-warranty': page('warranty.html', warranty), 'terms-of-sale': page('terms-of-sale.html', terms),
    'accessibility': page('accessibility.html', accessibility), 'privacy-policy': privacy(),
}
note = '{%- comment -%} Generated from site/ by .github/scripts/sync_theme.py. Edit the page there, not here. {%- endcomment -%}\n'
for name, html in PAGES.items():
    (THEME / f'snippets/page-{name}.liquid').write_text(note + html, encoding='utf-8')
print('synced', len(PAGES), 'pages and base.css')
