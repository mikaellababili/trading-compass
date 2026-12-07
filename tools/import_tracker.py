"""Turn raw/recruiting-tracker.xlsx into my-data.json for Trading Compass.

Run:  python3 -I /Users/MikaellaBabili1/ai-workshop/projects/trading-compass/tools/import_tracker.py
Then click "Reload from my spreadsheet" in the app.
"""
import datetime as dt
import json
import re
import sys
from pathlib import Path

import openpyxl

ROOT = Path('/Users/MikaellaBabili1/ai-workshop')
SOURCE = ROOT / 'raw' / 'recruiting-tracker.xlsx'
OUT = ROOT / 'projects' / 'trading-compass' / 'my-data.json'


def text(v):
    if v is None:
        return ''
    if isinstance(v, (dt.datetime, dt.date)):
        return v.strftime('%Y-%m-%d')
    return str(v).strip()


def iso(v):
    """Best-effort date: datetime, '10 Sep 2026' or 'late Sep 2026'. Unclear dates become ''."""
    if isinstance(v, (dt.datetime, dt.date)):
        return v.strftime('%Y-%m-%d')
    s = text(v)
    if not s or '?' in s:
        return ''
    m = re.fullmatch(r'(\d{1,2}) (\w{3}) (\d{4})', s)
    if m:
        return dt.datetime.strptime(s, '%d %b %Y').strftime('%Y-%m-%d')
    m = re.fullmatch(r'(early|mid|late) (\w{3}) (\d{4})', s, re.I)
    if m:
        day = {'early': 5, 'mid': 15, 'late': 25}[m.group(1).lower()]
        return dt.datetime.strptime(f'{day} {m.group(2)} {m.group(3)}', '%d %b %Y').strftime('%Y-%m-%d')
    return ''


def rows(ws, header_first_cell):
    """Yield dicts for each data row under the header row. Section titles are kept in '_section'; the legend is skipped."""
    header = None
    section = ''
    for r in ws.iter_rows(values_only=True):
        if header is None:
            if text(r[0]) == header_first_cell:
                header = [text(c) for c in r]
            continue
        filled = [c for c in r if c is not None]
        if len(filled) == 1 and not text(r[0]).lower().startswith(('legend', 'priority:')):
            section = text(r[0])
            continue
        if len(filled) < 3:
            continue
        d = dict(zip(header, r))
        d['_section'] = section
        yield d


def clean(v):
    s = text(v)
    return '' if s in ('—', '-', '?') else s


# ---------- Applications ----------
def role_type(t):
    t = t.lower()
    if 'summer' in t:
        return 'Summer'
    if 'off-cycle' in t:
        return 'Off-cycle'
    if 'full' in t:
        return 'Full-time'
    return 'Not sure'


def app_status(s, notes=''):
    """Steps: To apply, Applied, HireVue / online test, Final round, Offer, Rejected, Withdrawn."""
    s, notes = s.lower(), notes.lower()
    if 'reject' in s or 'inactive' in s:
        return 'Rejected'
    if 'withdr' in s:
        return 'Withdrawn'
    if 'offer' in s:
        return 'Offer'
    if 'to apply' in s:
        return 'To apply'
    if 'final' in s or 'superday' in s or 'assessment centre' in s:
        return 'Final round'
    if 'hirevue' in s or 'online test' in s:
        return 'HireVue / online test'
    if 'interview' in s:
        # A portal "Preliminary Conversation" is only screening, not news yet
        return 'Applied' if 'preliminary conversation' in notes else 'Final round'
    # Notes mention a HireVue invite, so that step has started
    if 'hirevue' in notes:
        return 'HireVue / online test'
    return 'Applied'


def applications(wb, firm_cards):
    """The firm category comes from the matching firm card, so both tabs always agree."""
    category = {firm_key(f['name']): f['category'] for f in firm_cards}
    out = []
    for r in rows(wb['Applications'], 'Company'):
        notes = text(r.get('Deadline / Notes'))
        if text(r.get('Length')):
            notes = f"Length: {text(r.get('Length'))}. {notes}"
        if text(r.get('Cover Letter')):
            notes += f"\nCover letter: {text(r.get('Cover Letter'))}"
        link = text(r.get('Application Link'))
        out.append({
            'firm': text(r['Company']),
            'type': category.get(firm_key(text(r['Company'])), 'Other'),
            'role': text(r.get('Program / Role Title')),
            'roleType': role_type(text(r.get('Type'))),
            'location': text(r.get('City')),
            'deadline': '',
            'status': app_status(text(r.get('Status')), notes),
            'link': link if link.startswith('http') else '',
            'nextAction': text(r.get('Next Action')),
            'notes': (notes + (f"\nWhere: {link}" if link and not link.startswith('http') else '')).strip(),
        })
    return out


