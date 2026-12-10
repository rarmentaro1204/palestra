# Ricette da cucinabotanica.com (dic 2026): idea e link all'originale, dosi rifatte sul piano di Berto e Pesca,
# passaggi scritti da noi. Dove servono proteine abbiamo aggiunto tofu, tempeh, soia o legumi.
# Macro calcolati qui sotto, per persona: m = {'R': [kcal, proteine, carboidrati, grassi], 'F': [...]}
import re

# per 100 g/ml: kcal, proteine, carboidrati, grassi
N = {
 'Pasta integrale': (335, 13.4, 66, 2.5), 'Pasta di semola': (353, 10.9, 79, 1.4), 'Orecchiette': (353, 11, 78, 1.4),
 'Riso Carnaroli': (332, 6.7, 80, .4), 'Riso integrale': (337, 7.5, 77, 1.9), 'Riso basmati': (350, 8, 78, .6),
 'Farro': (335, 15, 67, 2.5), 'Quinoa': (368, 14, 64, 6), 'Cous cous': (356, 12.8, 72, 1.9), 'Miglio': (360, 11, 70, 4),
 'Noodles di riso': (360, 6, 82, 1), 'Granulare di soia (secco)': (340, 50, 25, 1), 'Tofu naturale': (130, 13, 2, 8),
 'Tempeh': (190, 19, 8, 10), 'Edamame sgranati': (120, 11, 9, 5), 'Lenticchie in scatola': (100, 7.5, 16, .5),
 'Ceci in scatola': (120, 7, 16, 2.5), 'Fagioli cannellini in scatola': (91, 6, 13.5, .5), 'Fagioli rossi in scatola': (91, 6, 13.5, .5),
 'Fagioli neri in scatola': (91, 6, 13.5, .5), 'Piselli surgelati': (70, 5.5, 9.5, .4), 'Parmigiano': (390, 33, 0, 28),
 'Lievito alimentare': (350, 45, 20, 5), 'Olio EVO': (899, 0, 0, 99.9), 'Olio di sesamo': (899, 0, 0, 99.9),
 'Tahina': (600, 22, 12, 52), 'Burro di arachidi': (600, 25, 15, 50), 'Arachidi': (600, 26, 12, 50), 'Noci': (654, 15, 7, 65),
 'Mandorle': (600, 22, 5, 55), 'Pinoli': (670, 14, 13, 68), 'Anacardi': (570, 18, 27, 44), 'Semi di zucca': (560, 30, 11, 49),
 'Zucchine': (11, 1.3, 1.4, .1), 'Spinaci': (31, 3.4, 2.9, .7), 'Carote': (35, 1.1, 7.6, .2), 'Broccoli': (27, 3, 3.1, .4),
 'Funghi': (20, 3.7, .8, .2), 'Peperoni': (22, .9, 4.2, .3), 'Melanzane': (18, 1.1, 2.6, .4), 'Pomodorini': (17, 1, 2.8, .2),
 'Passata di pomodoro': (22, 1.3, 3.6, .2), 'Zucca': (25, 1, 4, .1), 'Patate': (85, 2.1, 18, .1), 'Patate dolci': (86, 1.6, 20, .1),
 'Cime di rapa': (22, 2.9, 2, .3), 'Porri': (35, 2, 5, .1), 'Cipolla': (27, 1, 5.7, .1), 'Finocchi': (9, 1.2, 1, 0),
 'Fagiolini': (18, 2.1, 2.4, .1), 'Rucola': (28, 2.6, 3.9, .3), 'Radicchio': (19, 1.6, 1.6, .1), 'Cavolo nero': (35, 3, 4, .7),
 'Cetrioli': (14, .7, 1.8, .5), 'Salsa di soia': (60, 8, 6, 0), 'Latte di cocco light': (80, 1, 3, 7), 'Bevanda di soia': (39, 3, 2.5, 1.8),
 'Yogurt di soia': (50, 4, 2.5, 2.2), 'Pangrattato': (380, 11, 72, 4), 'Uvetta': (300, 2, 72, .5), 'Avocado': (160, 2, 1.8, 14.7),
 'Cioccolato fondente 70%': (580, 9, 34, 43), 'Cacao amaro': (355, 20, 11.5, 25.6), "Sciroppo d'acero": (260, 0, 67, 0),
 'Biscotti secchi': (430, 7, 74, 12), 'Pomodori secchi': (215, 5, 40, 3), 'Castagne lessate': (130, 2, 27, 1.5),
 'Datteri': (280, 2.5, 65, .4), 'Pane integrale': (240, 8.5, 45, 2), 'Pasta sfoglia': (450, 7, 40, 29), 'Mele': (52, .3, 13.7, .2), 'Pere': (50, .3, 12, .1), 'Banana': (89, 1.1, 22.8, .3),
 'Farina integrale': (340, 13, 64, 2.5), "Fiocchi d'avena": (370, 13, 60, 7), 'Frutti di bosco': (45, 1, 10, .3),
 'Semi di chia': (486, 17, 8, 31), 'Olio di semi': (899, 0, 0, 99.9), 'Caffè': (2, .1, 0, 0),
}


