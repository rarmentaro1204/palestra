# Etichette per "Scegli cosa mangi" (dic 2026): per ogni ricetta di pranzo/cena e per persona
# - pr: basi proteiche presenti (pollo, manzo, pesce, uova, legumi, tofu, formaggio)
# - c: carboidrato principale (pasta, riso, pane, cereali, patate) o None, con grammi (cg) e riga (ci)
# - m: kcal, proteine, carboidrati, grassi per porzione (calcolati qui se la ricetta non li ha già)
# Lo usa build.py: le ricette in ric.json non vengono modificate.
import re
from ricette_cb import N

SLOTS = {'praPasta', 'praRiso', 'praUova', 'praL', 'praRagu', 'praFPasta', 'praFRiso', 'cbPasta', 'cbRiso', 'cbLeg', 'cbTofu',
         'cenPol', 'cenPolp', 'cenCar', 'cenTofu', 'cenUova', 'cenSal', 'cenFPass', 'cbVel'}

# (regex sul nome dell'ingrediente, kcal, P, C, G per 100 g) — il primo che corrisponde vince
NUT = [
    (r'^verdura|verdure|insalata|zucchine|spinaci|broccoli|funghi|peperon|melanzan|pomodorini|rucola|radicchio|finocchi|fagiolini|cime di rapa|carot|sedano|cipoll|porr|verza|zucca|cavolo', 25, 1.5, 4, .3),
    (r'passata|pelati|pomodor', 22, 1.3, 3.8, .2),
    (r'brodo', 5, .3, .5, .2),
    (r'patat', 85, 2.1, 18, .1),
    (r'pane da burger', 260, 9, 47, 4),
    (r'pane|fette biscottate', 260, 9, 48, 3),
    (r'pangrattato e (parmigiano|prezzemolo)|parmigiano e pangrattato', 385, 20, 40, 15),
    (r'pangrattato|farina|amido', 360, 10, 75, 1.5),
    (r'riso', 345, 7.5, 78, .8),
    (r'pasta|orecchiette', 345, 12, 70, 2),
    (r'farro|orzo|cous|quinoa|miglio', 340, 13, 68, 2.5),
    (r'castagne', 130, 2, 27, 1.5),
    (r'macinato.*manzo|manzo|bistecca|tagliata|fettine di manzo', 150, 21, 0, 7),
    (r'macinato|pollo|tacchino|fesa', 110, 23, 0, 1.5),
    (r'prosciutto', 160, 27, 0, 5.5),
    (r'salmone', 185, 20, 0, 12),
    (r'merluzzo|orata|pesce', 80, 17.5, 0, .8),
    (r'albumi', 48, 11, .7, .2),
    (r'uov', 140, 12.5, .5, 10),
    (r'mozzarella light|feta', 165, 20, 1, 9),
    (r'mozzarella', 250, 18, 1, 19),
    (r'parmigiano|grana', 390, 33, 0, 28),
    (r'yogurt', 45, 4.3, 5, .2),
    (r'latte scremato', 35, 3.4, 5, .2),
    (r'latte di cocco', 80, 1, 3, 7),
    (r'lenticchie rosse', 345, 24, 50, 2),
    (r'secch|mix di legumi', 330, 22, 50, 2),
    (r'lenticchie|ceci|fagioli', 105, 7, 16, 1),
    (r'piselli', 70, 5.5, 9.5, .4),
    (r'tofu', 130, 13, 2, 8),
    (r'olio', 899, 0, 0, 99.9),
    (r'mandorle|sesamo|noci|pinoli', 600, 20, 8, 52),
    (r'olive', 145, 1, 3, 15),
    (r'salsa di soia', 60, 8, 6, 0),
    (r'mela|arancia', 50, .5, 12, .2),
    (r'miele', 304, .3, 82, 0),
]
PROT = [('pesce', r'salmone|merluzzo|orata|tonno|pesce'), ('manzo', r'manzo|bistecca|tagliata'),
        ('pollo', r'pollo|tacchino|fesa|macinato(?!.*manzo)'), ('uova', r'uov|albumi|frittat'),
        ('legumi', r'lenticchie|ceci|fagioli|legumi|edamame'), ('tofu', r'tofu|tempeh|granulare di soia'),
        ('formaggio', r'mozzarella|feta|ricotta')]