# ---------- People ----------
def seniority(role, firm):
    r = f'{role} {firm}'.lower()
    if 'headhunter' in r or 'recruiter' in r:
        return 'Recruiter'
    if 'professor' in r:
        return 'Connector'
    if re.search(r'\bmd\b|head|co-founder|ceo|executive director|partner', r):
        return 'Desk head / MD'
    if re.search(r'senior|\bvp\b|lead|director', r):
        return 'Senior'
    if 'intern' in r:
        return 'Recent intern'
    if re.search(r'trad|sales|structur', r):
        return 'Front office'
    if re.search(r'junior|analyst|mim\d', r):
        return 'Junior / analyst'
    return 'Other'


def stage(status, last):
    s = status.lower()
    if 'intro offered' in s:
        return 'Intro offered'
    if 'call done' in s:
        return 'Chat done'
    if 'not contacted' in s:
        return 'Met in person' if last else 'To contact'
    return 'To contact'


def tags(p):
    """Only tags the sheet states clearly. Greek or Swiss links are left for Mikaella to tick."""
    blob = ' '.join(text(p.get(k)) for k in ('Firm', 'Role / Desk', 'How we met')).lower()
    t = []
    if re.search(r'\bmim\d*\b', blob):
        t.append('INSEAD MIM')
    elif re.search(r'\bmba\b', blob):
        t.append('INSEAD MBA')
    elif 'insead' in blob and 'insead?' not in blob and 'professor' not in blob:
        t.append('INSEAD (other)')
    if 'greek' in text(p.get('My verdict')).lower():
        t.append('Greek')
    if 'family' in blob or 'uncle' in blob or 'via alex' in blob:
        t.append('Family / warm intro')
    return t


def people(wb):
    out = []
    for r in rows(wb['Network'], 'Name'):
        last = iso(r.get('Last contact'))
        out.append({
            'name': text(r['Name']),
            'firm': text(r.get('Firm')),
            'role': text(r.get('Role / Desk')),
            'seniority': seniority(text(r.get('Role / Desk')), text(r.get('Firm'))),
            'tags': tags(r),
            'city': text(r.get('City')),
            'track': text(r.get('Track')),
            'stage': stage(text(r.get('Status')), last),
            'lastContact': last,
            'source': text(r.get('How we met')),
            'insight': '' if text(r.get('What they said / key insight')) in ('', '—') else text(r.get('What they said / key insight')),
            'verdict': '' if text(r.get('My verdict')) in ('', '?') else text(r.get('My verdict')),
            'myNextStep': text(r.get('Next step')),
            'followUp': iso(r.get('Follow-up by')),
            'myPriority': text(r.get('Priority')),
            'notes': f"Status in spreadsheet: {text(r.get('Status'))}. Last contact: {text(r.get('Last contact')) or 'none'}.",
        })
    # Mikaella's own answers on how she knows each person win over the guesses above
    extra_path = Path(__file__).with_name('people-extra.json')
    extra = json.loads(extra_path.read_text()) if extra_path.exists() else {}
    kept = []
    for person in out:
        e = extra.get(person['name'], {})
        if e.get('drop'):
            continue
        if e:
            person['sheetName'] = person['name']  # lets the app find the old saved copy after a rename
            person['name'] = e.get('name', person['name'])
            person['role'] = e.get('role', person['role'])
            person['connection'] = e.get('connection', '')
            person['tags'] = e.get('tags', person['tags'])
            person['stage'] = e.get('stage', person['stage'])
        kept.append(person)
    return kept


def dropped_people():
    path = Path(__file__).with_name('people-extra.json')
    extra = json.loads(path.read_text()) if path.exists() else {}
    return [name for name, e in extra.items() if isinstance(e, dict) and e.get('drop')]


