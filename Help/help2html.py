#!/usr/bin/env python3
"""4.2 TjLaZer: turns the WinHelp source (RTF/Help.rtf, Atari800Win.cnt, .hm, .ha)
into one HTML page, because Windows 10 and 11 can no longer show .HLP files.

usage: python3 help2html.py <output folder>      (run in the Help folder)
Writes <output>/index.html and <output>/img/*.png. Needs Pillow for the pictures.
"""
import sys, os, re, html, glob

SKIP_DEST = {'fonttbl','colortbl','stylesheet','info','pict','object','header','footer','headerl','headerr',
             'footerl','footerr','ftnsep','ftnsepc','aftnsep','aftnsepc','listtable','listoverridetable',
             'rsidtbl','generator','datastore','themedata','colorschememapping','latentstyles','xmlnstbl',
             'mmathPr','pgptbl','revtbl','fldinst','pntext','pn','listtext','shp','shpinst','nonshppict',
             'wgrffmtfilter','template','operator','author','title','company','filetbl','bkmkstart','bkmkend'}

class St:
    __slots__ = ('b','i','ul','jump','hidden','mono','sup')
    def __init__(s, o=None):
        for k in s.__slots__: setattr(s, k, getattr(o, k) if o else False)

def tokenize(data):
    """yields ('{',) ('}',) ('ctl', word, param) ('txt', str)"""
    i, n = 0, len(data); buf = []
    def flush():
        if buf:
            t = ''.join(buf); buf.clear(); return ('txt', t)
    while i < n:
        c = data[i]
        if c in '{}':
            t = flush()
            if t: yield t
            yield (c,); i += 1
        elif c == '\\':
            d = data[i+1] if i+1 < n else ''
            if d in '\\{}':
                buf.append(d); i += 2
            elif d == "'":
                buf.append(bytes([int(data[i+2:i+4], 16)]).decode('cp1250', 'replace')); i += 4
            elif d == '~': buf.append('\u00a0'); i += 2
            elif d == '_': buf.append('-'); i += 2
            elif d == '-': i += 2
            elif d == '*':
                t = flush()
                if t: yield t
                yield ('ctl', '*', None); i += 2
            elif d in '\r\n':
                t = flush()
                if t: yield t
                yield ('ctl', 'par', None); i += 2
            elif d.isalpha():
                m = re.compile(r'([a-zA-Z]+)(-?\d+)? ?').match(data, i+1)
                t = flush()
                if t: yield t
                yield ('ctl', m.group(1), int(m.group(2)) if m.group(2) else None); i = m.end()
            else:
                i += 2
        elif c in '\r\n':
            i += 1
        else:
            buf.append(c); i += 1
    t = flush()
    if t: yield t

SYMS = {'bullet':'\u2022','endash':'\u2013','emdash':'\u2014','lquote':'\u2018','rquote':'\u2019',
        'ldblquote':'\u201c','rdblquote':'\u201d','tab':'\t','line':'\n'}

