"""Convert the Al Rida design-canvas page (Main.dc.html) into a standalone static site.

Usage: python3 build.py path/to/Main.dc.html > index.html
The output uses Preact + htm (vendored in ./vendor) and needs no build step.
"""
import re
import sys

src = open(sys.argv[1], encoding='utf-8').read()

helmet = re.search(r'<helmet>(.*?)</helmet>', src, re.S).group(1).strip()
xdc = re.search(r'<x-dc>(.*?)</x-dc>', src, re.S).group(1)
xdc = re.sub(r'<helmet>.*?</helmet>', '', xdc, flags=re.S)
xdc = re.sub(r'<!--.*?-->', '', xdc, flags=re.S).strip()
script = re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>', src, re.S).group(1).strip()

HOLE = re.compile(r'\{\{\s*([^}]+?)\s*\}\}')
scope = []


def expr(path):
    path = path.strip()
    if re.fullmatch(r'(true|false|null|-?\d+(\.\d+)?)', path):
        return path
    head = path.split('.')[0]
    if head in scope or head == '$index':
        return path
    return 'v.' + path


def esc_static(text):
    return text.replace('\\', '\\\\').replace('`', '\\`').replace('${', '\\${')


def sub_holes(text):
    out, pos = [], 0
    for m in HOLE.finditer(text):
        out.append(esc_static(text[pos:m.start()]))
        out.append('${' + expr(m.group(1)) + '}')
        pos = m.end()
    out.append(esc_static(text[pos:]))
    return ''.join(out)


ATTR = re.compile(r'([^\s=/>]+)(?:="([^"]*)")?')
VOID = {'input', 'img', 'br', 'hr', 'meta', 'link'}


def convert_tag(tag):
    closing = tag.startswith('</')
    name = re.match(r'</?\s*([a-zA-Z][\w-]*)', tag).group(1)
    if closing:
        if name == 'sc-for':
            scope.pop()
            return '`)}'
        if name == 'sc-if':
            return '` : null}'
        return tag
    body = tag[1 + len(name):-1].rstrip()
    selfclose = body.endswith('/')
    if selfclose:
        body = body[:-1]
    attrs = [(m.group(1), m.group(2)) for m in ATTR.finditer(body)]
    attrs = [(k, v) for k, v in attrs if not k.startswith('hint-')]
    if name == 'sc-for':
        d = dict(attrs)
        lst = HOLE.fullmatch(d['list']).group(1)
        e = expr(lst)
        scope.append(d['as'])
        return '${(' + e + ' || []).map((' + d['as'] + ', $index) => html`'
    if name == 'sc-if':
        d = dict(attrs)
        e = expr(HOLE.fullmatch(d['value']).group(1))
        return '${(' + e + ') ? html`'
    typ = dict(attrs).get('type', '')
    parts = []
    for k, v in attrs:
        if k == 'onChange' and (name == 'textarea' or (name == 'input' and typ in ('text', 'tel', 'email', ''))):
            k = 'onInput'
        if v is None:
            parts.append(k)
            continue
        whole = HOLE.fullmatch(v.strip())
        if whole:
            parts.append(k + '=${' + expr(whole.group(1)) + '}')
        else:
            parts.append(k + '="' + sub_holes(v) + '"')
    out = '<' + name + (' ' + ' '.join(parts) if parts else '')
    if selfclose or name in VOID:
        out += ' />'
    else:
        out += '>'
    return out


TAG = re.compile(r'<[^>]+>')
pieces, pos = [], 0
for m in TAG.finditer(xdc):
    pieces.append(sub_holes(xdc[pos:m.start()]))
    pieces.append(convert_tag(m.group(0)))
    pos = m.end()
pieces.append(sub_holes(xdc[pos:]))
template = ''.join(pieces)
assert not scope, scope

page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Al Rida — Bekaa Valley growers</title>
<meta name="description" content="Al Rida, family growers in Lebanon's Bekaa Valley: peaches, apples, pears, grapes, onions and potatoes, fresh, frozen and for wineries. Order on WhatsApp, cash on delivery.">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ccircle cx='50' cy='56' r='36' fill='%23F4A274'/%3E%3Cpath d='M54 22 C64 6 86 6 92 14 C80 24 66 26 54 22Z' fill='%236E9A4C'/%3E%3C/svg%3E">
{helmet}
</head>
<body>
<div id="app"></div>
<noscript>This site needs JavaScript to show the farm story and the basket.</noscript>
<script type="module">
import {{ h, render, Component as PreactComponent }} from './vendor/preact.module.js';
import htm from './vendor/htm.module.js';
const html = htm.bind(h);
const DCLogic = PreactComponent;

{script}

Component.prototype.render = function () {{
  const v = this.renderVals();
  return html`{template}`;
}};

render(h(Component, {{}}), document.getElementById('app'));
</script>
</body>
</html>
'''
sys.stdout.write(page)
