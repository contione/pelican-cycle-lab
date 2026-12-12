"""Prepare and archive one self-contained experiment. No browser build step."""

import html
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / 'versions.json'
HOME = ROOT / 'index.html'
DRAFT = ROOT / 'draft.html'
TEMPLATE = ROOT / 'templates' / 'experiment.html'
SHANGHAI = timezone(timedelta(hours=8), 'Asia/Shanghai')
SLOTS = re.compile(r'(<!-- EDIT:\w+ -->).*?(<!-- /EDIT -->)|(// EDIT:motion).*?(// /EDIT)', re.S)


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def read(path):
    return path.read_text(encoding='utf-8')


def entry(model, when):
    require(model and model.isprintable(), 'Specify the model label for this experiment.')
    slug = re.sub(r'[^a-z0-9.]+', '-', model.lower()).strip('-.') or 'model'
    key = f'{when:%Y-%m-%d-%H%M}-{slug}'
    return dict(id=key, model=model, date=when.strftime('%Y.%m.%d'),
                testedAt=when.isoformat(timespec='seconds'), path=f'versions/{key}.html')


def options(versions):
    for item in versions:
        selected = ' selected' if item is versions[-1] else ''
        label = f"{item['date']} {item['testedAt'][11:16]} · {item['model']}"
        yield f'          <option{selected} value="{html.escape(item["path"])}">{html.escape(label)}</option>'


def render(versions):
    current = versions[-1]
    fields = dict(ID=current['id'], MODEL=html.escape(current['model']), DATE=current['date'],
                  STAMP=current['testedAt'], TIME=current['testedAt'][11:19],
                  VOL=f'{len(versions):02}', NUMBER=f'{len(versions):03}',
                  OPTIONS='\n'.join(options(versions)))
    return re.sub(r'\{\{([A-Z]+)\}\}', lambda match: fields[match[1]], read(TEMPLATE))


def shell(page):
    return SLOTS.sub(r'\1\2\3\4', page)


def validate(page, versions):
    require(shell(page) == shell(render(versions)),
            'Layout or metadata changed. Edit only the six EDIT regions in draft.html.')
    require('TODO:SVG' not in page and 'TODO:MOTION' not in page,
            'Finish both the SVG and the motion code first.')
    require(re.search(r'<(?:path|circle|rect|ellipse|polygon|line|use)\b',
                      page.split('<!-- EDIT:svg -->')[1].split('<!-- /EDIT -->')[0]),
            'The SVG scene is empty.')
    require('function draw(' in page and 'function layoutScene(' in page,
            'Keep the draw(t) and layoutScene(small) callbacks.')


def new(versions, model):
    require(not DRAFT.exists(), 'draft.html already exists; finish it or move it aside first.')
    current = entry(model.strip(), datetime.now(SHANGHAI))
    require(not (ROOT / current['path']).exists(), 'Same model and minute already archived. Retry next minute.')
    with DRAFT.open('x', encoding='utf-8', newline='\n') as draft:
        draft.write(render(versions + [current]))
    print(f"draft.html | {current['model']} | {current['testedAt']}")


def finish(versions):
    require(DRAFT.is_file(), 'Run new MODEL first.')
    page = read(DRAFT)
    model = re.search(r'<span class="meta-value" id="model">([^<]+)</span>', page)
    stamp = re.search(r'<time class="meta-value" datetime="([^"]+)">', page)
    require(model and stamp, 'Missing draft metadata.')
    when = datetime.fromisoformat(stamp[1])
    require(when.tzinfo == SHANGHAI, 'The timestamp must use +08:00.')
    current = entry(html.unescape(model[1]), when)
    updated = versions + [current]
    validate(page, updated)
    dest = ROOT / current['path']
    require(not dest.exists(), f'Refusing to overwrite {dest.name}.')
    # Stage the two mutable files before creating the write-once archive.
    manifest_tmp = MANIFEST.with_suffix('.json.tmp')
    home_tmp = HOME.with_suffix('.html.tmp')
    try:
        manifest_tmp.write_bytes((json.dumps(updated, ensure_ascii=False, indent=2)+'\n').encode())
        home_tmp.write_bytes(page.encode())
        with dest.open('xb') as archive:
            archive.write(page.encode())
        manifest_tmp.replace(MANIFEST)
        home_tmp.replace(HOME)
    finally:
        manifest_tmp.unlink(missing_ok=True)
        home_tmp.unlink(missing_ok=True)
    DRAFT.unlink()
    print(current['path'])


def main(args):
    versions = json.loads(read(MANIFEST))
    for key in ('id', 'path'):
        require(len(versions) == len({v[key] for v in versions}), f'Duplicate {key}.')
    for item in versions:
        require(item['path'] == f"versions/{item['id']}.html" and (ROOT / item['path']).is_file(),
                f"Bad archive path: {item['path']}")
        stamp = datetime.fromisoformat(item['testedAt'])
        require(stamp.tzinfo == SHANGHAI and stamp.strftime('%Y.%m.%d') == item['date'],
                f"Bad date: {item['id']}")
    if len(args) == 2 and args[0] == 'new':
        new(versions, args[1])
    elif args == ['finish']:
        finish(versions)
    elif args == ['check']:
        require(HOME.read_bytes() == (ROOT / versions[-1]['path']).read_bytes(),
                'index.html is not the latest archive.')
        validate(read(HOME), versions)
        print(f"OK: {len(versions)} entries | {versions[-1]['id']}")
    else:
        raise SystemExit('Usage: python tools/experiment.py new "MODEL" | finish | check')


if __name__ == '__main__':
    main(sys.argv[1:])