def parse(path):
    """returns list of topics; topic = {'notes': {marker: [text]}, 'blocks': [...]}
    block = ('p', runs, props) | ('row', [cells]) ; cell = list of paragraphs (runs)
    run = (text, St)"""
    data = open(path, encoding='latin-1').read()
    fonts_mono = set()
    for m in re.finditer(r'\{\\f(\d+)[^{}]*?\\fmodern', data): fonts_mono.add(int(m.group(1)))
    topics = []; cur = {'notes': {}, 'blocks': []}
    stack = []; st = St(); skip = 0
    para = []; par_props = {'bullet': False, 'intbl': False, 'heading': False, 'indent': 0}
    cells = []; cellparas = []
    foot = None; foot_depth = 0; last_char = ''
    uc_skip = 0; pending_dest = False; depth = 0
    def end_par():
        nonlocal para, par_props
        if par_props['intbl']:
            cellparas.append((para, dict(par_props)))
        elif para or True:
            cur['blocks'].append(('p', para, dict(par_props)))
        para = []; par_props = dict(par_props); par_props['bullet'] = False
    for tok in tokenize(data):
        k = tok[0]
        if k == '{':
            depth += 1; stack.append((St(st), skip)); pending_dest = False
            if skip: skip += 0
            continue
        if k == '}':
            depth -= 1
            if foot is not None and depth < foot_depth:
                mk, txt = foot; txt = ''.join(txt).strip()
                txt = txt.lstrip(mk).strip() if txt.startswith(mk) else txt
                cur['notes'].setdefault(mk, []).append(txt); foot = None
            st, skip = stack.pop() if stack else (St(), 0)
            continue
        if skip:
            if k == 'ctl' and tok[1] == 'listtext': pass
            continue
        if k == 'ctl':
            w, p = tok[1], tok[2]
            if w == '*':
                pending_dest = True; continue
            if w in SKIP_DEST or (pending_dest and w not in ('footnote',)):
                if w in ('listtext', 'pntext'): par_props['bullet'] = True
                skip = 1; pending_dest = False; continue
            pending_dest = False
            if w == 'footnote':
                foot = (last_char if last_char in '#$K+A!@*' else '?', []); foot_depth = depth
                # remove the marker character from the paragraph text
                if para and para[-1][0].endswith(foot[0]):
                    t, s = para[-1]; para[-1] = (t[:-1], s)
                continue
            if foot is not None:
                if w in SYMS: foot[1].append(SYMS[w])
                continue
            if w == 'par': end_par()
            elif w == 'pard': par_props = {'bullet': False, 'intbl': False, 'heading': False, 'indent': 0}
            elif w == 'plain': st = St()
            elif w == 'intbl': par_props['intbl'] = True
            elif w == 'li': par_props['indent'] = p or 0
            elif w == 'keepn': par_props['heading'] = True
            elif w == 'cell':
                if para or not cellparas: cellparas.append((para, dict(par_props)))
                para = []; cells.append(cellparas); cellparas = []
            elif w == 'row':
                cur['blocks'].append(('row', cells)); cells = []; cellparas = []; par_props['intbl'] = False
            elif w == 'page':
                if para: end_par()
                topics.append(cur); cur = {'notes': {}, 'blocks': []}
            elif w == 'b': st.b = p != 0
            elif w == 'i': st.i = p != 0
            elif w == 'ul': st.ul = p != 0
            elif w in ('uldb', 'strike'): st.jump = p != 0
            elif w == 'ulnone': st.ul = False; st.jump = False
            elif w == 'v': st.hidden = p != 0
            elif w == 'f': st.mono = p in fonts_mono
            elif w == 'super': st.sup = True
            elif w == 'nosupersub': st.sup = False
            elif w == 'u':
                para.append((chr(p if p >= 0 else p + 65536), St(st))); uc_skip = 1
            elif w in SYMS:
                para.append((SYMS[w], St(st)))
            continue
        # text
        t = tok[1]
        if uc_skip:
            t = t[uc_skip:]; uc_skip = 0
            if not t: continue
        if foot is not None:
            foot[1].append(t); continue
        last_char = t.rstrip()[-1:] if t.strip() else last_char
        para.append((t, St(st)))
    if para: end_par()
    topics.append(cur)
    return [t for t in topics if t['blocks'] or t['notes']]

# ---------------------------------------------------------------- output
def slug(s): return re.sub(r'[^A-Za-z0-9_.-]', '_', s.strip())

