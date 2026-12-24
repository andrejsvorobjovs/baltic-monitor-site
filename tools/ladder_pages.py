# -*- coding: utf-8 -*-
"""Build the five /ladder/ pages (en, et, lv, lt, ru) from one template.

Why a generator, and why this one writes ru/ itself
---------------------------------------------------
Every other Russian page is generated from its Latvian original by
ru_index.py / ru_subpages.py. This page is different: it is mostly a
JavaScript renderer for /ladder.json, and its words are short labels (17 step
names, 5 stage names, status chips), not long prose. One template plus one
translation table keeps the five versions identical in behaviour, which
matters more here than anywhere else on the site: a page about the road to
war must not say "present" in one language and something softer in another.

Edit THIS file, then run `python3 tools/ladder_pages.py`. Hand edits to the
generated pages are overwritten on the next run.

What the page must always do (the owner's rule: "state on public page that
that specific section is under testing and development"):
  * say, before anything else, that it is under testing and development;
  * never show a score or percentage, and never a count of ALL steps
    ("7 of 17" reads as "41% of the way to war", which nothing can
    calibrate). The one count allowed (the owner, 2026-12-10) is of the
    six steps that, in the past cases, appeared only before a real war:
    "War-warning steps seen: 0 of 6". It counts what happened, each with
    a source, and predicts nothing;
  * show the short-road caveat (Crimea 2014: 5 days) on the page itself;
  * fail open: if ladder.json cannot be loaded or says ok:false, say "could
    not check", never show an empty ladder that reads as calm.

Translation status: written by Claude, 2026-12-10, NOT yet reviewed by a
native speaker of ET, LV, LT or RU. See the README entry.
"""
import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from csp import TAG as CSP_TAG  # one policy for the whole site, see csp.py

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ["en", "et", "lv", "lt", "ru"]