# ---------- Firms ----------
# Spreadsheet category -> one of the 11 app categories
CATEGORY = {
    'bulge bracket': 'Bulge bracket', 'prop trading': 'Prop trading and market makers', 'prop': 'Prop trading and market makers',
    'private bank': 'Other banks', 'investment bank': 'Other banks', 'commodities': 'Commodity trading houses',
    'crypto': 'Crypto / Web3', 'prediction mkts': 'Prediction markets', 'fintech': 'Fintech and investing platforms',
    'prop (retail)': 'Funded prop', 'broker': 'Fintech and investing platforms',
}

# Size by firm key (first word of the name). Claude's estimates: Mikaella corrects them in the app.
SIZE = {
    **dict.fromkeys(['goldman', 'jp', 'barclays', 'deutsche', 'citigroup', 'bnp', 'morgan', 'ubs', 'bank of america', 'nomura', 'hsbc'], 'Global'),
    **dict.fromkeys(['optiver', 'jane', 'imc', 'trafigura', 'vitol', 'glencore', 'mercuria', 'cargill', 'louis',
                     'totalenergies', 'binance', 'kraken', 'bloomberg', 'ares'], 'Global'),
    **dict.fromkeys(['akuna', 'tower', 'pictet', 'julius', 'mesirow', 'ecom', 'sucden', 'moeve', 'edf', 'cmc',
                     'kalshi', 'polymarket', 'bitpanda', 'trade republic', 'eurobank'], 'Mid-size'),
    **dict.fromkeys(['eqvilent', 'volcaf', 'sucafina', 'touton', 'the 5ers', 'ic', 'city traders imperium', 'verichain', 'open', 'wincent', 'trade tech solutions'], 'Boutique'),
}

# Firms you know people at, or applied to, that have no card in the spreadsheet yet
EXTRA_FIRMS = [
    ('HSBC', 'Other banks', ''), ('Mesirow', 'Other banks', 'Chicago firm: asset management plus a fixed income trading arm'),
    ('Julius Baer', 'Other banks', 'Swiss private bank'), ('Eurobank', 'Other banks', 'Greek bank'),
    ('Tower Research Capital', 'Prop trading and market makers', 'Systematic and high-frequency prop trading'),
    ('Ares', 'Asset managers', 'Alternative asset manager (private credit)'),
    ('Bitpanda', 'Crypto / Web3', 'Applied 7 Nov 2026. Details to add.'),
    ('Bloomberg', 'Fintech and investing platforms', 'Applied 7 Nov 2026. Details to add.'),
    ('Kraken', 'Crypto / Web3', 'Want to apply'), ('Trade Republic', 'Fintech and investing platforms', 'Want to apply'),
]

# Applications sent on 7 Nov 2026 that are not in the spreadsheet yet. Skipped once the spreadsheet has them.
EXTRA_APPS = [
    ('Bitpanda', 'Applied'), ('Bloomberg', 'Applied'), ('AEJ Consulting', 'Applied'),
    ('Kraken', 'To apply'), ('Trade Republic', 'To apply'), ('Binance', 'To apply'),
]


# First words too common to identify a firm on their own (Trade Republic is not Trade Tech Solutions)
GENERIC = {'trade', 'the', 'bank', 'city', 'open', 'global', 'capital', 'first'}


def firm_key(name):
    words = re.sub(r'\(.*?\)|[^a-z0-9 ]', '', name.lower()).split()
    if not words:
        return ''
    return ' '.join(words) if words[0] in GENERIC else words[0]