class Out:
    def __init__(s, outdir, known):
        s.outdir = outdir; s.known = known; s.images = {}; s.missing = set(); s.badlinks = set()
    def image(s, name):
        base = os.path.splitext(os.path.basename(name.replace('\\', '/')))[0]
        if base.lower() in s.images: return s.images[base.lower()]
        cands = [p for d in ('BMP', '../Res/Res', '../Res') for p in glob.glob(os.path.join(d, '*'))
                 if os.path.splitext(os.path.basename(p))[0].lower() == base.lower() and p.lower().endswith('.bmp')]
        res = None
        if cands:
            try:
                from PIL import Image
                os.makedirs(os.path.join(s.outdir, 'img'), exist_ok=True)
                Image.open(cands[0]).convert('RGB').save(os.path.join(s.outdir, 'img', base + '.png'))
                res = 'img/' + base + '.png'
            except Exception as e:
                s.missing.add(name + ' (' + str(e) + ')')
        else:
            s.missing.add(name)
        s.images[base.lower()] = res
        return res
    def runs(s, runs):
        """runs -> html, resolving jumps (double underline / strike + hidden target)"""
        out = []; i = 0; n = len(runs)
        while i < n:
            t, st = runs[i]
            if st.hidden:
                i += 1; continue
            if st.jump or st.ul:
                # collect the hotspot text and the hidden target after it
                j = i; label = []
                while j < n and (runs[j][1].jump or runs[j][1].ul) and not runs[j][1].hidden:
                    label.append(runs[j]); j += 1
                tgt = ''
                while j < n and runs[j][1].hidden:
                    tgt += runs[j][0]; j += 1
                if tgt:
                    tgt = tgt.strip().lstrip('%*')
                    inner = ''.join(s.fmt(x, y, False) for x, y in label)
                    if tgt.startswith('!'):
                        out.append(inner)                      # macro: no link
                    else:
                        tgt = re.split(r'[@>]', tgt)[0].strip()
                        if slug(tgt) in s.known:
                            out.append('<a href="#%s">%s</a>' % (slug(tgt), inner))
                        else:
                            s.badlinks.add(tgt); out.append(inner)
                    i = j; continue
                out.append(''.join(s.fmt(x, y, True) for x, y in label)); i = j; continue
            out.append(s.fmt(t, st, True)); i += 1
        h = ''.join(out)
        def img(m):
            p = s.image(m.group(2))
            return '<img src="%s" alt="%s">' % (p, html.escape(os.path.basename(m.group(2)))) if p else ''
        return re.sub(r'\{bm([clr])\s+([^}]+?)\s*\}', img, h)
    def fmt(s, t, st, underline):
        h = html.escape(t).replace('\n', '<br>').replace('\t', ' &nbsp; ')
        if not h: return ''
        if st.mono: h = '<code>%s</code>' % h
        if st.b: h = '<b>%s</b>' % h
        if st.i: h = '<i>%s</i>' % h
        if st.sup: h = '<sup>%s</sup>' % h
        if underline and st.ul: h = '<u>%s</u>' % h
        return h