T = {
"en": {
  "title": "The road to war — Baltic Signal Monitor",
  "sum_label": "In short",
  "warn_label": "Warning signs of war",
  "warn_of": "{n} of {t} seen",
  "warn_partly": "{p} partly",
  "warn_note": "In the past, these six signs appeared only before a real war. This is a count, not a forecast.",
  "big_C": "No war preparation reported.",
  "big_D": "Some war preparation reported.",
  "big_E": "Signs of an attack reported.",
  "big_stale": "Not checked recently.",
  "big_fail": "Could not load.",
  "act_C": "",
  "act_D": "Don't panic. Watch official news.",
  "act_E": "Follow official advice.",
  "act_stale": "Do not rely on this page.",
  "act_fail": "This does not mean all is well.",
  "test_tag": "Test version — may be wrong.",
  "sum_h_C": "Russia is putting pressure on the Baltic states, but no preparation for war has been reported.",
  "sum_h_D": "Some military preparation has been reported. In the past this has also happened without a war.",
  "sum_h_E": "Some signs that came shortly before past wars have been reported.",
  "sum_m_C": "Nothing on this page calls for action today. This page changes slowly, over months. Sudden events are reported by this project's alerts, not here.",
  "sum_m_D": "No reason to panic, but keep an eye on official news from your government.",
  "sum_m_E": "Follow official advice from your government. This project's alerts report what is happening.",
  "row1": "Threats and pressure",
  "row2": "Army preparing for war",
  "row3": "Signs an attack is near",
  "val_yes": "Happening now",
  "val_partly": "Partly",
  "val_none": "None reported",
  "val_some": "Some signs",
  "val_rep": "Reported",
  "sum_stale": "This summary has not been checked for a long time and may be wrong. Do not rely on it — follow official news.",
  "safety": "This is not an emergency service. <strong>In an emergency, call 112.</strong> Official warnings: Estonia <a href=\"https://www.kriis.ee/en\" target=\"_blank\" rel=\"noopener\">kriis.ee</a>, Latvia <a href=\"https://www.vugd.gov.lv\" target=\"_blank\" rel=\"noopener\">vugd.gov.lv</a>, Lithuania <a href=\"https://lt72.lt\" target=\"_blank\" rel=\"noopener\">lt72.lt</a>, Finland <a href=\"https://112.fi\" target=\"_blank\" rel=\"noopener\">112.fi</a>, Poland <a href=\"https://www.gov.pl/web/rcb\" target=\"_blank\" rel=\"noopener\">gov.pl/web/rcb</a>.",
  "details_h": "The details",
  "desc": "Which of the steps that came before Russia's last three wars have been taken against the Baltic states. Under testing and development. Not a forecast.",
  "nav_method": "Method", "nav_map": "Map", "nav_ladder": "Ladder (test)", "nav_status": "Status", "nav_faq": "FAQ",
  "eyebrow": "Escalation ladder · under testing and development",
  "h1": "The road to war: which steps have been taken",
  "lede": "Wars do not start out of nowhere. Before Russia's last three wars — Georgia 2008, Crimea 2014, Ukraine 2022 — a recognisable set of steps came first. This page lists those steps once, in a fixed order, and shows which of them have been taken against Estonia, Latvia and Lithuania, with a source for every one.",
  "testing": "<strong>Under testing and development.</strong> This section is new and experimental. It may be incomplete or wrong, its wording and structure may change without notice, and it has not yet been checked over months of real use. Do not make decisions on it alone.",
  "read_h": "How to read it",
  "read_1": "<strong>It is not a forecast and not a probability.</strong> Russia has never attacked a NATO state, so there is nothing to calibrate a number against. That is why there is no score or percentage here. The one count, “warning signs of war”, only counts which of the six steps marked ◆ have happened; it is not a chance of war.",
  "read_2": "<strong>Most steps also happened in crises that did not become war</strong> (the spring-2021 buildup around Ukraine, Zapad exercises, the 2021 Belarus border crisis, the Narva buoys, the 2025 MiG-31 incursion). Those steps describe the climate. Only steps marked <span class=\"sep-mark\">◆</span> came before the wars and not in those crises.",
  "read_3": "<strong>\"Not reported\" is not \"not happening\".</strong> Military preparation is seen by intelligence services first and by the public later or never.",
  "read_4": "<strong>It never changes on its own.</strong> A step changes only when a source is added and reviewed. Headlines alone do not move it.",
  "short_h": "What it cannot do",
  "short": "It cannot give early warning of a short, limited action. In Crimea in 2014 five days passed between the trigger and armed men without insignia seizing the parliament, and the step that separated war from no-war was the attack itself. Before the 2022 invasion of Ukraine, the separating steps appeared about six weeks ahead. Sudden events are what this project's live alerts are for, not this page.",
  "reviewed": "Last reviewed", "stale": "Not reviewed for more than {d} days — treat it as out of date.",
  "loading": "Loading…",
  "error": "Could not load the ladder right now. This is not an all-clear — the data is simply unavailable.",
  "gates_h": "What changes the meaning of every step",
  "gates_p": "Two conditions sit outside the ladder. Intelligence services in Estonia, Lithuania and Denmark tie Russia's ability to act against the Baltics to both. A ceasefire in Ukraine would, by their own logic, shorten the timelines — even though it will read as good news.",
  "stages_h": "The ladder",
  "assess_h": "What intelligence services say",
  "assess_p": "Quoted, not merged. They differ, and the difference matters: none expects a large war soon; Denmark warns of a limited attack.",
  "method_h": "Method",
  "method": "Steps come from dated timelines of the three wars and were tested against six crises that did not become war. A step counts as present only with a public source. The list is fixed on purpose: it was written down before we know how this ends, so it cannot be bent to fit events. Background: Cynthia Grabo, <em>Anticipating Surprise</em> (2002), on indications and warning.",
  "sources_en": "",
  "status": {"present": "Present", "partial": "Partly", "not_reported": "Not reported in public sources"},
  "trend": {"rising": "rising", "steady": "steady", "falling": "falling"},
  "sep": "came before wars, not in the control crises",
  "no_source": "No public source yet.",
  "back": "← Back to the main page",
  "foot": "Baltic Signal Monitor is an independent, personally-built monitoring tool — not an official government, NATO, or intelligence source, and not affiliated with any of them.",
  "foot_sec": "Found a security issue?", "foot_fund": "Funding", "foot_priv": "Privacy",
  "noscript": "This page needs JavaScript to show the ladder.",
  "stages": {"A": "Background", "B": "Pressure", "C": "Coercive diplomacy", "D": "Military preparation", "E": "Imminent"},
  "horizons": {"A": "years", "B": "months to years", "C": "months", "D": "weeks to months", "E": "days to weeks"},
  "gates": {"G1": "Russian forces committed in Ukraine", "G2": "Russia's view of NATO unity and US commitment"},
  "steps": {
    "A1": "Denial of the target's history or statehood",
    "A2": "\"Compatriot protection\" claims and the legal tools for it",
    "A3": "Permanent force build-out near the border",
    "B1": "Sabotage and hybrid campaign",
    "B2": "Border and airspace probes, border-marker disputes",
    "B3": "Weaponised migration",
    "B4": "Electronic warfare (GPS jamming and spoofing)",
    "C1": "Formal demands or ultimatum aimed at the target or its alliance",
    "C2": "Building a legal or humanitarian case for intervention",
    "D1": "Combat forces concentrated near the target beyond exercise norms",
    "D2": "An exercise that does not end; units stay",
    "D3": "Combat sustainment moved forward (blood, field hospitals, fuel)",
    "D4": "Mobilisation or reserve call-up",
    "E1": "Foreign embassies or citizens told to leave",
    "E2": "Pretext building: false flags, \"evacuations\", recognition",
    "E3": "Destructive cyberattacks on state or critical systems",
    "E4": "Forces without insignia seize objects",
  },
},
"lv": {
  "title": "Ceļš uz karu — Baltic Signal Monitor",
  "sum_label": "Īsumā",
  "warn_label": "Kara brīdinājuma pazīmes",
  "warn_of": "{n} no {t} novērotas",
  "warn_partly": "{p} daļēji",
  "warn_note": "Pagātnē šīs sešas pazīmes parādījās tikai pirms īsta kara. Tas ir skaits, nevis prognoze.",
  "big_C": "Par gatavošanos karam nav ziņu.",
  "big_D": "Ziņots par zināmu gatavošanos karam.",
  "big_E": "Ziņots par uzbrukuma pazīmēm.",
  "big_stale": "Sen nav pārbaudīts.",
  "big_fail": "Neizdevās ielādēt.",
  "act_C": "",
  "act_D": "Nekrīti panikā. Seko oficiālajām ziņām.",
  "act_E": "Ievēro oficiālos norādījumus.",
  "act_stale": "Nepaļaujies uz šo lapu.",
  "act_fail": "Tas nenozīmē, ka viss ir kārtībā.",
  "test_tag": "Testa versija — var kļūdīties.",
  "sum_h_C": "Krievija izdara spiedienu uz Baltijas valstīm, bet par gatavošanos karam nav ziņots.",
  "sum_h_D": "Ir ziņots par zināmu militāro gatavošanos. Agrāk tā ir notikusi arī bez kara.",
  "sum_h_E": "Ir ziņots par dažām pazīmēm, kas agrāk parādījās neilgi pirms kariem.",
  "sum_m_C": "Nekas šajā lapā šodien neprasa rīcību. Šī lapa mainās lēni, mēnešu laikā. Par pēkšņiem notikumiem ziņo šī projekta brīdinājumi, nevis šī lapa.",
  "sum_m_D": "Nav iemesla panikai, bet seko līdzi savas valdības oficiālajām ziņām.",
  "sum_m_E": "Ievēro savas valdības oficiālos norādījumus. Šī projekta brīdinājumi ziņo par notiekošo.",
  "row1": "Draudi un spiediens",
  "row2": "Armija gatavojas karam",
  "row3": "Pazīmes, ka uzbrukums ir tuvu",
  "val_yes": "Notiek tagad",
  "val_partly": "Daļēji",
  "val_none": "Nav ziņots",
  "val_some": "Dažas pazīmes",
  "val_rep": "Ziņots",
  "sum_stale": "Šis kopsavilkums sen nav pārbaudīts un var būt nepareizs. Nepaļaujies uz to — seko oficiālajām ziņām.",
  "safety": "Šis nav ārkārtas dienests. <strong>Ārkārtas gadījumā zvani 112.</strong> Oficiālie brīdinājumi: Igaunija <a href=\"https://www.kriis.ee/en\" target=\"_blank\" rel=\"noopener\">kriis.ee</a>, Latvija <a href=\"https://www.vugd.gov.lv\" target=\"_blank\" rel=\"noopener\">vugd.gov.lv</a>, Lietuva <a href=\"https://lt72.lt\" target=\"_blank\" rel=\"noopener\">lt72.lt</a>, Somija <a href=\"https://112.fi\" target=\"_blank\" rel=\"noopener\">112.fi</a>, Polija <a href=\"https://www.gov.pl/web/rcb\" target=\"_blank\" rel=\"noopener\">gov.pl/web/rcb</a>.",
  "details_h": "Sīkāk",
  "desc": "Kuri no soļiem, kas notika pirms Krievijas pēdējiem trim kariem, ir sperti pret Baltijas valstīm. Testēšanā un izstrādē. Nav prognoze.",
  "nav_method": "Metode", "nav_map": "Karte", "nav_ladder": "Kāpnes (tests)", "nav_status": "Statuss", "nav_faq": "BUJ",
  "eyebrow": "Eskalācijas kāpnes · testēšanā un izstrādē",
  "h1": "Ceļš uz karu: kuri soļi ir sperti",
  "lede": "Kari nesākas no zila gaisa. Pirms Krievijas pēdējiem trim kariem — Gruzija 2008, Krima 2014, Ukraina 2022 — vispirms notika atpazīstama soļu virkne. Šī lapa vienreiz, noteiktā secībā uzskaita šos soļus un parāda, kuri no tiem ir sperti pret Igauniju, Latviju un Lietuvu, ar avotu katram.",
  "testing": "<strong>Testēšanā un izstrādē.</strong> Šī sadaļa ir jauna un eksperimentāla. Tā var būt nepilnīga vai kļūdaina, tās formulējumi un uzbūve var mainīties bez brīdinājuma, un tā vēl nav pārbaudīta mēnešiem ilgā reālā lietošanā. Nepieņem lēmumus, balstoties tikai uz to.",
  "read_h": "Kā to lasīt",
  "read_1": "<strong>Tā nav prognoze un nav varbūtība.</strong> Krievija nekad nav uzbrukusi NATO valstij, tāpēc nav ar ko kalibrēt skaitli. Tādēļ šeit nav ne punktu, ne procentu. Vienīgais skaitlis, „kara brīdinājuma pazīmes“, tikai skaita, kuri no sešiem ar ◆ atzīmētajiem soļiem ir notikuši; tā nav kara varbūtība.",
  "read_2": "<strong>Lielākā daļa soļu notika arī krīzēs, kas nekļuva par karu</strong> (2021. gada pavasara karaspēka koncentrācija pie Ukrainas, „Zapad“ mācības, 2021. gada Baltkrievijas robežkrīze, Narvas bojas, 2025. gada MiG-31 ielidojums). Šie soļi raksturo vispārējo gaisotni. Tikai ar <span class=\"sep-mark\">◆</span> atzīmētie soļi notika pirms kariem, bet ne šajās krīzēs.",
  "read_3": "<strong>„Nav ziņots“ nenozīmē „nenotiek“.</strong> Militāro gatavošanos vispirms ierauga izlūkdienesti, sabiedrība — vēlāk vai nekad.",
  "read_4": "<strong>Tā nekad nemainās pati no sevis.</strong> Solis mainās tikai tad, kad pievienots un pārskatīts avots. Ar virsrakstiem vien to nevar pakustināt.",
  "short_h": "Ko tā nespēj",
  "short": "Tā nespēj laikus brīdināt par īsu, ierobežotu darbību. Krimā 2014. gadā no ierosinātāja notikuma līdz brīdim, kad bruņoti vīri bez atšķirības zīmēm ieņēma parlamentu, pagāja piecas dienas, un solis, kas atšķīra karu no ne-kara, bija pats uzbrukums. Pirms 2022. gada iebrukuma Ukrainā atšķirošie soļi parādījās apmēram sešas nedēļas iepriekš. Pēkšņiem notikumiem ir paredzēti šī projekta tiešraides brīdinājumi, nevis šī lapa.",
  "reviewed": "Pēdējo reizi pārskatīts", "stale": "Nav pārskatīts vairāk nekā {d} dienas — uzskati to par novecojušu.",
  "loading": "Ielādē…",
  "error": "Kāpnes pašlaik neizdevās ielādēt. Tas nav „viss kārtībā“ signāls — dati vienkārši nav pieejami.",
  "gates_h": "Kas maina katra soļa nozīmi",
  "gates_p": "Divi nosacījumi ir ārpus kāpnēm. Igaunijas, Lietuvas un Dānijas izlūkdienesti Krievijas spēju rīkoties pret Baltiju saista ar abiem. Pamiers Ukrainā pēc viņu pašu loģikas saīsinātu termiņus — lai gan tas izskatīsies pēc labas ziņas.",
  "stages_h": "Kāpnes",
  "assess_h": "Ko saka izlūkdienesti",
  "assess_p": "Citēti, nevis apvienoti. Tie atšķiras, un atšķirība ir svarīga: neviens negaida lielu karu drīzumā; Dānija brīdina par ierobežotu uzbrukumu.",
  "method_h": "Metode",
  "method": "Soļi ņemti no trīs karu datētām hronoloģijām un pārbaudīti pret sešām krīzēm, kas nekļuva par karu. Solis skaitās sperts tikai ar publisku avotu. Saraksts ir apzināti nemainīgs: tas tika pierakstīts, pirms zinām, kā tas beigsies, tāpēc to nevar pielāgot notikumiem. Pamatā: Cynthia Grabo, <em>Anticipating Surprise</em> (2002), par pazīmēm un brīdināšanu.",
  "sources_en": "Avotu nosaukumi un piezīmes ir angļu valodā.",
  "status": {"present": "Ir", "partial": "Daļēji", "not_reported": "Publiskos avotos nav ziņots"},
  "trend": {"rising": "pieaug", "steady": "stabils", "falling": "mazinās"},
  "sep": "notika pirms kariem, ne kontroles krīzēs",
  "no_source": "Publiska avota vēl nav.",
  "back": "← Atpakaļ uz galveno lapu",
  "foot": "Baltic Signal Monitor ir neatkarīgs, personīgi izveidots monitoringa rīks — nav oficiāls valdības, NATO vai izlūkošanas avots un nav ar tiem saistīts.",
  "foot_sec": "Atradi drošības problēmu?", "foot_fund": "Finansējums", "foot_priv": "Privātums",
  "noscript": "Lai parādītu kāpnes, šai lapai nepieciešams JavaScript.",
  "stages": {"A": "Fons", "B": "Spiediens", "C": "Piespiedu diplomātija", "D": "Militārā gatavošanās", "E": "Tūlītējs"},
  "horizons": {"A": "gadi", "B": "mēneši līdz gadi", "C": "mēneši", "D": "nedēļas līdz mēneši", "E": "dienas līdz nedēļas"},
  "gates": {"G1": "Krievijas spēki iesaistīti Ukrainā", "G2": "Krievijas priekšstats par NATO vienotību un ASV apņēmību"},
  "steps": {
    "A1": "Mērķa valsts vēstures vai valstiskuma noliegšana",
    "A2": "„Tautiešu aizsardzības“ apgalvojumi un juridiskie instrumenti tai",
    "A3": "Pastāvīga spēku izvēršana pie robežas",
    "B1": "Sabotāža un hibrīdkampaņa",
    "B2": "Robežas un gaisa telpas pārbaudes, strīdi par robežzīmēm",
    "B3": "Migrācija kā ierocis",
    "B4": "Elektroniskā karadarbība (GPS traucēšana un viltošana)",
    "C1": "Formālas prasības vai ultimāts mērķa valstij vai tās aliansei",
    "C2": "Juridiska vai humanitāra pamatojuma veidošana iejaukšanās nolūkā",
    "D1": "Kaujas spēku koncentrācija pie mērķa virs mācību normām",
    "D2": "Mācības, kas nebeidzas; vienības paliek",
    "D3": "Kaujas nodrošinājums pārvietots uz priekšu (asinis, lauka hospitāļi, degviela)",
    "D4": "Mobilizācija vai rezervistu iesaukšana",
    "E1": "Ārvalstu vēstniecībām vai pilsoņiem liek izbraukt",
    "E2": "Iegansta radīšana: viltus karogs, „evakuācijas“, atzīšana",
    "E3": "Destruktīvi kiberuzbrukumi valsts vai kritiskajām sistēmām",
    "E4": "Spēki bez atšķirības zīmēm ieņem objektus",
  },
},
"lt": {
  "title": "Kelias į karą — Baltic Signal Monitor",
  "sum_label": "Trumpai",
  "warn_label": "Karo įspėjimo ženklai",
  "warn_of": "pastebėta {n} iš {t}",
  "warn_partly": "{p} iš dalies",
  "warn_note": "Anksčiau šie šeši ženklai pasirodydavo tik prieš tikrą karą. Tai skaičius, o ne prognozė.",
  "big_C": "Apie pasirengimą karui nepranešta.",
  "big_D": "Pranešta apie tam tikrą pasirengimą karui.",
  "big_E": "Pranešta apie puolimo požymius.",
  "big_stale": "Seniai netikrinta.",
  "big_fail": "Nepavyko įkelti.",
  "act_C": "",
  "act_D": "Nepanikuokite. Sekite oficialias žinias.",
  "act_E": "Vykdykite oficialius nurodymus.",
  "act_stale": "Nepasikliaukite šiuo puslapiu.",
  "act_fail": "Tai nereiškia, kad viskas gerai.",
  "test_tag": "Bandomoji versija — gali klysti.",
  "sum_h_C": "Rusija daro spaudimą Baltijos šalims, bet apie pasirengimą karui nepranešta.",
  "sum_h_D": "Pranešta apie tam tikrą karinį pasirengimą. Anksčiau tai yra vykę ir be karo.",
  "sum_h_E": "Pranešta apie kai kuriuos požymius, kurie anksčiau pasirodydavo neilgai prieš karus.",
  "sum_m_C": "Niekas šiame puslapyje šiandien nereikalauja veiksmų. Šis puslapis keičiasi lėtai, per mėnesius. Apie staigius įvykius praneša šio projekto įspėjimai, o ne šis puslapis.",
  "sum_m_D": "Nėra pagrindo panikai, bet sekite oficialias savo vyriausybės žinias.",
  "sum_m_E": "Laikykitės oficialių savo vyriausybės nurodymų. Šio projekto įspėjimai praneša, kas vyksta.",
  "row1": "Grasinimai ir spaudimas",
  "row2": "Kariuomenė ruošiasi karui",
  "row3": "Požymiai, kad puolimas arti",
  "val_yes": "Vyksta dabar",
  "val_partly": "Iš dalies",
  "val_none": "Nepranešta",
  "val_some": "Kai kurie požymiai",
  "val_rep": "Pranešta",
  "sum_stale": "Ši santrauka seniai netikrinta ir gali būti klaidinga. Nepasikliaukite ja — sekite oficialias žinias.",
  "safety": "Tai nėra skubios pagalbos tarnyba. <strong>Nelaimės atveju skambinkite 112.</strong> Oficialūs įspėjimai: Estija <a href=\"https://www.kriis.ee/en\" target=\"_blank\" rel=\"noopener\">kriis.ee</a>, Latvija <a href=\"https://www.vugd.gov.lv\" target=\"_blank\" rel=\"noopener\">vugd.gov.lv</a>, Lietuva <a href=\"https://lt72.lt\" target=\"_blank\" rel=\"noopener\">lt72.lt</a>, Suomija <a href=\"https://112.fi\" target=\"_blank\" rel=\"noopener\">112.fi</a>, Lenkija <a href=\"https://www.gov.pl/web/rcb\" target=\"_blank\" rel=\"noopener\">gov.pl/web/rcb</a>.",
  "details_h": "Išsamiau",
  "desc": "Kurie žingsniai, buvę prieš tris paskutinius Rusijos karus, jau žengti prieš Baltijos šalis. Bandoma ir kuriama. Ne prognozė.",
  "nav_method": "Metodas", "nav_map": "Žemėlapis", "nav_ladder": "Laiptai (bandymas)", "nav_status": "Būsena", "nav_faq": "DUK",
  "eyebrow": "Eskalacijos laiptai · bandoma ir kuriama",
  "h1": "Kelias į karą: kurie žingsniai jau žengti",
  "lede": "Karai neprasideda iš niekur. Prieš tris paskutinius Rusijos karus — Gruzija 2008, Krymas 2014, Ukraina 2022 — pirmiausia įvyko atpažįstama žingsnių seka. Šiame puslapyje tie žingsniai išvardyti vieną kartą, nustatyta tvarka, ir parodyta, kurie iš jų jau žengti prieš Estiją, Latviją ir Lietuvą, prie kiekvieno nurodant šaltinį.",
  "testing": "<strong>Bandoma ir kuriama.</strong> Šis skyrius naujas ir eksperimentinis. Jis gali būti neišsamus ar klaidingas, jo formuluotės ir struktūra gali keistis be įspėjimo, ir jis dar nepatikrintas mėnesius trunkančiu realiu naudojimu. Nepriimkite sprendimų remdamiesi vien juo.",
  "read_h": "Kaip tai skaityti",
  "read_1": "<strong>Tai ne prognozė ir ne tikimybė.</strong> Rusija niekada nėra užpuolusi NATO valstybės, todėl nėra su kuo kalibruoti skaičiaus. Todėl čia nėra nei balų, nei procentų. Vienintelis skaičius, „karo įspėjimo ženklai“, tik skaičiuoja, kurie iš šešių ◆ pažymėtų žingsnių įvyko; tai nėra karo tikimybė.",
  "read_2": "<strong>Dauguma žingsnių vyko ir krizėse, kurios netapo karu</strong> (2021 m. pavasario kariuomenės telkimas prie Ukrainos, „Zapad“ pratybos, 2021 m. Baltarusijos pasienio krizė, Narvos plūdurai, 2025 m. MiG-31 įskridimas). Tie žingsniai apibūdina bendrą atmosferą. Tik <span class=\"sep-mark\">◆</span> pažymėti žingsniai vyko prieš karus, bet ne tose krizėse.",
  "read_3": "<strong>„Nepranešta“ nereiškia „nevyksta“.</strong> Karinį pasirengimą pirmiausia pamato žvalgybos tarnybos, visuomenė — vėliau arba niekada.",
  "read_4": "<strong>Jis niekada nesikeičia savaime.</strong> Žingsnis keičiasi tik tada, kai pridedamas ir peržiūrimas šaltinis. Vien antraštės jo nepajudina.",
  "short_h": "Ko jis negali",
  "short": "Jis negali iš anksto įspėti apie trumpą, ribotą veiksmą. Kryme 2014 m. nuo paskatą davusio įvykio iki tol, kol ginkluoti vyrai be skiriamųjų ženklų užėmė parlamentą, praėjo penkios dienos, o žingsnis, atskyręs karą nuo ne karo, buvo pats puolimas. Prieš 2022 m. invaziją į Ukrainą skiriamieji žingsniai pasirodė maždaug prieš šešias savaites. Staigiems įvykiams skirti šio projekto tiesioginiai įspėjimai, o ne šis puslapis.",
  "reviewed": "Paskutinį kartą peržiūrėta", "stale": "Neperžiūrėta daugiau nei {d} d. — laikykite tai pasenusiu.",
  "loading": "Įkeliama…",
  "error": "Šiuo metu nepavyko įkelti laiptų. Tai nėra signalas „viskas gerai“ — duomenys tiesiog nepasiekiami.",
  "gates_h": "Kas keičia kiekvieno žingsnio reikšmę",
  "gates_p": "Dvi sąlygos yra už laiptų ribų. Estijos, Lietuvos ir Danijos žvalgybos tarnybos Rusijos gebėjimą veikti prieš Baltijos šalis sieja su abiem. Paliaubos Ukrainoje, pagal jų pačių logiką, sutrumpintų terminus — nors atrodys kaip gera žinia.",
  "stages_h": "Laiptai",
  "assess_h": "Ką sako žvalgybos tarnybos",
  "assess_p": "Cituojama, ne sujungiama. Jos skiriasi, ir tas skirtumas svarbus: nė viena nesitiki didelio karo artimiausiu metu; Danija įspėja apie ribotą puolimą.",
  "method_h": "Metodas",
  "method": "Žingsniai paimti iš datuotų trijų karų chronologijų ir patikrinti su šešiomis krizėmis, kurios netapo karu. Žingsnis laikomas žengtu tik turint viešą šaltinį. Sąrašas sąmoningai nekeičiamas: jis užrašytas prieš sužinant, kuo tai baigsis, todėl jo negalima pritaikyti prie įvykių. Pagrindas: Cynthia Grabo, <em>Anticipating Surprise</em> (2002), apie požymius ir įspėjimą.",
  "sources_en": "Šaltinių pavadinimai ir pastabos pateikiami anglų kalba.",
  "status": {"present": "Yra", "partial": "Iš dalies", "not_reported": "Viešuose šaltiniuose nepranešta"},
  "trend": {"rising": "auga", "steady": "stabilu", "falling": "mažėja"},
  "sep": "vyko prieš karus, ne kontrolinėse krizėse",
  "no_source": "Viešo šaltinio dar nėra.",
  "back": "← Atgal į pagrindinį puslapį",
  "foot": "Baltic Signal Monitor yra nepriklausomas, asmeniškai sukurtas stebėsenos įrankis — ne oficialus vyriausybės, NATO ar žvalgybos šaltinis ir su jais nesusijęs.",
  "foot_sec": "Radote saugumo problemą?", "foot_fund": "Finansavimas", "foot_priv": "Privatumas",
  "noscript": "Kad būtų parodyti laiptai, šiam puslapiui reikia JavaScript.",
  "stages": {"A": "Fonas", "B": "Spaudimas", "C": "Prievartinė diplomatija", "D": "Karinis pasirengimas", "E": "Neišvengiama"},
  "horizons": {"A": "metai", "B": "mėnesiai–metai", "C": "mėnesiai", "D": "savaitės–mėnesiai", "E": "dienos–savaitės"},
  "gates": {"G1": "Rusijos pajėgos įsitraukusios Ukrainoje", "G2": "Rusijos požiūris į NATO vienybę ir JAV įsipareigojimą"},
  "steps": {
    "A1": "Taikinio istorijos ar valstybingumo neigimas",
    "A2": "„Tėvynainių gynimo“ teiginiai ir teisiniai įrankiai tam",
    "A3": "Nuolatinis pajėgų plėtimas prie sienos",
    "B1": "Sabotažas ir hibridinė kampanija",
    "B2": "Sienos ir oro erdvės zondavimas, ginčai dėl sienos ženklų",
    "B3": "Migracija kaip ginklas",
    "B4": "Elektroninė kova (GPS slopinimas ir klastojimas)",
    "C1": "Oficialūs reikalavimai ar ultimatumas taikiniui ar jo aljansui",
    "C2": "Teisinio ar humanitarinio pagrindo intervencijai kūrimas",
    "D1": "Kovinių pajėgų telkimas prie taikinio virš pratybų normų",
    "D2": "Pratybos, kurios nesibaigia; daliniai lieka",
    "D3": "Kovinis aprūpinimas perkeltas į priekį (kraujas, lauko ligoninės, kuras)",
    "D4": "Mobilizacija ar rezervistų šaukimas",
    "E1": "Užsienio ambasadoms ar piliečiams liepiama išvykti",
    "E2": "Preteksto kūrimas: netikra vėliava, „evakuacijos“, pripažinimas",
    "E3": "Destruktyvios kibernetinės atakos prieš valstybės ar kritines sistemas",
    "E4": "Pajėgos be skiriamųjų ženklų užima objektus",
  },
},
"et": {
  "title": "Tee sõjani — Baltic Signal Monitor",
  "sum_label": "Lühidalt",
  "warn_label": "Sõja hoiatusmärgid",
  "warn_of": "nähtud {n} / {t}",
  "warn_partly": "{p} osaliselt",
  "warn_note": "Varem ilmnesid need kuus märki ainult enne päris sõda. See on loendus, mitte prognoos.",
  "big_C": "Sõjaks valmistumisest pole teateid.",
  "big_D": "Teatatud on mõningasest sõjaks valmistumisest.",
  "big_E": "Teatatud on rünnaku märkidest.",
  "big_stale": "Ammu kontrollimata.",
  "big_fail": "Laadimine ebaõnnestus.",
  "act_C": "",
  "act_D": "Ära paanitse. Jälgi ametlikke uudiseid.",
  "act_E": "Järgi ametlikke juhiseid.",
  "act_stale": "Ära looda sellele lehele.",
  "act_fail": "See ei tähenda, et kõik on korras.",
  "test_tag": "Testversioon — võib eksida.",
  "sum_h_C": "Venemaa avaldab Balti riikidele survet, kuid sõjaks valmistumisest pole teatatud.",
  "sum_h_D": "On teatatud mõningasest sõjalisest ettevalmistusest. Varem on seda juhtunud ka ilma sõjata.",
  "sum_h_E": "On teatatud mõnest tunnusest, mis varem ilmnesid vahetult enne sõdu.",
  "sum_m_C": "Miski sellel lehel ei nõua täna tegutsemist. See leht muutub aeglaselt, kuude jooksul. Äkilistest sündmustest annavad teada selle projekti hoiatused, mitte see leht.",
  "sum_m_D": "Paanikaks pole põhjust, kuid jälgi oma valitsuse ametlikke teateid.",
  "sum_m_E": "Järgi oma valitsuse ametlikke juhiseid. Selle projekti hoiatused annavad teada, mis toimub.",
  "row1": "Ähvardused ja surve",
  "row2": "Sõjavägi valmistub sõjaks",
  "row3": "Märgid, et rünnak on lähedal",
  "val_yes": "Toimub praegu",
  "val_partly": "Osaliselt",
  "val_none": "Pole teatatud",
  "val_some": "Mõned märgid",
  "val_rep": "Teatatud",
  "sum_stale": "Seda kokkuvõtet pole ammu kontrollitud ja see võib olla vale. Ära looda sellele — jälgi ametlikke uudiseid.",
  "safety": "See ei ole hädaabiteenus. <strong>Hädaolukorras helista 112.</strong> Ametlikud hoiatused: Eesti <a href=\"https://www.kriis.ee\" target=\"_blank\" rel=\"noopener\">kriis.ee</a>, Läti <a href=\"https://www.vugd.gov.lv\" target=\"_blank\" rel=\"noopener\">vugd.gov.lv</a>, Leedu <a href=\"https://lt72.lt\" target=\"_blank\" rel=\"noopener\">lt72.lt</a>, Soome <a href=\"https://112.fi\" target=\"_blank\" rel=\"noopener\">112.fi</a>, Poola <a href=\"https://www.gov.pl/web/rcb\" target=\"_blank\" rel=\"noopener\">gov.pl/web/rcb</a>.",
  "details_h": "Üksikasjad",
  "desc": "Milliseid samme, mis eelnesid Venemaa kolmele viimasele sõjale, on Balti riikide vastu juba astutud. Testimisel ja arendamisel. Ei ole prognoos.",
  "nav_method": "Meetod", "nav_map": "Kaart", "nav_ladder": "Redel (test)", "nav_status": "Olek", "nav_faq": "KKK",
  "eyebrow": "Eskalatsiooniredel · testimisel ja arendamisel",
  "h1": "Tee sõjani: milliseid samme on astutud",
  "lede": "Sõjad ei alga tühjalt kohalt. Venemaa kolmele viimasele sõjale — Gruusia 2008, Krimm 2014, Ukraina 2022 — eelnes äratuntav sammude jada. See leht loetleb need sammud üks kord, kindlas järjekorras, ja näitab, milliseid neist on astutud Eesti, Läti ja Leedu vastu, iga sammu juures allikaga.",
  "testing": "<strong>Testimisel ja arendamisel.</strong> See osa on uus ja katseline. See võib olla puudulik või ekslik, selle sõnastus ja ülesehitus võivad ette teatamata muutuda ning seda pole veel kuude pikkuse tegeliku kasutusega kontrollitud. Ära tee otsuseid ainult selle põhjal.",
  "read_h": "Kuidas seda lugeda",
  "read_1": "<strong>See ei ole prognoos ega tõenäosus.</strong> Venemaa pole kunagi rünnanud NATO riiki, seega pole millegagi arvu kalibreerida. Seepärast pole siin punkte ega protsente. Ainus arv, „sõja hoiatusmärgid“, loeb ainult, millised kuuest ◆-ga märgitud sammust on toimunud; see ei ole sõja tõenäosus.",
  "read_2": "<strong>Enamik samme toimus ka kriisides, millest sõda ei saanud</strong> (2021. aasta kevadine vägede koondamine Ukraina lähedale, Zapadi õppused, 2021. aasta Valgevene piirikriis, Narva poid, 2025. aasta MiG-31 sissetung). Need sammud kirjeldavad üldist õhkkonda. Ainult märgiga <span class=\"sep-mark\">◆</span> sammud eelnesid sõdadele, aga mitte neile kriisidele.",
  "read_3": "<strong>„Pole teatatud“ ei tähenda „ei toimu“.</strong> Sõjalist ettevalmistust näevad esimesena luureteenistused, avalikkus hiljem või mitte kunagi.",
  "read_4": "<strong>See ei muutu kunagi iseenesest.</strong> Samm muutub ainult siis, kui allikas lisatakse ja üle vaadatakse. Pealkirjad üksi seda ei liiguta.",
  "short_h": "Mida see ei suuda",
  "short": "See ei suuda varakult hoiatada lühikese, piiratud tegevuse eest. Krimmis 2014. aastal möödus vallandavast sündmusest kuni hetkeni, mil eraldusmärkideta relvastatud mehed parlamendi hõivasid, viis päeva, ja samm, mis eristas sõda mittesõjast, oli rünnak ise. Enne 2022. aasta sissetungi Ukrainasse ilmnesid eristavad sammud umbes kuus nädalat varem. Äkiliste sündmuste jaoks on selle projekti reaalajas hoiatused, mitte see leht.",
  "reviewed": "Viimati üle vaadatud", "stale": "Pole üle vaadatud üle {d} päeva — pea seda aegunuks.",
  "loading": "Laadimine…",
  "error": "Redelit ei õnnestunud praegu laadida. See ei ole „kõik korras“ märguanne — andmed lihtsalt pole kättesaadavad.",
  "gates_h": "Mis muudab iga sammu tähendust",
  "gates_p": "Kaks tingimust on väljaspool redelit. Eesti, Leedu ja Taani luureteenistused seovad Venemaa võime Balti riikide vastu tegutseda mõlemaga. Relvarahu Ukrainas lühendaks nende enda loogika järgi tähtaegu — kuigi see paistab hea uudisena.",
  "stages_h": "Redel",
  "assess_h": "Mida ütlevad luureteenistused",
  "assess_p": "Tsiteeritud, mitte kokku sulatatud. Need erinevad ja erinevus on oluline: keegi ei oota suurt sõda lähiajal; Taani hoiatab piiratud rünnaku eest.",
  "method_h": "Meetod",
  "method": "Sammud on võetud kolme sõja dateeritud kronoloogiatest ja kontrollitud kuue kriisi vastu, millest sõda ei saanud. Samm loetakse astutuks ainult avaliku allikaga. Nimekiri on meelega muutumatu: see pandi kirja enne, kui teame, kuidas see lõpeb, seega ei saa seda sündmustele kohandada. Taust: Cynthia Grabo, <em>Anticipating Surprise</em> (2002), tunnustest ja hoiatamisest.",
  "sources_en": "Allikate pealkirjad ja märkused on inglise keeles.",
  "status": {"present": "On", "partial": "Osaliselt", "not_reported": "Avalikes allikates pole teatatud"},
  "trend": {"rising": "kasvab", "steady": "püsiv", "falling": "väheneb"},
  "sep": "eelnes sõdadele, mitte kontrollkriisidele",
  "no_source": "Avalikku allikat veel pole.",
  "back": "← Tagasi avalehele",
  "foot": "Baltic Signal Monitor on sõltumatu, isiklikult loodud seiretööriist — mitte valitsuse, NATO ega luure ametlik allikas ega nendega seotud.",
  "foot_sec": "Leidsid turvaprobleemi?", "foot_fund": "Rahastus", "foot_priv": "Privaatsus",
  "noscript": "Redeli näitamiseks vajab see leht JavaScripti.",
  "stages": {"A": "Taust", "B": "Surve", "C": "Sunnidiplomaatia", "D": "Sõjaline ettevalmistus", "E": "Vahetu"},
  "horizons": {"A": "aastad", "B": "kuud kuni aastad", "C": "kuud", "D": "nädalad kuni kuud", "E": "päevad kuni nädalad"},
  "gates": {"G1": "Venemaa väed seotud Ukrainas", "G2": "Venemaa arusaam NATO ühtsusest ja USA pühendumusest"},
  "steps": {
    "A1": "Sihtriigi ajaloo või riikluse eitamine",
    "A2": "„Kaasmaalaste kaitse“ väited ja selle õiguslikud tööriistad",
    "A3": "Alaline vägede väljaehitamine piiri lähedal",
    "B1": "Sabotaaž ja hübriidkampaania",
    "B2": "Piiri ja õhuruumi kombamine, vaidlused piirimärkide üle",
    "B3": "Ränne relvana",
    "B4": "Elektrooniline sõda (GPS-i segamine ja võltsimine)",
    "C1": "Ametlikud nõudmised või ultimaatum sihtriigile või selle liidule",
    "C2": "Õigusliku või humanitaarse põhjenduse loomine sekkumiseks",
    "D1": "Lahinguvägede koondamine sihtmärgi lähedale üle õppuste normi",
    "D2": "Õppus, mis ei lõpe; üksused jäävad",
    "D3": "Lahingu varustamine viidud ette (veri, välihaiglad, kütus)",
    "D4": "Mobilisatsioon või reservväelaste kutsumine",
    "E1": "Välissaatkondadel või kodanikel kästakse lahkuda",
    "E2": "Ettekäände loomine: valelipp, „evakuatsioonid“, tunnustamine",
    "E3": "Hävitavad küberrünnakud riigi või elutähtsate süsteemide vastu",
    "E4": "Eraldusmärkideta väed hõivavad objekte",
  },
},
"ru": {
  "title": "Путь к войне — Baltic Signal Monitor",
  "sum_label": "Коротко",
  "warn_label": "Признаки приближения войны",
  "warn_of": "замечено {n} из {t}",
  "warn_partly": "{p} частично",
  "warn_note": "В прошлом эти шесть признаков появлялись только перед настоящей войной. Это подсчёт, а не прогноз.",
  "big_C": "О подготовке к войне не сообщалось.",
  "big_D": "Сообщалось о некоторой подготовке к войне.",
  "big_E": "Сообщалось о признаках нападения.",
  "big_stale": "Давно не проверялось.",
  "big_fail": "Не удалось загрузить.",
  "act_C": "",
  "act_D": "Без паники. Следите за официальными новостями.",
  "act_E": "Выполняйте официальные указания.",
  "act_stale": "Не полагайтесь на эту страницу.",
  "act_fail": "Это не значит, что всё в порядке.",
  "test_tag": "Тестовая версия — может ошибаться.",
  "sum_h_C": "Россия оказывает давление на страны Балтии, но о подготовке к войне не сообщалось.",
  "sum_h_D": "Сообщалось о некоторой военной подготовке. В прошлом такое бывало и без войны.",
  "sum_h_E": "Сообщалось о некоторых признаках, которые в прошлом появлялись незадолго до войн.",
  "sum_m_C": "Ничто на этой странице сегодня не требует действий. Эта страница меняется медленно, месяцами. О внезапных событиях сообщают предупреждения этого проекта, а не эта страница.",
  "sum_m_D": "Нет причин для паники, но следи за официальными новостями своего правительства.",
  "sum_m_E": "Следуй официальным указаниям своего правительства. Предупреждения этого проекта сообщают, что происходит.",
  "row1": "Угрозы и давление",
  "row2": "Армия готовится к войне",
  "row3": "Признаки, что нападение близко",
  "val_yes": "Происходит сейчас",
  "val_partly": "Частично",
  "val_none": "Не сообщалось",
  "val_some": "Некоторые признаки",
  "val_rep": "Сообщалось",
  "sum_stale": "Эту сводку давно не проверяли, и она может быть неверной. Не полагайтесь на неё — следите за официальными новостями.",
  "safety": "Это не экстренная служба. <strong>В экстренной ситуации звоните 112.</strong> Официальные предупреждения: Эстония <a href=\"https://www.kriis.ee/en\" target=\"_blank\" rel=\"noopener\">kriis.ee</a>, Латвия <a href=\"https://www.vugd.gov.lv\" target=\"_blank\" rel=\"noopener\">vugd.gov.lv</a>, Литва <a href=\"https://lt72.lt\" target=\"_blank\" rel=\"noopener\">lt72.lt</a>, Финляндия <a href=\"https://112.fi\" target=\"_blank\" rel=\"noopener\">112.fi</a>, Польша <a href=\"https://www.gov.pl/web/rcb\" target=\"_blank\" rel=\"noopener\">gov.pl/web/rcb</a>.",
  "details_h": "Подробнее",
  "desc": "Какие из шагов, предшествовавших трём последним войнам России, уже сделаны против стран Балтии. В тестировании и разработке. Не прогноз.",
  "nav_method": "Метод", "nav_map": "Карта", "nav_ladder": "Лестница (тест)", "nav_status": "Статус", "nav_faq": "Вопросы",
  "eyebrow": "Лестница эскалации · в тестировании и разработке",
  "h1": "Путь к войне: какие шаги уже сделаны",
  "lede": "Войны не начинаются на пустом месте. Трём последним войнам России — Грузия 2008, Крым 2014, Украина 2022 — предшествовала узнаваемая последовательность шагов. Эта страница один раз, в неизменном порядке перечисляет эти шаги и показывает, какие из них сделаны против Эстонии, Латвии и Литвы, с источником для каждого.",
  "testing": "<strong>В тестировании и разработке.</strong> Этот раздел новый и экспериментальный. Он может быть неполным или ошибочным, его формулировки и структура могут меняться без предупреждения, и он ещё не проверен месяцами реального использования. Не принимай решений только на его основе.",
  "read_h": "Как это читать",
  "read_1": "<strong>Это не прогноз и не вероятность.</strong> Россия никогда не нападала на государство НАТО, поэтому не с чем откалибровать число. Поэтому здесь нет ни баллов, ни процентов. Единственное число, «признаки приближения войны», лишь считает, какие из шести шагов, отмеченных ◆, произошли; это не вероятность войны.",
  "read_2": "<strong>Большинство шагов происходило и в кризисах, которые не стали войной</strong> (весеннее стягивание войск к Украине в 2021 году, учения «Запад», пограничный кризис с Беларусью в 2021 году, буи на Нарве, залёт МиГ-31 в 2025 году). Эти шаги описывают общий фон. Только шаги, отмеченные <span class=\"sep-mark\">◆</span>, были перед войнами, но не в тех кризисах.",
  "read_3": "<strong>«Не сообщалось» не значит «не происходит».</strong> Военную подготовку первыми видят спецслужбы, общество — позже или никогда.",
  "read_4": "<strong>Она никогда не меняется сама.</strong> Шаг меняется только тогда, когда добавлен и проверен источник. Одни заголовки её не сдвигают.",
  "short_h": "Чего она не может",
  "short": "Она не может заранее предупредить о коротком, ограниченном действии. В Крыму в 2014 году от события-триггера до захвата парламента вооружёнными людьми без опознавательных знаков прошло пять дней, и шагом, отличавшим войну от не-войны, было само нападение. Перед вторжением в Украину в 2022 году отличающие шаги появились примерно за шесть недель. Для внезапных событий существуют живые предупреждения этого проекта, а не эта страница.",
  "reviewed": "Последняя проверка", "stale": "Не проверялось более {d} дней — считай это устаревшим.",
  "loading": "Загрузка…",
  "error": "Сейчас не удалось загрузить лестницу. Это не сигнал «всё в порядке» — данные просто недоступны.",
  "gates_h": "Что меняет смысл каждого шага",
  "gates_p": "Два условия находятся вне лестницы. Спецслужбы Эстонии, Литвы и Дании связывают способность России действовать против Балтии с обоими. Прекращение огня в Украине, по их же логике, сократило бы сроки — хотя будет выглядеть как хорошая новость.",
  "stages_h": "Лестница",
  "assess_h": "Что говорят спецслужбы",
  "assess_p": "Цитаты, а не сводка. Они расходятся, и это расхождение важно: никто не ждёт большой войны в ближайшее время; Дания предупреждает об ограниченном нападении.",
  "method_h": "Метод",
  "method": "Шаги взяты из датированных хронологий трёх войн и проверены на шести кризисах, которые не стали войной. Шаг считается сделанным только при наличии публичного источника. Список намеренно неизменен: он записан до того, как мы знаем, чем всё закончится, поэтому его нельзя подогнать под события. Основа: Cynthia Grabo, <em>Anticipating Surprise</em> (2002), о признаках и предупреждении.",
  "sources_en": "Названия источников и примечания — на английском языке.",
  "status": {"present": "Есть", "partial": "Частично", "not_reported": "В публичных источниках не сообщалось"},
  "trend": {"rising": "растёт", "steady": "стабильно", "falling": "снижается"},
  "sep": "был перед войнами, не в контрольных кризисах",
  "no_source": "Публичного источника пока нет.",
  "back": "← Назад на главную",
  "foot": "Baltic Signal Monitor — независимый, созданный частным лицом инструмент мониторинга, не официальный источник правительства, НАТО или разведки и не связан с ними.",
  "foot_sec": "Нашёл проблему безопасности?", "foot_fund": "Финансирование", "foot_priv": "Приватность",
  "noscript": "Чтобы показать лестницу, этой странице нужен JavaScript.",
  "stages": {"A": "Фон", "B": "Давление", "C": "Принудительная дипломатия", "D": "Военная подготовка", "E": "Непосредственно"},
  "horizons": {"A": "годы", "B": "месяцы–годы", "C": "месяцы", "D": "недели–месяцы", "E": "дни–недели"},
  "gates": {"G1": "Силы России задействованы в Украине", "G2": "Взгляд России на единство НАТО и обязательства США"},
  "steps": {
    "A1": "Отрицание истории или государственности цели",
    "A2": "Заявления о «защите соотечественников» и правовые инструменты для неё",
    "A3": "Постоянное наращивание сил у границы",
    "B1": "Саботаж и гибридная кампания",
    "B2": "Прощупывание границы и воздушного пространства, споры о пограничных знаках",
    "B3": "Миграция как оружие",
    "B4": "Радиоэлектронная борьба (глушение и подмена GPS)",
    "C1": "Официальные требования или ультиматум цели или её альянсу",
    "C2": "Создание правового или гуманитарного обоснования для вмешательства",
    "D1": "Сосредоточение боевых сил у цели сверх норм учений",
    "D2": "Учения, которые не заканчиваются; части остаются",
    "D3": "Боевое обеспечение выдвинуто вперёд (кровь, полевые госпитали, топливо)",
    "D4": "Мобилизация или призыв резервистов",
    "E1": "Иностранным посольствам или гражданам велят уехать",
    "E2": "Создание повода: ложный флаг, «эвакуации», признание",
    "E3": "Разрушительные кибератаки на государственные или критические системы",
    "E4": "Силы без опознавательных знаков захватывают объекты",
  },
},
}