CARB = [('pasta', r'^pasta|orecchiette|noodles|spaghetti'), ('riso', r'^riso'), ('pane', r'^pane(?! ?grattato)|piadina'),
        ('cereali', r'^farro|^orzo|^cous|^quinoa|^miglio|castagne'), ('patate', r'^patat')]


def grams(q, who, name):
    q = str(q)
    m = re.search(r'R:\s*(\S+)\s*F:\s*(\S+)', q)
    if m:
        q = m.group(1) if who == 'R' else m.group(2)
        if q == '0':
            return 0
    m = re.match(r'^(\d+)\s?(?:g|ml)\+(\d+)\s?(?:g|ml)$', q)
    if m:
        return int(m.group(1) if who == 'R' else m.group(2))
    m = re.search(r'\((\d+)\s?g\)', q) or re.match(r'^(\d+(?:[.,]\d+)?)\s?(?:g|ml)\b', q)
    if m:
        return float(m.group(1).replace(',', '.'))
    if re.search(r'uov', name, re.I):
        m = re.match(r'^(\d+)$', q)
        if m:
            return 50 * int(m.group(1))
    if re.search(r'cucchiai', q) and re.search(r'farina|amido', name, re.I):
        return 10
    return 0  # q.b., spezie, limone, "un goccio"


def nut(name):
    if name in N:
        return N[name]
    n = name.lower()
    for rx, *v in NUT:
        if re.search(rx, n):
            return v
    return (0, 0, 0, 0)


def tag(r, who):
    t = [0.0] * 4
    pr, carb = {}, None
    for i, (name, q) in enumerate(r['ing']):
        g = grams(q, who, name)
        if not g:
            continue
        v = nut(name)
        for k in range(4):
            t[k] += v[k] * g / 100
        low = name.lower()
        for p, rx in PROT:
            if re.search(rx, low):
                pr[p] = pr.get(p, 0) + v[1] * g / 100
                break
        for c, rx in CARB:
            if re.search(rx, low) and g >= 30 and (carb is None or g > carb[1]):
                carb = (c, g, i)
    # base proteica = quella che pesa davvero (>= 35% delle proteine) o che è nel nome della ricetta;
    # il formaggio conta solo se non c'è nient'altro (uova e mozzarella sono un piatto di uova)
    tot = sum(pr.values()) or 1
    nm = r['n'].lower()
    main = {p for p, v in pr.items() if v >= 5 and v / tot >= 0.35}
    main |= {p for p, rx in PROT if p in pr and re.search(rx, nm)}
    if main - {'formaggio'}:
        main.discard('formaggio')
    out = {'pr': sorted(main), 'c': carb[0] if carb else None}
    if carb:
        out['cg'], out['ci'] = carb[1], carb[2]
    if not out['pr']:
        return None
    return out, [round(t[0]), round(t[1]), round(t[2]), round(t[3])]


def enrich(R):
    for r in R:
        if r['slot'] not in SLOTS:
            continue
        T = {}
        for who in 'RF':
            if who not in r['p']:
                continue
            x = tag(r, who)
            if not x:
                continue
            T[who] = x[0]
            T[who]['m'] = r['m'][who] if who in r.get('m', {}) else x[1]
            if who == 'R':
                T[who]['pr'] = [p for p in T[who]['pr'] if p != 'pesce']  # Berto non mangia pesce
        # la ricetta pensata per uno solo va bene anche all'altro: stesse dosi di partenza, poi l'app le adatta alle sue kcal
        for who, other in (('R', 'F'), ('F', 'R')):
            if who not in T and other in T:
                x = dict(T[other], via=other)
                if who == 'R':
                    x['pr'] = [p for p in x['pr'] if p != 'pesce']  # Berto non mangia pesce
                if x['pr']:
                    T[who] = x
        if T:
            r['t'] = T
    return R


if __name__ == '__main__':
    import json, collections
    R = enrich(json.load(open('ric.json', encoding='utf-8')))
    for who in 'RF':
        c = collections.Counter()
        for r in R:
            x = r.get('t', {}).get(who)
            if x:
                for p in x['pr']:
                    c[(p, x['c'])] += 1
        print(who, sorted(c.items(), key=str))
    for r in R:
        if r.get('t'):
            print(r['id'], r['n'][:40], {w: (r['t'][w]['pr'], r['t'][w]['c'], r['t'][w]['m']) for w in r['t']})