def build(outdir):
    topics = parse(os.path.join('RTF', 'Help.rtf'))
    ids = []
    for t in topics:
        t['ids'] = [slug(x) for x in t['notes'].get('#', []) if x]
        t['title'] = (t['notes'].get('$') or [''])[0]
        ids += t['ids']
    known = set(ids)
    # aliases and numeric context ids
    alias = {}
    for line in open('Atari800Win.ha', encoding='cp1250', errors='replace'):
        m = re.match(r'\s*(\w+)\s*=\s*(\w+)', line)
        if m: alias[m.group(1)] = m.group(2)
    ctx = {}
    maps = open('Atari800Win.hm', encoding='cp1250', errors='replace').read() + '\n' + \
           open('Atari800Win.hpj', encoding='cp1250', errors='replace').read()
    for m in re.finditer(r'^\s*(HID\w+)\s+(0x[0-9A-Fa-f]+)\s*$', maps, re.M):
        name = m.group(1); tgt = name
        for _ in range(5):
            if tgt in known: break
            tgt = alias.get(tgt, tgt)
        if tgt in known: ctx[int(m.group(2), 16)] = tgt
    o = Out(outdir, known)
    body = []
    for t in topics:
        if not t['ids']: continue
        popup = all(i.startswith('HID_POP') or i.startswith('HIDC_') for i in t['ids'])
        sec = ['<section class="%s" id="%s">' % ('topic popup' if popup else 'topic', t['ids'][0])]
        sec += ['<a id="%s"></a>' % i for i in t['ids'][1:]]
        first = True; in_table = False; in_list = False
        def close():
            nonlocal in_table, in_list
            if in_table: sec.append('</table>'); in_table = False
            if in_list: sec.append('</ul>'); in_list = False
        for b in t['blocks']:
            if b[0] == 'row':
                if in_list: sec.append('</ul>'); in_list = False
                if not in_table: sec.append('<table>'); in_table = True
                tds = []
                for cell in b[1]:
                    ps = [o.runs(r) for r, _ in cell]
                    tds.append('<td>%s</td>' % '<br>'.join(p for p in ps if p.strip()))
                sec.append('<tr>%s</tr>' % ''.join(tds))
                continue
            _, runs, props = b
            h = o.runs(runs)
            if not re.sub(r'<[^>]+>|&nbsp;|\s', '', h) and '<img' not in h:
                continue
            if first and not popup:
                close(); sec.append('<h2>%s</h2>' % re.sub(r'</?(b|u|i)>', '', h)); first = False; continue
            first = False
            if props['bullet'] or h.lstrip().startswith('\u2022'):
                if in_table: sec.append('</table>'); in_table = False
                if not in_list: sec.append('<ul>'); in_list = True
                sec.append('<li>%s</li>' % re.sub(r'^\s*\u2022\s*(&nbsp;)?\s*', '', h))
                continue
            close()
            cls = ' class="ind"' if props['indent'] >= 400 else ''
            sec.append('<p%s>%s</p>' % (cls, h))
        close(); sec.append('</section>')
        body.append('\n'.join(sec))
    # contents
    toc = []; level = 0
    for line in open('Atari800Win.cnt', encoding='cp1250', errors='replace'):
        m = re.match(r'(\d+)\s+(.*?)(?:=(\S+))?\s*$', line)
        if not m: continue
        lv, title, tgt = int(m.group(1)), m.group(2), m.group(3)
        while level < lv: toc.append('<ul>'); level += 1
        while level > lv: toc.append('</ul>'); level -= 1
        if tgt and slug(tgt.split('>')[0]) in known:
            toc.append('<li><a href="#%s">%s</a></li>' % (slug(tgt.split('>')[0]), html.escape(title)))
        else:
            toc.append('<li class="book">%s</li>' % html.escape(title))
    while level > 0: toc.append('</ul>'); level -= 1
    toc = '\n'.join(toc).replace('<li class="book">What&#x27;s new</li>\n<ul>',
        '<li class="book">What&#x27;s new</li>\n<ul>\n<li><a href="#WHATS_NEW_42_TJLAZER">In version 4.2 TjLaZer edition</a></li>', 1).split('\n')
    body.insert(0, WHATSNEW)
    ctxjs = ','.join('%d:"%s"' % (k, v) for k, v in sorted(ctx.items()))
    page = TEMPLATE.replace('%TOC%', '\n'.join(toc)).replace('%BODY%', '\n\n'.join(body)).replace('%CTX%', ctxjs)
    os.makedirs(outdir, exist_ok=True)
    open(os.path.join(outdir, 'index.html'), 'w', encoding='utf-8').write(page)
    print('topics', len(body), 'ids', len(known), 'context ids', len(ctx), 'images', sum(1 for v in o.images.values() if v))
    if o.missing: print('missing pictures:', sorted(o.missing))
    if o.badlinks: print('links without a topic:', sorted(o.badlinks)[:20], len(o.badlinks))

WHATSNEW = '''<section class="topic" id="WHATS_NEW_42_TJLAZER">
<h2>What's new in version 4.2 TjLaZer edition (2026)</h2>
<p>This topic was written for the 4.2 TjLaZer edition. The rest of this help is the original text for version 4.1, so where the two disagree, this topic is right.</p>
<p><i><b>Display</b></i></p>
<ul>
<li>Two more window sizes: 1008x720 and 1344x960. Double-click the title bar or click the maximize button to step through the four sizes, or choose one in <b>View/Graphics options</b>.</li>
<li><b>View/Full screen (Alt+Enter)</b> now gives a borderless window that covers the screen. It works on Windows 10 and 11, where the old DirectDraw full screen fails. The picture is enlarged by the biggest whole number that fits and centred.</li>
<li>The stretch modes Normal, Smooth, Scan lines and HiEnd work at every window size and in full screen.</li>
<li>New stretch mode <b>80's TV</b> under <b>View/Stretching</b>: a soft picture with dark scan lines.</li>
<li>The picture stays sharp when Windows display scaling is on.</li>
<li>When a bigger window does not fit where it stands, it is shifted just enough to fit on the screen and not under the taskbar; a smaller size goes back to where you put the window.</li>
</ul>
<p><i><b>Cartridges</b></i></p>
<p>These <code>.car</code> types can be loaded in addition to the table in the cartridge images topic: 50, 51 Turbosoft 64/128 KB; 52 Ultracart 32 KB; 53 Low bank 8 KB; 54, 55, 56 SIC! 128/256/512 KB; 60 Blizzard 32 KB; 61 MegaMax 2 MB; 63 MEGA 4 MB (Street Fighter II); 64 MegaCart 2 MB; 69, 70 aDawliah 32/64 KB; 75 Atarimax 1 MB (new layout); 104 to 111 J(atari)Cart 8 KB to 1 MB; 112 DCart 512 KB. Cartridges with their own disk routine work with the SIO patch switched on.</p>
<p><i><b>Joystick</b></i></p>
<ul>
<li>Unplugging a joystick while the emulator runs no longer shows an error box.</li>
<li>A joystick that is plugged back in is found again within a few seconds.</li>
</ul>
<p><i><b>When the Atari crashes</b></i></p>
<ul>
<li>With <b>Ask what to do</b>, "No" is the default answer.</li>
<li>CONT in the monitor without changing anything stops the emulation instead of asking again.</li>
<li>A cold start, or attaching a cartridge, gets a crashed Atari running again.</li>
</ul>
<p><i><b>Sound, palettes, help</b></i></p>
<ul>
<li>Sound is played through SDL; <code>SDL.dll</code> must be next to the program. The Sound options dialog has fewer settings than this help describes.</li>
<li>Palette options have a new <b>Adjust external palette</b> box, and the Palette folder has two new palettes, OlivierN and OlivierP.</li>
<li>This help is now an HTML page shown in your web browser, because Windows no longer opens the old help format.</li>
</ul>
</section>'''