PREFIX = {"en": "", "et": "/et", "lv": "/lv", "lt": "/lt", "ru": "/ru"}
# The main page's anchors live on each language's own front page.
HOME = {"en": "/", "et": "/et/", "lv": "/lv/", "lt": "/lt/", "ru": "/ru/"}

PAGE = """<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8">
{csp_tag}
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="https://balticsignalmonitor.com{prefix}/ladder/">
<link rel="icon" href="/favicon.ico?v=3" sizes="48x48">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png?v=3">
<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16.png?v=3">
<link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png?v=2">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png?v=2">
<link rel="alternate" hreflang="en" href="https://balticsignalmonitor.com/ladder/">
<link rel="alternate" hreflang="et" href="https://balticsignalmonitor.com/et/ladder/">
<link rel="alternate" hreflang="lv" href="https://balticsignalmonitor.com/lv/ladder/">
<link rel="alternate" hreflang="lt" href="https://balticsignalmonitor.com/lt/ladder/">
<link rel="alternate" hreflang="ru" href="https://balticsignalmonitor.com/ru/ladder/">
<link rel="alternate" hreflang="x-default" href="https://balticsignalmonitor.com/ladder/">
<meta name="theme-color" content="#0B0F14">
<!-- noindex while under testing: a page about the road to war should not
     be what a search engine shows first until it has been run for months. -->
<meta name="robots" content="noindex, follow">
<link rel="preload" href="/fonts/IBMPlexSans-normal-400-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/fonts.css">
<style>
  :root {{
    color-scheme: dark;
    --fs-xs: 11.5px; --fs-sm: 12.5px; --fs-md: 13.5px; --fs-base: 15px; --fs-lg: 17px; --fs-xl: 20px;
    --ink: #0B0F14; --ink-text: #E7EDF3; --ink-dim: #93A1AF; --border: #1E2831;
    --card: #111820; --accent: #4E9DAE; --mono: #0A1017;
    --amber: #D9A441; --amber-bg: #2A2112; --test: #C9A227; --test-bg: #221D0C;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: var(--ink); color: var(--ink-text);
    font-family: "IBM Plex Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    line-height: 1.6; -webkit-font-smoothing: antialiased; }}
  .serif {{ font-family: "Source Serif 4", "Iowan Old Style", Georgia, serif; }}
  .wrap {{ max-width: 760px; margin: 0 auto; padding: 0 20px; }}
  a {{ color: var(--accent); overflow-wrap: anywhere; }}
  :focus-visible {{ outline: 2px solid var(--accent); outline-offset: 3px; }}
  header.site {{ border-bottom: 1px solid var(--border); padding: 18px 0; }}
  header.site .wrap {{ display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px; }}
  a.wordmark {{ color: inherit; text-decoration: none; display: inline-flex; align-items: center; gap: 8px; font-size: var(--fs-lg); font-weight: 600; }}
  a.wordmark .serif {{ font-style: italic; }}
  nav.top {{ display: flex; gap: 20px; align-items: baseline; flex-wrap: wrap; }}
  nav.top a {{ color: var(--ink-dim); text-decoration: none; font-size: var(--fs-md); }}
  /* Tap targets: under the 24px minimum on a phone (WCAG 2.5.8). */
  nav.top > a {{ padding: 4px 0; }}
  .lang-switch a {{ padding: 6px 4px; }}
  .lang-switch {{ font-size: var(--fs-sm); color: var(--ink-dim); }}
  .lang-switch a.active {{ color: var(--ink-text); font-weight: 700; }}
  main {{ padding: 40px 0 40px; }}
  .eyebrow {{ font-size: var(--fs-sm); letter-spacing: 0.12em; text-transform: uppercase; color: var(--test); font-weight: 600; margin: 0 0 12px; }}
  h1 {{ font-size: clamp(24px, 4vw, 34px); margin: 0 0 16px; letter-spacing: -0.01em; }}
  h2 {{ font-size: var(--fs-xl); margin: 40px 0 10px; }}
  p, li {{ color: var(--ink-dim); font-size: var(--fs-base); }}
  p {{ margin: 0 0 14px; max-width: 66ch; }}
  p.lede {{ color: var(--ink-text); font-size: var(--fs-lg); }}
  strong {{ color: var(--ink-text); }}
  .testing {{ background: var(--test-bg); border: 1px solid var(--test); border-radius: 4px; padding: 14px 18px; margin: 20px 0; }}
  .testing p {{ margin: 0; color: var(--ink-text); }}
  .card {{ background: var(--mono); border: 1px solid var(--border); border-radius: 4px; padding: 16px 20px; margin: 20px 0; }}
  .card p {{ margin: 0; }}
  ul.read {{ padding-left: 20px; max-width: 66ch; }}
  ul.read li {{ margin: 0 0 10px; }}
  .sep-mark {{ color: var(--amber); }}
  .meta {{ font-size: var(--fs-sm); color: var(--ink-dim); margin: 24px 0 0; }}
  .stale {{ color: var(--amber); }}
  .stage {{ border-top: 1px solid var(--border); padding: 18px 0 6px; }}
  .stage-head {{ display: flex; gap: 10px; align-items: baseline; flex-wrap: wrap; margin: 0 0 8px; }}
  .stage-head .sid {{ font-family: ui-monospace, Menlo, monospace; color: var(--ink-dim); }}
  .stage-head .name {{ font-weight: 600; font-size: var(--fs-lg); }}
  .stage-head .hz {{ font-size: var(--fs-sm); color: var(--ink-dim); }}
  .step {{ background: var(--card); border: 1px solid var(--border); border-radius: 4px; padding: 12px 14px; margin: 8px 0; }}
  .step-top {{ display: flex; justify-content: space-between; gap: 10px; flex-wrap: wrap; align-items: baseline; }}
  .step-name {{ color: var(--ink-text); font-size: var(--fs-base); }}
  .step-name .id {{ font-family: ui-monospace, Menlo, monospace; color: var(--ink-dim); margin-right: 6px; font-size: var(--fs-sm); }}
  .chip {{ font-size: var(--fs-xs); border-radius: 3px; padding: 2px 8px; white-space: nowrap; border: 1px solid var(--border); color: var(--ink-dim); }}
  .chip.present {{ color: var(--amber); background: var(--amber-bg); border-color: #5A4520; }}
  .chip.partial {{ color: #CDB27A; border-color: #4A3D24; }}
  .sepline {{ font-size: var(--fs-xs); color: var(--amber); margin: 4px 0 0; }}
  .note {{ font-size: var(--fs-sm); margin: 6px 0 0; }}
  ul.ev {{ margin: 6px 0 0; padding-left: 18px; }}
  ul.ev li {{ font-size: var(--fs-sm); margin: 2px 0; }}
  .gate, .assess {{ background: var(--card); border: 1px solid var(--border); border-radius: 4px; padding: 12px 14px; margin: 8px 0; }}
  .gate .name, .assess .name {{ color: var(--ink-text); font-weight: 600; }}
  .error {{ border: 1px solid var(--amber); background: var(--amber-bg); color: var(--ink-text); border-radius: 4px; padding: 14px 18px; }}
  .glance {{ border: 2px solid var(--border); background: var(--card); border-radius: 8px; padding: 22px 22px 18px; margin: 20px 0 16px; }}
  .glance p {{ max-width: none; }}
  .glance .big {{ color: var(--ink-text); font-size: 30px; line-height: 1.25; font-weight: 700; margin: 0 0 12px; }}
  .glance .steps {{ list-style: none; margin: 4px 0 6px; padding: 0; }}
  .glance .steps li {{ position: relative; display: flex; align-items: flex-start; gap: 14px; padding: 0 0 18px; }}
  .glance .steps li:not(:last-child)::after {{ content: ""; position: absolute; left: 16px; top: 36px; bottom: 2px; width: 2px; background: var(--border); }}
  .glance .steps .dot {{ flex: 0 0 34px; height: 34px; border-radius: 50%; border: 2px solid var(--ink-dim); color: var(--ink-dim); display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 17px; box-sizing: border-box; }}
  .glance .steps li.on .dot {{ background: var(--amber); border-color: var(--amber); color: #0B0F14; }}
  .glance .steps .txt {{ display: flex; flex-direction: column; font-size: 20px; line-height: 1.3; padding-top: 3px; }}
  .glance .steps strong {{ color: var(--ink-text); font-weight: 700; }}
  .glance .steps .v {{ color: var(--ink-dim); font-weight: 400; font-size: 19px; }}
  .glance .steps li.on .v {{ color: var(--amber); }}
  .glance .warnsteps {{ border-top: 1px solid var(--border); padding: 14px 0 4px; margin: 0; }}
  .glance .warnsteps .w {{ font-size: 20px; color: var(--ink-text); margin: 0 0 6px; }}
  .glance .sixdots {{ font-size: 19px; color: var(--ink-text); margin: 0 0 6px; }}
  .glance .sixdots .d {{ display: inline-block; width: 16px; height: 16px; border-radius: 50%; border: 2px solid var(--ink-dim); margin-right: 5px; vertical-align: -2px; box-sizing: border-box; }}
  .glance .sixdots .d.on {{ background: var(--amber); border-color: var(--amber); }}
  .glance .sixdots .d.part {{ border-color: var(--amber); background: linear-gradient(90deg, var(--amber) 50%, transparent 50%); }}
  .glance .sixdots .n {{ white-space: nowrap; }}
  .glance .sixdots .n.on {{ color: var(--amber); }}
  .glance .warnsteps .note {{ font-size: 16px; color: var(--ink-dim); margin: 0 0 12px; }}
  .glance .act {{ color: var(--ink-text); font-size: 23px; line-height: 1.35; font-weight: 600; margin: 0 0 16px; }}
  .glance .tag {{ color: var(--amber); font-size: 17px; margin: 0; }}
  .summary {{ border: 1px solid var(--border); background: var(--card); border-radius: 6px; padding: 20px 22px; margin: 20px 0 8px; }}
  .summary .label {{ font-size: var(--fs-sm); letter-spacing: 0.12em; text-transform: uppercase; color: var(--ink-dim); margin: 0 0 8px; }}
  .summary .headline {{ color: var(--ink-text); font-size: 21px; line-height: 1.4; font-weight: 600; margin: 0 0 14px; max-width: none; }}
  .summary .rows {{ margin: 0 0 14px; }}
  .summary .row {{ display: flex; justify-content: space-between; gap: 12px; flex-wrap: wrap; padding: 10px 0; border-top: 1px solid var(--border); font-size: 17px; }}
  .summary .row .k {{ color: var(--ink-text); }}
  .summary .row .v {{ font-weight: 700; color: var(--ink-text); }}
  .summary .row .v.on {{ color: var(--amber); }}
  .summary .meaning {{ color: var(--ink-text); font-size: 17px; margin: 0 0 12px; max-width: none; }}
  .summary .safety {{ font-size: var(--fs-base); margin: 0; max-width: none; }}
  .summary .stale {{ font-size: var(--fs-base); }}
  .back {{ display: inline-block; margin-top: 24px; }}
  footer {{ padding: 32px 0 64px; border-top: 1px solid var(--border); margin-top: 24px; }}
  footer p {{ font-size: var(--fs-md); }}
</style>
</head>
<body>
<header class="site">
  <div class="wrap">
    <a class="wordmark" href="{home}" aria-label="Baltic Signal Monitor"><img src="/brand/logo-small.svg" width="26" height="26" alt=""><span><span class="serif">Baltic</span> Signal Monitor</span></a>
    <nav class="top">
      <a href="{home}#how">{nav_method}</a>
      <a href="{home}#status">{nav_status}</a>
      <a href="{prefix}/map/">{nav_map}</a>
      <a href="{home}ladder/" class="active">{nav_ladder}</a>
      <a href="{home}#faq">{nav_faq}</a>
      <span class="lang-switch">{langs}</span>
    </nav>
  </div>
</header>
<main class="wrap">
  <p class="eyebrow">{eyebrow}</p>
  <h1>{h1}</h1>
  <!-- The glance box comes FIRST and holds almost nothing (the owner,
       2026-12-10: seniors read only the big text, and less than a child
       does). One answer, one thing to do, 112, and a one-line test tag so
       the "under testing" warning is still seen by someone who reads
       nothing else. The full testing text and everything else follow. -->
  <div class="glance" id="summary" aria-live="polite">
    <p class="big" id="sum-big">{loading}</p>
    <!-- What to do sits right under the answer: in long languages (RU)
         the whole box no longer fits one phone screen, and these two
         lines are the ones a senior must see without scrolling. -->
    <p class="act" id="sum-act" hidden></p>
    <!-- The three points as a small ladder (the owner, 2026-12-10: "more
         eye catching and self-explanatory ... more human like"). Numbered
         circles joined by a line, filled amber when that step is
         happening, so the reader sees how far up before reading a word.
         Step names bold, answers plain (the owner's request). Same
         statuses as the full ladder below, grouped A–C / D / E. -->
    <ol class="steps" id="sum-rows" hidden>
      <li id="st1"><span class="dot" aria-hidden="true">1</span><span class="txt"><strong>{row1}</strong><span class="v" id="sum-r1"></span></span></li>
      <li id="st2"><span class="dot" aria-hidden="true">2</span><span class="txt"><strong>{row2}</strong><span class="v" id="sum-r2"></span></span></li>
      <li id="st3"><span class="dot" aria-hidden="true">3</span><span class="txt"><strong>{row3}</strong><span class="v" id="sum-r3"></span></span></li>
    </ol>
    <div class="warnsteps" id="sum-warn" hidden>
      <p class="w"><strong>{warn_label}</strong></p>
      <p class="sixdots"><span id="sum-warn-dots" aria-hidden="true"></span> <span class="n" id="sum-warn-n"></span></p>
      <p class="note">{warn_note}</p>
    </div>
    <!-- No "call 112" here (the owner, 2026-12-10). Read top to bottom,
         "Nothing new to do. Emergency: call 112" looks like a sequence of
         instructions, and a literal reader may phone 112 because a website
         said so. 112 is unrelated to what this page measures; the "not an
         emergency service" sentence lives in the details below. -->
    <p class="tag">{test_tag}</p>
  </div>

  <div class="testing" id="testing-banner"><p>{testing}</p></div>

  <h2>{details_h}</h2>
  <div class="summary" id="summary-more">
    <p class="headline" id="sum-headline" hidden></p>
    <p class="meaning" id="sum-meaning" hidden></p>
    <p class="safety">{safety}</p>
  </div>

  <p class="lede">{lede}</p>

  <h2>{read_h}</h2>
  <ul class="read">
    <li>{read_1}</li>
    <li>{read_2}</li>
    <li>{read_3}</li>
    <li>{read_4}</li>
  </ul>

  <div class="card" id="short-road"><p><strong>{short_h}.</strong> {short}</p></div>

  <p class="meta" id="ladder-meta">{loading}</p>
  <noscript><p class="error">{noscript}</p></noscript>
  <div id="ladder-error" class="error" hidden>{error}</div>

  <section id="gates-sec" hidden>
    <h2>{gates_h}</h2>
    <p>{gates_p}</p>
    <div id="gates"></div>
  </section>

  <section id="stages-sec" hidden>
    <h2>{stages_h}</h2>
    <p class="meta">{sources_en}</p>
    <div id="stages"></div>
  </section>

  <section id="assess-sec" hidden>
    <h2>{assess_h}</h2>
    <p>{assess_p}</p>
    <div id="assess"></div>
  </section>

  <h2>{method_h}</h2>
  <p>{method}</p>

  <a class="back" href="{home}">{back}</a>
</main>
<footer>
  <div class="wrap">
    <p>{foot}</p>
    <p>{foot_sec} <a href="mailto:security@balticsignalmonitor.com">security@balticsignalmonitor.com</a> · <a href="{prefix}/privacy/">{foot_priv}</a> · <a href="{prefix}/funding/">{foot_fund}</a></p>
  </div>
</footer>
<script>
(function () {{
  var L = {js};
  function el(tag, cls, text) {{
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }}
  // Every value from ladder.json goes in through textContent, never
  // innerHTML, and only https links are rendered.
  // The engine sends a translation next to each English text
  // (note_i18n, summary_i18n, agency_i18n, source_i18n) only while that
  // translation still matches the live English; otherwise this falls back
  // to the English. See _translations() in the engine's ladder.py.
  var PAGE_LANG = document.documentElement.lang || 'en';
  function tr(o, field) {{
    var m = o && o[field + '_i18n'];
    if (m && typeof m[PAGE_LANG] === 'string' && m[PAGE_LANG]) return m[PAGE_LANG];
    return (o && o[field]) || '';
  }}
  function evidenceList(list) {{
    var ul = el('ul', 'ev');
    (list || []).forEach(function (ev) {{
      if (!ev || typeof ev.url !== 'string' || ev.url.indexOf('https://') !== 0) return;
      var li = el('li');
      li.appendChild(document.createTextNode((ev.date || '') + ' — '));
      var a = el('a', null, ev.title || ev.url);
      a.href = ev.url; a.target = '_blank'; a.rel = 'noopener noreferrer';
      li.appendChild(a);
      // " · source", not " (source)": several source names carry their own
      // parentheses, which printed as "(Russian MFA (state source; ...))".
      if (ev.source) li.appendChild(document.createTextNode(' · ' + tr(ev, 'source')));
      ul.appendChild(li);
    }});
    return ul;
  }}
  function fail() {{
    document.getElementById('ladder-meta').hidden = true;
    document.getElementById('ladder-error').hidden = false;
    // The summary must say "could not load" too, never keep "Loading…"
    // or, worse, a calm sentence it never verified.
    document.getElementById('sum-big').textContent = L.big_fail;
    var a = document.getElementById('sum-act');
    a.textContent = L.act_fail; a.hidden = false;
  }}
  // The plain-language summary for readers who will not read the ladder
  // (the owner, 2026-12-10: "for grandparents"). It is DERIVED from the
  // same statuses shown below, never written by hand, so it cannot say
  // something calmer or louder than the steps themselves. Three bands,
  // no number: words and pressure (A-C), preparation (D), imminent (E).
  function band(d, ids) {{
    var present = false, partial = false;
    d.stages.forEach(function (st) {{
      if (ids.indexOf(st.id) < 0) return;
      (st.steps || []).forEach(function (sp) {{
        if (sp.status === 'present') present = true;
        else if (sp.status === 'partial') partial = true;
      }});
    }});
    return present ? 'present' : (partial ? 'partial' : 'none');
  }}
  function renderSummary(d) {{
    var words = band(d, ['A', 'B', 'C']), prep = band(d, ['D']), near = band(d, ['E']);
    var key = near !== 'none' ? 'E' : (prep !== 'none' ? 'D' : 'C');
    var h = document.getElementById('sum-headline');
    h.textContent = L['sum_h_' + key]; h.hidden = false;
    // Stale wins over every band: the big line must never state a
    // reading the owner has not checked within stale_after_days.
    var bk = d.stale ? 'stale' : key;
    // The one allowed count: the steps flagged `separates` (D2, D3,
    // E1-E4 today). The total is read from the data, never hardcoded, so
    // the line stays true if the owner reclassifies a step. Partial marks
    // are shown separately rather than rounded up or dropped.
    var sepN = 0, sepP = 0, sepT = 0;
    d.stages.forEach(function (st) {{ (st.steps || []).forEach(function (sp) {{
      if (!sp.separates) return;
      sepT++;
      if (sp.status === 'present') sepN++; else if (sp.status === 'partial') sepP++;
    }}); }});
    if (sepT > 0) {{
      var wn = document.getElementById('sum-warn-n');
      var txt = L.warn_of.replace('{{n}}', sepN).replace('{{t}}', sepT);
      if (sepP) txt += ' (' + L.warn_partly.replace('{{p}}', sepP) + ')';
      wn.textContent = txt;
      if (sepN || sepP) wn.className = 'n on';
      // One dot per step: filled = present, half = partial, empty = none.
      var dots = document.getElementById('sum-warn-dots');
      for (var di = 0; di < sepT; di++) {{
        dots.appendChild(el('span', 'd' + (di < sepN ? ' on' : (di < sepN + sepP ? ' part' : ''))));
      }}
      document.getElementById('sum-warn').hidden = false;
    }}
    document.getElementById('sum-big').textContent = L['big_' + bk];
    var a = document.getElementById('sum-act');
    // Calm state has no action line (the owner, 2026-12-10: delete
    // "Nothing new to do"); every other state keeps one, because those
    // lines are instructions: follow official advice, do not rely on
    // stale data.
    a.textContent = L['act_' + bk]; a.hidden = !L['act_' + bk];
    var m = document.getElementById('sum-meaning');
    // A stale summary must not tell anyone what is true "today": the
    // calm "nothing calls for action today" wording is replaced, not
    // merely followed, by the warning. Fail open, and say so.
    if (d.stale) {{ m.textContent = ''; m.appendChild(el('span', 'stale', L.sum_stale)); }}
    else m.textContent = L['sum_m_' + key];
    m.hidden = false;
    function put(id, v, yes) {{
      var e = document.getElementById(id);
      e.textContent = v === 'present' ? yes : (v === 'partial' ? (yes === L.val_yes ? L.val_partly : L.val_some) : L.val_none);
      if (v !== 'none') e.parentNode.parentNode.className = 'on';
    }}
    put('sum-r1', words, L.val_yes);
    put('sum-r2', prep, L.val_rep);
    put('sum-r3', near, L.val_rep);
    document.getElementById('sum-rows').hidden = false;
  }}
  function render(d) {{
    if (!d || d.ok !== true || !Array.isArray(d.stages)) {{ fail(); return; }}
    renderSummary(d);
    var meta = document.getElementById('ladder-meta');
    meta.textContent = L.reviewed + ': ' + d.as_of;
    if (d.stale) {{
      var s = el('span', 'stale', ' · ' + L.stale.replace('{{d}}', d.stale_after_days));
      meta.appendChild(s);
    }}
    var gates = document.getElementById('gates');
    (d.gates || []).forEach(function (g) {{
      var box = el('div', 'gate');
      box.appendChild(el('div', 'name', g.id + ' · ' + (L.gates[g.id] || g.id)));
      box.appendChild(el('p', 'note', tr(g, 'summary')));
      box.appendChild(evidenceList(g.evidence));
      gates.appendChild(box);
    }});
    var stages = document.getElementById('stages');
    d.stages.forEach(function (st) {{
      var sec = el('div', 'stage');
      var head = el('div', 'stage-head');
      head.appendChild(el('span', 'sid', st.id));
      head.appendChild(el('span', 'name', L.stages[st.id] || st.id));
      head.appendChild(el('span', 'hz', L.horizons[st.id] || ''));
      sec.appendChild(head);
      (st.steps || []).forEach(function (sp) {{
        var box = el('div', 'step');
        var top = el('div', 'step-top');
        var name = el('div', 'step-name');
        name.appendChild(el('span', 'id', sp.id));
        name.appendChild(document.createTextNode((sp.separates ? '◆ ' : '') + (L.steps[sp.id] || sp.id)));
        top.appendChild(name);
        var label = L.status[sp.status] || sp.status;
        if (sp.trend && L.trend[sp.trend] && sp.status !== 'not_reported') label += ' · ' + L.trend[sp.trend];
        top.appendChild(el('span', 'chip ' + sp.status, label));
        box.appendChild(top);
        if (sp.separates) box.appendChild(el('p', 'sepline', '◆ ' + L.sep));
        if (sp.note) box.appendChild(el('p', 'note', tr(sp, 'note')));
        if (sp.evidence && sp.evidence.length) box.appendChild(evidenceList(sp.evidence));
        else if (sp.status !== 'not_reported') box.appendChild(el('p', 'note', L.no_source));
        sec.appendChild(box);
      }});
      stages.appendChild(sec);
    }});
    var assess = document.getElementById('assess');
    (d.assessments || []).forEach(function (a) {{
      var box = el('div', 'assess');
      box.appendChild(el('div', 'name', tr(a, 'agency') + ' · ' + a.date));
      box.appendChild(el('p', 'note', tr(a, 'summary')));
      // The link text was the raw URL, cut mid-word on a phone; the agency
      // is already the heading, so name the site the report is on.
      var host = '';
      try {{ host = new URL(a.url).hostname.replace(/^www[.]/, ''); }} catch (e) {{}}
      box.appendChild(evidenceList([{{date: a.date, title: host || a.url, url: a.url}}]));
      assess.appendChild(box);
    }});
    ['gates-sec', 'stages-sec', 'assess-sec'].forEach(function (id) {{
      document.getElementById(id).hidden = false;
    }});
  }}
  fetch('/ladder.json?t=' + Date.now(), {{ cache: 'no-store' }})  // ?t=: see the homepage's status.json fetch (restored tabs got months-old cached data)
    .then(function (r) {{ if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); }})
    .then(function (d) {{ try {{ render(d); }} catch (e) {{ console.error(e); fail(); }} }})
    .catch(function (e) {{ console.error(e); fail(); }});
}})();
</script>
<script src="/lockdown.js" defer></script>
</body>
</html>
"""