def firms(wb):
    out, seen = [], {}

    def add(f):
        k = firm_key(f['name'])
        if k in seen:  # same firm on two tabs: keep one card, add the extra notes
            old = seen[k]
            for field in ('relevance', 'contacts', 'focus'):
                if f[field] and f[field] not in old[field]:
                    old[field] = (old[field] + ' | ' + f[field]).strip(' |')
            return
        seen[k] = f
        out.append(f)

    for r in rows(wb['Target Companies - BB & Prop'], 'Company'):
        add({'name': text(r['Company']), 'category': CATEGORY.get(text(r.get('Category')).lower(), 'Other'),
             'cities': clean(r.get('Cities in Play')), 'focus': clean(r.get('Desk Focus / Notes')),
             'status': clean(r.get('Status')), 'action': clean(r.get('Action Needed')), 'relevance': '', 'contacts': ''})
    for r in rows(wb['Target Companies - Commodities'], 'Company'):
        focus = ' — '.join(x for x in (clean(r.get('Commodity Focus')), clean(r.get('Programme Found'))) if x)
        add({'name': text(r['Company']), 'category': 'Commodity trading houses', 'cities': clean(r.get('HQ / Trading Hub')),
             'focus': focus, 'status': clean(r.get('Status')), 'action': clean(r.get('Action Needed')), 'relevance': '', 'contacts': ''})
    for r in rows(wb['Expo Firms'], 'Company'):
        if 'not pursuing' in r['_section'].lower() or clean(r.get('Verdict')).lower() == 'skip':
            continue
        add({'name': text(r['Company']), 'category': CATEGORY.get(text(r.get('Category')).lower(), 'Other'),
             'cities': clean(r.get('Where')), 'focus': clean(r.get('What it actually is')),
             'status': clean(r.get('Verdict')), 'action': '', 'relevance': clean(r.get('Relevance to me')),
             'contacts': clean(r.get('Contact'))})
    for name, cat, focus in EXTRA_FIRMS:
        add({'name': name, 'category': cat, 'cities': '', 'focus': focus, 'status': '', 'action': '', 'relevance': '', 'contacts': ''})
    for f in out:
        f['size'] = SIZE.get(firm_key(f['name']), '')
    return out


def extra_apps(apps, firm_cards):
    have = {firm_key(a['firm']) for a in apps}
    category = {firm_key(f['name']): f['category'] for f in firm_cards}
    return [{'firm': firm, 'type': category.get(firm_key(firm), 'Other'), 'role': 'Details to add', 'roleType': 'Not sure',
             'location': '', 'deadline': '', 'status': status, 'link': '', 'nextAction': 'Add the role details',
             'notes': 'Added from what you told Claude on 7 Nov 2026.'}
            for firm, status in EXTRA_APPS if firm_key(firm) not in have]


def deadlines(wb):
    out = []
    for r in rows(wb['Deadlines'], 'Firm / type'):
        out.append({'section': 'How it works' if 'how it works' in r['_section'].lower() else 'Live and recent postings',
                    'firm': text(r['Firm / type']), 'programme': clean(r.get('Programme')),
                    'start': clean(r.get('Start / length')), 'how': clean(r.get('Deadline / how it works')),
                    'fits': clean(r.get('Fits my window?')), 'action': clean(r.get('Action')),
                    'source': clean(r.get('Source / checked'))})
    return out


def events(wb):
    out = []
    for r in rows(wb['Events'], 'Event'):
        out.append({'name': text(r['Event']), 'date': iso(r.get('Date')), 'where': clean(r.get('Where')),
                    'status': clean(r.get('Status')), 'met': clean(r.get('Who I met')),
                    'takeaways': clean(r.get('Key takeaways')), 'followUps': clean(r.get('Follow-ups (see Network)'))})
    return out


def actions(wb):
    out = []
    for r in rows(wb['Next Actions'], '#'):
        sec = r['_section']
        sec = sec[:1].upper() + sec[1:].lower() if sec else 'Other'
        sec = re.sub(r'\((.*?)\)', lambda m: '(' + m.group(1).title().replace('By ', 'by ') + ')', sec)
        status = clean(r.get('Status'))
        out.append({'action': text(r.get('Action')), 'who': clean(r.get('Who / what')), 'why': clean(r.get('Why now')),
                    'due': iso(r.get('Due')), 'status': status, 'done': status.lower() == 'done',
                    'priority': clean(r.get('Priority')), 'section': sec})
    return out


def chats():
    path = Path(__file__).with_name('coffee-chats.json')
    return json.loads(path.read_text()) if path.exists() else []


def main():
    if not SOURCE.exists():
        sys.exit(f'Cannot find {SOURCE}')
    wb = openpyxl.load_workbook(SOURCE, data_only=True, read_only=True)
    firm_cards = firms(wb)
    apps = applications(wb, firm_cards)
    apps += extra_apps(apps, firm_cards)
    data = {'importedAt': dt.date.today().isoformat(), 'apps': apps, 'people': people(wb),
            'firms': firm_cards, 'deadlines': deadlines(wb), 'events': events(wb), 'actions': actions(wb), 'chats': chats(), 'dropped': dropped_people()}
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1))
    print('Wrote ' + ', '.join(f'{len(v)} {k}' for k, v in data.items() if isinstance(v, list)) + f' to {OUT}')


main()