TEMPLATE = '''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Atari800Win PLus Help</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{margin:0;font:15px/1.5 "Segoe UI",Tahoma,Arial,sans-serif;color:#1b1b1b;background:#fff}
nav{position:fixed;top:0;left:0;bottom:0;width:300px;overflow:auto;background:#f3f3ee;border-right:1px solid #ccc;padding:10px 14px;box-sizing:border-box;font-size:14px}
nav h1{font-size:17px;margin:4px 0 8px}
nav ul{list-style:none;margin:0;padding-left:14px}
nav>ul{padding-left:0}
nav li{margin:2px 0}
nav li.book{font-weight:600;margin-top:8px}
nav input{width:100%;box-sizing:border-box;padding:5px;margin-bottom:8px}
main{margin-left:300px;padding:10px 28px 60vh;max-width:900px}
section.topic{border-bottom:1px solid #ddd;padding:6px 0 14px}
section.popup{background:#fffbe0;border:1px solid #e2d9a0;padding:4px 12px;margin:8px 0}
section:target{background:#eef5ff;outline:6px solid #eef5ff}
h2{font-size:20px;margin:14px 0 8px;color:#123a7a}
p{margin:7px 0}p.ind{margin-left:24px}
table{border-collapse:collapse;margin:8px 0}
td{border:1px solid #c8c8c8;padding:3px 8px;vertical-align:top}
code{font-family:Consolas,"Courier New",monospace;font-size:14px}
img{max-width:100%;vertical-align:middle}
a{color:#0b57d0;text-decoration:none}a:hover{text-decoration:underline}
.note{color:#555;font-size:13px}
@media(max-width:800px){nav{position:static;width:auto;border:0}main{margin:0;padding:10px}}
@media print{nav{display:none}main{margin:0}}
</style></head><body>
<nav><h1>Atari800Win PLus Help</h1>
<input id="q" type="search" placeholder="Filter contents..." aria-label="Filter contents">
%TOC%
<p class="note">Tip: press Ctrl+F to search the whole help.</p>
</nav>
<main>
<p class="note">Atari800Win PLus Help &copy; 2000-2003 Piotr Fusik, Tomasz Szymankowski. This page was converted in 2026 from the original Windows Help file, which Windows 10 and 11 can no longer open. It describes version 4.1; what is new in the 4.2 TjLaZer edition is in README and CHANGELOG_TjLaZer.txt.</p>
%BODY%
</main>
<script>
// "?ctx=NUMBER" is how the emulator asks for the help of one menu item or dialog
var CTX={%CTX%};
(function(){var m=/[?&]ctx=(\\d+)/.exec(location.search);
if(m&&CTX[m[1]]){location.replace(location.pathname+'#'+CTX[m[1]]);}
var q=document.getElementById('q');q.addEventListener('input',function(){var v=q.value.toLowerCase();
document.querySelectorAll('nav li').forEach(function(li){if(li.className=='book')return;
li.style.display=li.textContent.toLowerCase().indexOf(v)>=0?'':'none';});});})();
</script>
</body></html>
'''

if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else 'HTML')