def lang_links(active):
    parts = []
    for code in LANGS:
        cls = ' class="active"' if code == active else ""
        parts.append('<a href="%s/ladder/"%s>%s</a>' % (PREFIX[code], cls, code.upper()))
    return " · ".join(parts)


def build(lang):
    t = T[lang]
    js = {k: t[k] for k in ("reviewed", "stale", "status", "trend", "sep",
                             "no_source", "stages", "horizons", "gates", "steps",
                             "sum_h_C", "sum_h_D", "sum_h_E", "sum_m_C", "sum_m_D",
                             "sum_m_E", "val_yes", "val_partly", "val_none",
                             "val_some", "val_rep", "sum_stale", "error",
                             "big_C", "big_D", "big_E", "big_stale", "big_fail",
                             "act_C", "act_D", "act_E", "act_stale", "act_fail",
                             "warn_of", "warn_partly")}
    # </script> can never appear inside a JSON string we wrote, but escape
    # "<" anyway so no future label can close the script block.
    js_text = json.dumps(js, ensure_ascii=False).replace("<", "\\u003c")
    fields = dict(t)
    fields.update(csp_tag=CSP_TAG, lang=lang, prefix=PREFIX[lang], home=HOME[lang],
                  langs=lang_links(lang), js=js_text)
    for k in ("status", "trend", "stages", "horizons", "gates", "steps"):
        fields.pop(k)
    return PAGE.format(**fields)


def main():
    for lang in LANGS:
        missing = set(T["en"]) - set(T[lang])
        if missing:
            raise SystemExit("%s is missing: %s" % (lang, ", ".join(sorted(missing))))
        for group in ("steps", "stages", "horizons", "gates", "status", "trend"):
            if set(T[lang][group]) != set(T["en"][group]):
                raise SystemExit("%s.%s keys differ from en" % (lang, group))
        out_dir = os.path.join(ROOT, PREFIX[lang].lstrip("/"), "ladder")
        os.makedirs(out_dir, exist_ok=True)
        with io.open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(build(lang))
        print("wrote", os.path.relpath(os.path.join(out_dir, "index.html"), ROOT))


if __name__ == "__main__":
    main()