def q(r, f=None, u='g'):
    if f is None or f == r:
        return '%s %s' % (r, u)
    return 'R:%s F:%s' % tuple('%s%s' % (x, u) if x else '0' for x in (r, f))


def macros(ing, who):
    t = [0.0] * 4
    for name, qs in ing:
        m = re.match(r'R:(\S+) F:(\S+)$', qs)
        v = (m.group(1) if who == 'R' else m.group(2)) if m else qs
        n = re.match(r'(\d+)\s?(g|ml)?$', v)
        if not n or v == '0':
            continue  # q.b. e aromi
        for k in range(4):
            t[k] += N[name][k] * int(n.group(1)) / 100  # KeyError = alimento mancante
    return [round(t[0]), round(t[1]), round(t[2]), round(t[3])]


def build(R):
    def add(g, e, n, mins, ing, steps, slug, note=''):
        R.append({'id': '%s%02d' % (g, sum(1 for x in R if x['slot'] == g) + 1), 'slot': g, 'p': 'R' if g == 'cbTofu' else 'F' if g == 'cbVel' else 'RF',
                  'we': g == 'cbDol', 'e': e, 'n': n, 'min': mins, 'ing': ing, 'steps': steps, 'note': note,
                  'src': 'https://www.cucinabotanica.com/ricette/%s/' % slug, 'srcN': 'Cucina Botanica', 'cb': 1,
                  'm': {w: macros(ing, w) for w in 'RF'}})
    OL = ['Olio EVO', q(5, u='ml')]
    PI = ['Pasta integrale', q(70, 60)]
    GS = ['Granulare di soia (secco)', q(35, 15)]
    TF = ['Tofu naturale', q(180, 80)]
    PAR = ['Parmigiano', q(10)]

    # ---------- PASTA (martedì a pranzo, tutti e due) ----------
    add('cbPasta', '🍝', 'Pasta al ragù di lenticchie e soia', 30, [PI, ['Lenticchie in scatola', q(80, 60)], ['Granulare di soia (secco)', q(25, 10)], ['Passata di pomodoro', q(150, 120)], ['Carote', q(60, 50)], OL],
        ['Reidrata la soia 10 minuti in acqua calda salata e strizzala.', 'Rosola la carota tritata con l’olio, aggiungi soia, lenticchie e passata: 15 minuti.', 'Cuoci la pasta e saltala nel ragù.'], 'pasta-al-rag%c3%b9-di-lenticchie')
    add('cbPasta', '🟢', 'Pasta al pesto di piselli e mandorle con tofu', 25, [PI, TF, ['Piselli surgelati', q(100)], ['Mandorle', q(5)], OL, ['Basilico e aglio', 'q.b.']],
        ['Lessa i piselli 5 minuti e frullane due terzi con mandorle, basilico, olio e un po’ d’acqua.', 'Rosola il tofu a dadini finché è dorato.', 'Condisci la pasta con il pesto, i piselli interi e il tofu.'], 'pasta-al-pesto-di-piselli-e-mandorle')
    add('cbPasta', '🥦', 'Pasta al pesto di broccoli e noci con tofu', 25, [PI, TF, ['Broccoli', q(200)], ['Noci', q(8, 5)], OL, ['Aglio e pepe', 'q.b.']],
        ['Cuoci i broccoli nell’acqua della pasta.', 'Frullali con noci, olio, aglio e un mestolo d’acqua.', 'Salta il tofu sbriciolato e unisci tutto alla pasta.'], 'pasta-al-pesto-di-broccoli-e-noci')
    add('cbPasta', '🍄', 'Pasta ai funghi e noci con tofu', 25, [PI, TF, ['Funghi', q(200)], ['Noci', q(8, 5)], OL, ['Aglio e prezzemolo', 'q.b.']],
        ['Trifola i funghi con aglio e olio.', 'Aggiungi il tofu a cubetti e rosola 5 minuti.', 'Salta la pasta con noci tritate e prezzemolo.'], 'pasta-ai-funghi-e-noci-ricetta-vegana')
    add('cbPasta', '🌿', 'Orecchiette alle cime di rapa con soia', 30, [['Orecchiette', q(70, 60)], GS, ['Cime di rapa', q(200)], ['Pangrattato', q(10)], ['Olio EVO', q(8, 5, 'ml')], ['Aglio e peperoncino', 'q.b.']],
        ['Reidrata la soia e rosolala con aglio e peperoncino.', 'Lessa cime di rapa e orecchiette nella stessa pentola.', 'Salta tutto e finisci con il pangrattato tostato.'], 'orecchiette-con-le-cime-di-rapa')
    add('cbPasta', '🍅', 'Pasta ai pomodorini, melanzane e ceci', 30, [PI, ['Ceci in scatola', q(100, 80)], GS, ['Melanzane', q(150)], ['Pomodorini', q(150)], OL],
        ['Cuoci le melanzane a cubi in padella con poca acqua.', 'Aggiungi pomodorini, ceci e soia reidratata.', 'Frulla un terzo del condimento per fare crema e condisci la pasta.'], 'pasta-con-crema-di-melanzane-pomodorini-al-forno-e-ceci')
    add('cbPasta', '🥒', 'Pasta al pesto di zucchine e porri con tofu', 25, [PI, TF, ['Zucchine', q(200)], ['Porri', q(60)], ['Pinoli', q(8, 5)], OL],
        ['Stufa zucchine e porro con poca acqua.', 'Frulla metà con pinoli e olio.', 'Rosola il tofu e unisci pasta, crema e verdure.'], 'pasta-al-pesto-di-zucchine-porri-e-pinoli')
    add('cbPasta', '🌱', 'Pasta con cime di rapa, pomodorini e tempeh', 30, [PI, ['Tempeh', q(120, 50)], ['Cime di rapa', q(150)], ['Pomodorini', q(120)], OL, ['Lievito alimentare', q(5)]],
        ['Cuoci i pomodorini in forno o in padella finché appassiscono.', 'Rosola il tempeh sbriciolato.', 'Lessa le cime di rapa con la pasta e salta tutto, con il lievito alimentare.'], 'pasta-di-canapa-con-cime-di-rapa-e-pomodorini-confit')

    # ---------- RISO E CEREALI (giovedì a pranzo, tutti e due) ----------
    add('cbRiso', '🎃', 'Risotto zucca e rosmarino con tofu', 35, [['Riso Carnaroli', q(70, 55)], TF, ['Zucca', q(200)], PAR, OL, ['Rosmarino e brodo vegetale', 'q.b.']],
        ['Cuoci la zucca a dadini con il rosmarino.', 'Tosta il riso, uniscilo e porta a cottura con il brodo.', 'Manteca col parmigiano; il tofu rosolato va sopra.'], 'risotto-vegano-zucca-e-rosmarino')
    add('cbRiso', '🍄', 'Risotto ai funghi con soia', 35, [['Riso Carnaroli', q(70, 55)], GS, ['Funghi', q(200)], PAR, OL, ['Aglio, timo, brodo', 'q.b.']],
        ['Trifola i funghi con aglio e timo.', 'Tosta il riso e cuocilo con brodo e soia reidratata.', 'Unisci i funghi e manteca.'], 'risotto-ai-funghi')
    add('cbRiso', '🟢', 'Risotto ai piselli con tofu', 35, [['Riso Carnaroli', q(65, 55)], TF, ['Piselli surgelati', q(120, 100)], PAR, OL, ['Cipolla e brodo', 'q.b.']],
        ['Frulla metà dei piselli cotti.', 'Cuoci il risotto con brodo e piselli interi.', 'Manteca con crema di piselli e parmigiano; tofu dorato sopra.'], 'risotto-vegano-ai-piselli')
    add('cbRiso', '🥜', 'Riso integrale alle verdure thai con tofu', 35, [['Riso integrale', q(70, 55)], TF, ['Broccoli', q(100)], ['Carote', q(80)], ['Burro di arachidi', q(8, 5)], ['Salsa di soia', q(15, 10, 'ml')], ['Zenzero e limone', 'q.b.']],
        ['Lessa il riso.', 'Salta verdure e tofu.', 'Sciogli burro di arachidi, soia, zenzero e limone con un goccio d’acqua e condisci.'], 'riso-integrale-con-verdure-thai')
    add('cbRiso', '🍋', 'Cous cous al curry con ceci e tofu', 20, [['Cous cous', q(65, 55)], TF, ['Ceci in scatola', q(60)], ['Peperoni', q(100)], ['Zucchine', q(100)], OL, ['Curry', 'q.b.']],
        ['Gonfia il cous cous con acqua calda salata e curry.', 'Salta le verdure, poi tofu e ceci.', 'Sgrana e unisci.'], 'cous-cous-vegano-con-curry-e-verdure')
    add('cbRiso', '🥗', 'Farro con verdure al forno, ceci e tofu', 40, [['Farro', q(65, 50)], ['Tofu naturale', q(150, 60)], ['Ceci in scatola', q(60)], ['Zucchine', q(100)], ['Melanzane', q(100)], ['Pomodorini', q(100)], OL],
        ['Arrostisci le verdure a pezzi in forno a 200°.', 'Lessa il farro.', 'Unisci con ceci, tofu a cubetti e olio a crudo.'], 'farro-con-verdure-estive-al-forno')
    add('cbRiso', '🌈', 'Quinoa con patate dolci, ceci e edamame', 35, [['Quinoa', q(60, 50)], ['Edamame sgranati', q(120, 60)], ['Ceci in scatola', q(80, 60)], ['Patate dolci', q(120, 80)], ['Spinaci', q(80)], ['Tahina', q(8, 5)], ['Curcuma e paprika', 'q.b.']],
        ['Arrostisci patate dolci e ceci con le spezie.', 'Cuoci la quinoa sciacquata ed edamame.', 'Componi la bowl con spinaci e tahina allungata con acqua.'], 'quinoa-con-ceci-speziati-e-patate-dolci-al-forno')
    add('cbRiso', '🍜', 'Pad thai di verdure e tofu', 30, [['Noodles di riso', q(65, 55)], TF, ['Carote', q(80)], ['Porri', q(60)], ['Arachidi', q(10, 5)], ['Salsa di soia', q(15, 10, 'ml')], ['Lime e coriandolo', 'q.b.']],
        ['Ammolla i noodles.', 'Rosola il tofu, poi le verdure a julienne.', 'Salta con noodles, soia e lime; arachidi sopra.'], 'pad-thai')

    # ---------- LEGUMI (venerdì Berto, mercoledì Pesca) ----------
    LF = ['Farro', q(50, 15)]
    add('cbLeg', '🍛', 'Miglio con lenticchie al cocco e curry', 35, [['Miglio', q(50, 20)], ['Lenticchie in scatola', q(150, 120)], ['Edamame sgranati', q(120, 80)], ['Carote', q(80)], ['Zucchine', q(100)], ['Latte di cocco light', q(40, 30, 'ml')], ['Curry', 'q.b.']],
        ['Cuoci il miglio in acqua salata.', 'Stufa carote e zucchine con il curry.', 'Aggiungi lenticchie, edamame e latte di cocco; servi sul miglio.'], 'miglio-con-verdure-e-lenticchie-al-latte-di-cocco-e-curry')
    add('cbLeg', '🫘', 'Curry di ceci, zucca e spinaci', 35, [['Riso basmati', q(40, 20)], ['Ceci in scatola', q(150, 120)], ['Tofu naturale', q(150, 60)], ['Zucca', q(150)], ['Spinaci', q(80)], ['Latte di cocco light', q(40, 30, 'ml')], ['Curry e zenzero', 'q.b.']],
        ['Cuoci la zucca con curry e zenzero.', 'Aggiungi ceci, tofu e latte di cocco: 10 minuti.', 'Spinaci alla fine; servi col riso.'], 'curry-di-verdure')
    add('cbLeg', '🧆', 'Polpette di lenticchie al sugo', 40, [['Lenticchie in scatola', q(180, 140)], ['Granulare di soia (secco)', q(30, 12)], ['Pangrattato', q(20, 15)], ['Passata di pomodoro', q(150)], ['Zucchine', q(150)], OL],
        ['Frulla grossolanamente lenticchie, soia reidratata e pangrattato.', 'Forma le polpette e passale in forno 15 minuti a 190°.', 'Ripassale nel sugo; zucchine come contorno.'], 'polpette-di-lenticchie-al-sugo')
    add('cbLeg', '🍔', 'Burger di fagioli rossi e peperoni', 35, [['Fagioli rossi in scatola', q(180, 140)], ['Granulare di soia (secco)', q(30, 12)], ['Pangrattato', q(30, 20)], ['Peperoni', q(150)], OL, ['Paprika', 'q.b.']],
        ['Schiaccia i fagioli e uniscili a soia reidratata, metà peperoni tritati e pangrattato.', 'Forma i burger e cuocili in padella 4 minuti per lato.', 'Servi con i peperoni rimasti.'], 'burger-di-fagioli-rossi-e-peperoni')
    add('cbLeg', '🟤', 'Burger di cannellini e zucchine', 35, [['Fagioli cannellini in scatola', q(180, 140)], ['Granulare di soia (secco)', q(30, 12)], ['Pangrattato', q(35, 25)], ['Zucchine', q(200)], OL, ['Timo', 'q.b.']],
        ['Frulla i cannellini con la soia reidratata.', 'Unisci zucchina grattugiata strizzata, pangrattato e timo.', 'Cuoci in padella o in forno.'], 'burger-di-cannellini-e-barbabietola')
    add('cbLeg', '🌿', 'Farro con ceci, patate dolci e spinaci', 35, [LF, ['Ceci in scatola', q(120, 120)], ['Tofu naturale', q(150, 60)], ['Patate dolci', q(80)], ['Spinaci', q(80)], ['Tahina', q(8, 5)], ['Salsa di soia', q(10, u='ml')]],
        ['Lessa il farro.', 'Arrostisci patate dolci a cubetti.', 'Unisci ceci, tofu, spinaci; condisci con tahina e soia.'], 'farro-con-patate-dolci-ceci-e-spinacino')
    add('cbLeg', '🥬', 'Carote arrosto su lenticchie', 40, [['Lenticchie in scatola', q(250, 180)], ['Tofu naturale', q(150, 50)], ['Carote', q(200)], ['Mandorle', q(8, 5)], OL],
        ['Arrostisci le carote a bastoncini 25 minuti a 200°.', 'Scalda le lenticchie con il tofu sbriciolato.', 'Componi il piatto con mandorle e olio.'], 'carote-arrosto-su-letto-di-lenticchie-nere')

    # ---------- TOFU E TEMPEH (lunedì a cena, Berto) ----------
    add('cbTofu', '🍱', 'Tofu teriyaki in padella', 20, [['Tofu naturale', q(250)], ['Salsa di soia', q(20, u='ml')], ["Sciroppo d'acero", q(8)], ['Broccoli', q(200)], OL, ['Zenzero e aglio', 'q.b.']],
        ['Rosola il tofu a fette.', 'Versa soia, sciroppo, zenzero e aglio e lascia glassare.', 'Salta i broccoli a parte.'], 'tofu-teriyaki-in-padella-secondo-piatto-vegan')
    add('cbTofu', '🍬', 'Bocconcini di tofu in agrodolce', 25, [['Tofu naturale', q(250)], ['Salsa di soia', q(15, u='ml')], ["Sciroppo d'acero", q(10)], ['Peperoni', q(200)], ['Olio di sesamo', q(5, u='ml')]],
        ['Rosola i cubetti di tofu nell’olio di sesamo.', 'Aggiungi i peperoni.', 'Sfuma con soia e sciroppo sciolti in poca acqua finché la salsa si addensa.'], 'bocconcini-di-tofu-in-agrodolce')
    add('cbTofu', '🥜', 'Tempeh in salsa agrodolce di arachidi', 25, [['Tempeh', q(180)], ['Burro di arachidi', q(8)], ['Salsa di soia', q(15, u='ml')], ["Sciroppo d'acero", q(8)], ['Zucchine', q(200)], ['Lime', 'q.b.']],
        ['Scotta il tempeh a fette sulla piastra.', 'Mescola burro di arachidi, soia, sciroppo e lime.', 'Zucchine grigliate a fianco, salsa sopra.'], 'tempeh-alla-piastra-con-salsa-agrodolce-ricetta-vegan-e-senza-glutine')
    add('cbTofu', '🍢', 'Spiedini di tempeh e verdure', 35, [['Tempeh', q(180)], ['Peperoni', q(150)], ['Patate dolci', q(80)], ['Salsa di soia', q(15, u='ml')], OL],
        ['Marina il tempeh a cubi in soia e olio.', 'Infilza con peperoni e patate dolci già sbollentate.', 'In forno 20 minuti a 200°.'], 'spiedini-di-tempeh-e-verdure-al-forno', 'Versione senza il cavolfiore dell’originale.')
    add('cbTofu', '🍳', 'Tofu in padella con verdure', 15, [['Tofu naturale', q(250)], ['Salsa di soia', q(15, u='ml')], ['Zucchine', q(150)], ['Funghi', q(100)], ['Olio di sesamo', q(5, u='ml')]],
        ['Asciuga bene il tofu e taglialo a cubi.', 'Rosolalo con l’olio di sesamo.', 'Aggiungi verdure e soia.'], 'come-cuocere-il-tofu-in-padella')

    # ---------- VELLUTATE (giovedì a cena, Pesca) ----------
    def vel(e, n, ing, slug):
        add('cbVel', e, n, 30, ing + [['Tofu naturale', q(0, 100)], ['Parmigiano', q(0, 10)], ['Semi di zucca', q(0, 5)]],
            ['Cuoci le verdure a pezzi nel brodo vegetale finché sono tenere.', 'Frulla con il frullatore a immersione.', 'Completa con tofu rosolato, parmigiano e semi di zucca.'], slug)
    vel('🎃', 'Vellutata di zucca e zenzero', [['Zucca', q(0, 300)], ['Porri', q(0, 50)], ['Zenzero', 'q.b.']], 'vellutata-di-zucca-e-zenzero-ricetta-facile-confortevole-e-vegan')
    vel('🍄', 'Vellutata di funghi e patate', [['Funghi', q(0, 200)], ['Patate', q(0, 100)], ['Porri', q(0, 50)]], 'vellutata-di-funghi-e-patate-ricetta-vegana-facile-e-gustosa')
    vel('🟣', 'Vellutata di patate e finocchi', [['Patate', q(0, 120)], ['Finocchi', q(0, 200)], ['Cipolla', q(0, 40)]], 'vellutata-di-patate-e-cavolo-rosso-con-finocchi-gratinati')

    # ---------- DOLCE DEL SABATO (1 porzione a testa) ----------
    add('cbDol', '🍫', 'Mousse di cacao e avocado', 10, [['Avocado', q(60)], ['Cacao amaro', q(10)], ["Sciroppo d'acero", q(20)], ['Cannella e vaniglia', 'q.b.']],
        ['Frulla avocado, cacao, sciroppo e un goccio d’acqua fino a ottenere una crema.', 'Riposo in frigo 30 minuti.'], 'mousse-di-cacao-e-avocado')
    add('cbDol', '☕', 'Tiramisù vegetale al bicchiere', 20, [['Biscotti secchi', q(30)], ['Yogurt di soia', q(100)], ['Anacardi', q(15)], ["Sciroppo d'acero", q(10)], ['Cacao amaro', q(5)], ['Caffè', q(30, u='ml')]],
        ['Ammolla gli anacardi in acqua calda 20 minuti e frullali con yogurt e sciroppo.', 'Alterna nel bicchiere biscotti bagnati nel caffè e crema.', 'Cacao sopra e frigo qualche ora.'], 'tiramisu-vegano')
    add('cbDol', '🍎', 'Crumble di mele', 35, [['Mele', q(150)], ['Farina integrale', q(25)], ["Fiocchi d'avena", q(10)], ['Olio di semi', q(8, u='ml')], ["Sciroppo d'acero", q(10)], ['Cannella', 'q.b.']],
        ['Metti le mele a pezzetti con la cannella in una cocotte.', 'Sbriciola farina, avena, olio e sciroppo sopra.', 'In forno 25 minuti a 180°.'], 'torta-crumble-di-mele')
    add('cbDol', '🍪', 'Cookies di avena (2 a testa)', 25, [["Fiocchi d'avena", q(25)], ['Mandorle', q(10)], ['Cioccolato fondente 70%', q(10)], ["Sciroppo d'acero", q(15)], ['Olio di semi', q(5, u='ml')]],
        ['Mescola tutto, con le mandorle e il cioccolato tritati.', 'Forma i biscotti con le mani umide.', 'In forno 12 minuti a 180°.'], 'cookies-di-fiocchi-di-avena-senza-glutine')
    add('cbDol', '🍌', 'Banana bread monoporzione', 30, [['Banana', q(80)], ['Farina integrale', q(30)], ['Bevanda di soia', q(20, u='ml')], ['Cioccolato fondente 70%', q(10)], ['Lievito per dolci e cannella', 'q.b.']],
        ['Schiaccia la banana e unisci farina, bevanda di soia, lievito e cannella.', 'Versa in uno stampino, cioccolato sopra.', 'In forno 20 minuti a 180°.'], 'banana-bread-con-farina-semintegrale')
    add('cbDol', '🍓', 'Budino di chia ai frutti di bosco e cioccolato', 5, [['Bevanda di soia', q(120, u='ml')], ['Yogurt di soia', q(60)], ['Frutti di bosco', q(80)], ['Cioccolato fondente 70%', q(10)], ['Semi di chia', q(12)]],
        ['La sera prima mescola bevanda, yogurt e chia.', 'Lascia in frigo.', 'Servi con frutti di bosco caldi e cioccolato a scaglie.'], 'budino-di-semi-di-chia-con-frutta-fresca-vegan')

    # ---------- ALTRI PRIMI ----------
    add('cbPasta', '🍇', 'Pasta con zucchine, uvetta, pinoli e tofu', 25, [PI, TF, ['Zucchine', q(200)], ['Uvetta', q(10)], ['Pinoli', q(8, 5)], OL, ['Peperoncino', 'q.b.']],
        ['Ammolla l’uvetta in acqua calda.', 'Salta le zucchine con il peperoncino e il tofu sbriciolato.', 'Unisci pasta, uvetta e pinoli tostati.'], 'pasta-con-zucchine-uvetta-e-pinoli')
    add('cbPasta', '🍅', 'Pasta ai quattro pomodori con soia', 30, [PI, GS, ['Pomodorini', q(200)], ['Passata di pomodoro', q(100)], ['Pomodori secchi', q(10)], OL, ['Basilico', 'q.b.']],
        ['Reidrata la soia.', 'Cuoci pomodorini, pomodori secchi a pezzi e passata con la soia 15 minuti.', 'Salta la pasta e aggiungi il basilico.'], 'pasta-ai-4-pomodori')
    add('cbPasta', '🫑', 'Pasta al sugo di peperoni con tofu', 30, [PI, TF, ['Peperoni', q(200)], ['Cipolla', q(50)], OL, ['Basilico e pepe', 'q.b.']],
        ['Stufa peperoni e cipolla finché sono morbidi.', 'Frullane metà con il basilico.', 'Rosola il tofu e condisci la pasta con crema e pezzi.'], 'pasta-al-sugo-di-peperoni-una-ricetta-estiva-facile-ed-economica')
    # ---------- ALTRI CEREALI ----------
    add('cbRiso', '🌰', 'Risotto zucca e castagne con soia', 40, [['Riso Carnaroli', q(55, 45)], GS, ['Zucca', q(200)], ['Castagne lessate', q(40, 30)], PAR, OL, ['Rosmarino e brodo', 'q.b.']],
        ['Cuoci zucca e riso con il brodo.', 'Aggiungi soia reidratata e castagne sbriciolate.', 'Manteca con parmigiano e rosmarino.'], 'risotto-con-zucca-e-castagne')
    add('cbRiso', '🍲', 'Ramen di verdure e tofu', 35, [['Noodles di riso', q(60, 50)], TF, ['Funghi', q(150)], ['Edamame sgranati', q(60, 40)], ['Salsa di soia', q(15, 10, 'ml')], ['Brodo vegetale, zenzero, cipollotto', 'q.b.']],
        ['Scalda il brodo con zenzero e soia.', 'Rosola funghi e tofu in padella.', 'Cuoci i noodles, mettili nella ciotola con brodo, tofu, funghi ed edamame.'], 'ramen-vegano')
    add('cbRiso', '🟤', 'Riso rosso con ceci al curry', 40, [['Riso integrale', q(55, 45)], ['Ceci in scatola', q(80, 60)], ['Tofu naturale', q(150, 60)], ['Spinaci', q(100)], ['Pomodorini', q(100)], ['Latte di cocco light', q(40, 30, 'ml')], ['Curry', 'q.b.']],
        ['Lessa il riso.', 'Cuoci pomodorini, ceci e tofu con curry e latte di cocco.', 'Aggiungi gli spinaci alla fine e servi sul riso.'], 'riso-rosso-integrale-con-ceci-al-curry')
    # ---------- ALTRI LEGUMI ----------
    add('cbLeg', '⚫', 'Burger di riso e fagioli neri', 40, [['Riso integrale', q(30, 20)], ['Fagioli neri in scatola', q(180, 130)], ['Granulare di soia (secco)', q(30, 10)], ['Pangrattato', q(15)], ['Zucchine', q(200)], OL, ['Paprika affumicata', 'q.b.']],
        ['Lessa il riso e schiaccialo con i fagioli.', 'Unisci soia reidratata, pangrattato e paprika.', 'Cuoci i burger in padella; zucchine grigliate a fianco.'], 'burger-di-riso-e-fagioli-neri-vegan-e-senza-glutine')
    add('cbLeg', '🧆', 'Burger di ceci e patate', 40, [['Ceci in scatola', q(150, 120)], ['Patate', q(100, 80)], ['Granulare di soia (secco)', q(30, 12)], ['Pangrattato', q(15)], ['Zucchine', q(150)], OL, ['Salvia e rosmarino', 'q.b.']],
        ['Lessa le patate e schiacciale con i ceci.', 'Aggiungi soia reidratata, zucchina grattugiata, erbe e pangrattato.', 'In forno 20 minuti a 190°.'], 'burger-di-ceci-e-patate')
    add('cbLeg', '🍆', 'Polpette di melanzane e cannellini', 45, [['Melanzane', q(200)], ['Fagioli cannellini in scatola', q(180, 140)], ['Granulare di soia (secco)', q(30, 12)], ['Pangrattato', q(30, 20)], ['Passata di pomodoro', q(120)], OL],
        ['Cuoci le melanzane in forno o microonde e strizzale.', 'Frulla con cannellini, soia reidratata e pangrattato.', 'Forma le polpette, inforna 20 minuti e servi col sugo.'], 'polpette-di-melanzane')
    add('cbLeg', '🍅', 'Pomodori ripieni di riso e ceci', 50, [['Riso integrale', q(40, 20)], ['Ceci in scatola', q(120, 100)], ['Tofu naturale', q(150, 60)], ['Pomodorini', q(250)], ['Pomodori secchi', q(10)], OL, ['Basilico', 'q.b.']],
        ['Svuota pomodori grandi (stesso peso dei pomodorini indicati).', 'Mescola riso lessato, ceci, tofu e pomodori secchi.', 'Riempi e inforna 25 minuti a 190°.'], 'pomodori-ripieni-vegan')
    # ---------- ALTRE CENE CON SOIA ----------
    add('cbTofu', '🟤', 'Polpette di soia', 35, [['Granulare di soia (secco)', q(60)], ['Pomodori secchi', q(10)], ['Pangrattato', q(15)], ['Salsa di soia', q(10, u='ml')], ['Zucchine', q(200)], ['Olio EVO', q(10, u='ml')]],
        ['Reidrata la soia nel brodo e strizzala bene.', 'Frulla con pomodori secchi, salsa di soia e pangrattato.', 'Forma le polpette e cuocile in padella; zucchine a fianco.'], 'polpette-di-soia')

    # ---------- MERENDE (martedì, giovedì, venerdì) ----------
    add('cbMer', '🥞', 'Pancake integrali alla banana', 15, [['Farina integrale', q(30)], ['Bevanda di soia', q(60, u='ml')], ['Banana', q(40)], ['Lievito per dolci e cannella', 'q.b.']],
        ['Frulla tutto.', 'Cuoci piccoli pancake in padella antiaderente, 1 minuto per lato.'], 'pancake-vegani-e-integrali')
    add('cbMer', '🌾', 'Barrette di avena e datteri', 20, [["Fiocchi d'avena", q(20)], ['Datteri', q(20)], ['Mandorle', q(8)], ['Cannella', 'q.b.']],
        ['Frulla i datteri con un goccio d’acqua calda.', 'Impasta con avena e mandorle tritate, compatta e tieni in frigo 1 ora.'], 'barrette-di-avena-frutta-secca-e-datteri')
    add('cbMer', '🍪', 'Cookies al burro di arachidi', 20, [["Fiocchi d'avena", q(20)], ['Burro di arachidi', q(12)], ['Banana', q(30)]],
        ['Frulla l’avena a farina.', 'Impasta con banana e burro di arachidi.', 'In forno 12 minuti a 180°.'], 'cookies-al-burro-di-arachidi-senza-glutine')
    add('cbMer', '🫓', 'Hummus di zucca con pane tostato', 15, [['Ceci in scatola', q(50)], ['Zucca', q(60)], ['Tahina', q(8)], ['Pane integrale', q(30)], ['Limone e salvia', 'q.b.']],
        ['Frulla ceci, zucca cotta, tahina e limone.', 'Spalma sul pane caldo.'], 'hummus-zucca-e-canapa')
    add('cbMer', '🧁', 'Muffin mela e cannella', 35, [['Mele', q(60)], ['Farina integrale', q(30)], ["Sciroppo d'acero", q(10)], ['Olio di semi', q(5, u='ml')], ['Lievito per dolci e cannella', 'q.b.']],
        ['Mescola farina, lievito, sciroppo, olio e un goccio d’acqua.', 'Unisci la mela a dadini.', 'In forno 25 minuti a 180° (prepara più porzioni insieme).'], 'muffin-mele-e-cannella-ricetta-vegana-super-gustosa')

    # ---------- MERENDE CON POCHI CARBOIDRATI (lunedì e mercoledì) ----------
    add('cbMerLC', '🥕', 'Spalmabile di tofu con finocchi', 10, [['Tofu naturale', q(100)], ['Anacardi', q(8)], ['Finocchi', q(150)], ['Limone e lievito alimentare', 'q.b.']],
        ['Frulla tofu, anacardi, limone e un goccio d’acqua.', 'Intingi i finocchi a spicchi.'], 'formaggio-spalmabile-di-tofu')
    add('cbMerLC', '🍅', 'Pesto rosso di tofu con carote', 10, [['Tofu naturale', q(80)], ['Mandorle', q(10)], ['Pomodori secchi', q(8)], ['Carote', q(100)]],
        ['Frulla tofu, mandorle e pomodori secchi con poca acqua.', 'Servi con bastoncini di carota.'], 'pesto-rosso-di-pomodori-secchi-con-tofu')
    add('cbMerLC', '🥬', 'Chips di cavolo nero e mandorle', 25, [['Cavolo nero', q(100)], ['Mandorle', q(15)], ['Olio EVO', q(5, u='ml')], ['Peperoncino', 'q.b.']],
        ['Asciuga bene le foglie senza costa e ungile.', 'In forno 12-15 minuti a 150°.', 'Mandorle a parte.'], 'chips-di-cavolo-nero')
    add('cbMerLC', '🍆', 'Babaganoush con cetrioli', 40, [['Melanzane', q(200)], ['Tahina', q(12)], ['Cetrioli', q(150)], ['Aglio, limone, menta', 'q.b.']],
        ['Arrostisci la melanzana intera 35 minuti.', 'Frulla la polpa con tahina e limone.', 'Servi con i cetrioli.'], 'babaganoush-la-ricetta-originale')

    # ---------- ALTRI DOLCI ----------
    add('cbDol', '🍫', 'Brownie in tazza', 10, [['Farina integrale', q(25)], ['Cacao amaro', q(10)], ["Sciroppo d'acero", q(15)], ['Bevanda di soia', q(50, u='ml')], ['Cioccolato fondente 70%', q(10)]],
        ['Mescola tutto in una tazza.', 'Cuoci al microonde 60-80 secondi: deve restare morbido.'], 'vegan-brownie-ricetta-senza-glutine')
    add('cbDol', '🍐', 'Tortino cioccolato e pere', 30, [['Pere', q(80)], ['Farina integrale', q(30)], ['Cacao amaro', q(8)], ["Sciroppo d'acero", q(15)], ['Bevanda di soia', q(40, u='ml')]],
        ['Mescola gli ingredienti secchi con sciroppo e bevanda.', 'Unisci la pera a cubetti.', 'In forno 20 minuti a 180°.'], 'torta-doppio-cioccolato-e-pere')
    add('cbDol', '🥐', 'Strudel di mele veloce', 35, [['Pasta sfoglia', q(40)], ['Mele', q(100)], ['Uvetta', q(8)], ['Noci', q(8)], ['Cannella', 'q.b.']],
        ['Salta le mele con uvetta e cannella.', 'Arrotola nella sfoglia con le noci.', 'In forno 20 minuti a 190°.'], 'strudel-di-mele-integrale-e-vegan')
    add('cbDol', '🟫', 'Salame di cioccolato (2 fette)', 15, [['Biscotti secchi', q(25)], ['Cioccolato fondente 70%', q(20)], ['Mandorle', q(5)], ['Bevanda di soia', q(10, u='ml')]],
        ['Sciogli il cioccolato con la bevanda.', 'Unisci biscotti spezzati e mandorle.', 'Arrotola nella pellicola e frigo 3 ore.'], 'salame-di-cioccolato-vegano')
