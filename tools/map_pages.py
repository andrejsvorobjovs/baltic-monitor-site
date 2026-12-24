#!/usr/bin/env python3
"""Build et/map/, lv/map/, lt/map/ and ru/map/ from map/index.html.

map/index.html (English) is the only hand-edited copy. Run this after every
change to it, or the four translated maps keep the old page:

    python3 tools/map_pages.py

How it works, and why it is built this way:

* Prose is replaced by PAIRS: an English chunk of the source and its
  translation. The English side is matched with any run of whitespace
  standing for any other, so re-wrapping a paragraph in the source does
  not break the build, but changing its WORDS does: every pair must match
  exactly once, or the script stops and writes nothing. A silent miss
  would leave an English paragraph on a translated page -- the bug this
  replaces (the map was English-only until 2026-12-11).
* The script's own strings live in one block in map/index.html, between
  "// BEGIN MAP STRINGS" and "// END MAP STRINGS". That block is replaced
  whole with STRINGS[lang]. Plural forms come from Intl.PluralRules on the
  page's <html lang>, so a language with three forms (lv, lt, ru) only
  needs its forms listed here.
* Page furniture (lang attribute, canonical, nav, language switch, links
  to sibling pages) is rewritten by small exact replacements at the end.

The translations were drafted by Claude, not by native speakers. They need
a native check (HANDOVER L2 covers the site's translated text). Terms
follow the existing translated homepages (e.g. lv "GPS traucējumi",
et "GPS-häired", lt "GPS trukdžiai", ru "помехи GPS").
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "map", "index.html")
LANGS = ("et", "lv", "lt", "ru")

DESC_HEAD = ("A live map of recent Baltic Sea activity: AIS ship positions, military ADS-B "
             "aircraft, GPS-jamming cells, and NASA FIRMS thermal hotspots, plus a reference "
             "layer of undersea cables and pipelines.")

# Order matters only where one English key contains another; longer first.
EN_KEYS = [
    ("title", "Live Map — Baltic Signal Monitor"),
    ("desc_meta_tail", " Snapshot data, not continuous tracking — never an alert on its own."),
    ("desc_og_tail", " Snapshot data, not continuous tracking."),
    ("desc", DESC_HEAD),
    ("twitter", "AIS ships, military aircraft, GPS jamming, and thermal hotspots — recent Baltic "
                "Sea positions on one map, plus undersea cables/pipelines for reference."),
    ("home_aria", 'aria-label="Baltic Signal Monitor — home"'),
    ("eyebrow", '<p class="eyebrow">Live map · Beta</p>'),
    ("h1", "<h1>Recent Baltic activity, mapped</h1>"),
    ("lede", """The same AIS ship, military ADS-B aircraft, GPS-jamming, and NASA FIRMS
    thermal-hotspot data this project already fetches every scan and shares
    with its owner over Telegram — plotted here for anyone to see, with a
    static reference layer of the region's real undersea cables and
    pipelines underneath."""),
    ("cav1", """<p><strong>This is not live tracking, and nothing on this map is itself an alert.</strong>
    It's a rolling window of recent scan snapshots (this project's full sweep
    is scheduled 4x a day), not a continuous feed.</p>"""),
    ("cav2", """<p>AIS (ship) and ADS-B (aircraft) positions are <strong>self-declared
    by each vessel/aircraft's own transponder</strong> — real-world
    identifiers, but unverified and spoofable, the same as any AIS/ADS-B
    data anyone can already see for free on flightradar24 or marinetraffic.
    GPS-jamming cells (GPSJam) and thermal hotspots (NASA FIRMS) are raw,
    unconfirmed, informational data — a jamming cell doesn't confirm an
    actual jammer, and a thermal detection is triggered just as readily by
    a wildfire or agricultural burn as by anything else. None of this feeds
    this project's own WATCH/WARN scoring on its own; read it alongside
    real context, never in isolation.</p>"""),
    ("map_aria", 'aria-label="Map of recent Baltic Sea AIS, military aircraft, GPS jamming, and thermal hotspot positions"'),
    ("prev", 'aria-label="Previous scan"'),
    ("slider", 'aria-label="Scan time"'),
    ("next", 'aria-label="Next scan"'),
    ("latest", '<button type="button" id="ts-live">Latest</button>'),
    ("note", """<p id="map-note">Live position data temporarily unavailable — the map
      tiles and cable reference layer above still work, but recent AIS/
      military/GPS-jamming/FIRMS positions couldn't be loaded this visit.
      Try reloading, or check the Telegram channel directly.</p>"""),
    ("loading", '<span id="map-generated">Loading recent positions…</span>'),
    ("lg_ais", "🚢</span> AIS ships</div>"),
    ("lg_mil", "✈️</span> Military aircraft</div>"),
    ("lg_jam", "🛰️</span> GPS-jamming cells</div>"),
    ("lg_firms", "🔥</span> Thermal hotspots</div>"),
    ("lg_cable", '<span class="legend-swatch line"></span> Undersea cables (reference)</div>'),
    ("h2", "<h2>How to read this map</h2>"),
    ("p_ais", """<h3>🚢 AIS ships</h3>
      <p>Positions from a short live listen window on aisstream.io each
      scan — whichever vessels happened to report during that window, not
      exhaustive coverage. A vessel showing as Military/Law
      Enforcement/Noncombatant is reading its own transponder's
      self-declared type code, not a verified identity. The time slider
      below the map shows only the single most recent scan's ships at any
      point — older sightings of the same vessel don't pile up as it
      moves through the window.</p>"""),
    ("p_mil", """<h3>✈️ Military aircraft</h3>
      <p>ADS-B positions from adsb.lol's free military-flagged feed. Only
      shows aircraft actively broadcasting — many military flights fly
      with it off, spoofed, or unavailable, so this is a partial picture,
      never exhaustive coverage. Same as AIS ships above, the time slider
      shows only the latest scan's aircraft at any point, not an
      accumulation of every past sighting.</p>"""),
    ("p_jam", """<h3>🛰️ GPS-jamming cells</h3>
      <p>GPSJam's own "High interference" H3 cells (crowdsourced from
      aircraft-reported GPS accuracy), plotted at each cell's center.
      Correlates with, but doesn't confirm, actual jamming — and this
      region has chronic background jamming even on an ordinary day.
      Unlike ships and aircraft, each cell is only recorded once per day,
      so the time slider builds these up cumulatively across the window
      instead of showing only the latest scan.</p>"""),
    ("p_firms", """<h3>🔥 Thermal hotspots</h3>
      <p>NASA FIRMS (VIIRS) satellite heat-signature detections. Raw
      thermal data, not confirmed military or security activity —
      wildfires, agricultural burning, and industrial flares all trigger a
      detection just as readily as anything else would. Each detection is
      recorded once, so like GPS-jamming cells these build up cumulatively
      on the time slider rather than showing only the latest scan.</p>"""),
    ("p_cable_h", "<h3>Undersea cables &amp; pipelines</h3>"),
    ("p_cable_1", """<p>A static reference layer, not scan data — real submarine
      telecommunications cable routes and landing points in the Baltic
      region, from"""),
    ("p_cable_2", """Submarine Cable Map</a> (© TeleGeography, CC BY-NC-SA 3.0), trimmed
      to this region and bundled with the site rather than fetched live.
      Shown for context — the kind of infrastructure that's occasionally
      been damaged in this region — not because anything plotted above it
      is connected to it.</p>"""),
    ("p_cable_link", "TeleGeography's</a>"),  # placeholder, see LINK note below
    ("p_off", """<h3>Not an official warning system</h3>
      <p>If you're worried about an actual emergency, always check your
      own country's official channels first: Estonia — kriis.ee · Latvia —
      vugd.gov.lv · Lithuania — lt72.lt · Finland — 112.fi · Poland — gov.pl/web/rcb.</p>"""),
    ("back", "← Back to the main page</a>"),
    ("footer", """Baltic Signal Monitor is an independent, personally-built monitoring
      tool — not an official government, NATO, or intelligence source, and
      not affiliated with any of them."""),
    ("sec", "Found a security issue?"),
    ("privacy", '<a href="/privacy/">Privacy</a>'),
]
# The TeleGeography link text sits inside the <a>, split across the two
# cable chunks: '...from <a ...>TeleGeography's\n Submarine Cable Map</a> ...'.
# "TeleGeography's" is handled by p_cable_link; the possessive has to move
# in most languages, so each translation of p_cable_link and p_cable_2
# together reads correctly.
EN_KEYS = [(k, v) for k, v in EN_KEYS if k != "p_cable_link"] + [("p_cable_link", ">TeleGeography's")]

TR = {}

TR["lv"] = {
    "title": "Tiešsaistes karte — Baltic Signal Monitor",
    "desc": "Tiešsaistes karte ar neseno aktivitāti Baltijas jūrā: AIS kuģu pozīcijas, militārie ADS-B gaisa kuģi, GPS traucējumu šūnas un NASA FIRMS termiskie karstie punkti, kā arī zemūdens kabeļu un cauruļvadu atsauces slānis.",
    "desc_meta_tail": " Momentuzņēmumu dati, nevis nepārtraukta izsekošana — pati par sevi nekad nav brīdinājums.",
    "desc_og_tail": " Momentuzņēmumu dati, nevis nepārtraukta izsekošana.",
    "twitter": "AIS kuģi, militārie gaisa kuģi, GPS traucējumi un termiskie karstie punkti — nesenās pozīcijas Baltijas jūrā vienā kartē, kā arī zemūdens kabeļi un cauruļvadi atsaucei.",
    "home_aria": 'aria-label="Baltic Signal Monitor — sākumlapa"',
    "eyebrow": '<p class="eyebrow">Tiešsaistes karte · Beta</p>',
    "h1": "<h1>Nesenā aktivitāte Baltijā kartē</h1>",
    "lede": "Tie paši AIS kuģu, militāro ADS-B gaisa kuģu, GPS traucējumu un NASA FIRMS termisko karsto punktu dati, ko šis projekts jau iegūst katrā skenējumā un caur Telegram nosūta tā īpašniekam, — šeit attēloti visiem redzami, ar reģiona īsto zemūdens kabeļu un cauruļvadu statisku atsauces slāni apakšā.",
    "cav1": "<p><strong>Šī nav tiešsaistes izsekošana, un nekas šajā kartē pats par sevi nav brīdinājums.</strong> Tas ir slīdošs neseno skenējumu momentuzņēmumu logs (pilnais projekta skenējums ir ieplānots 4 reizes dienā), nevis nepārtraukta plūsma.</p>",
    "cav2": "<p>AIS (kuģu) un ADS-B (gaisa kuģu) pozīcijas ir <strong>katra kuģa vai gaisa kuģa paša transpondera paziņotas</strong> — reāli identifikatori, taču nepārbaudīti un viltojami, tāpat kā jebkuri AIS/ADS-B dati, ko ikviens jau tagad bez maksas var redzēt flightradar24 vai marinetraffic. GPS traucējumu šūnas (GPSJam) un termiskie karstie punkti (NASA FIRMS) ir neapstrādāti, neapstiprināti, informatīvi dati — traucējumu šūna neapstiprina reālu traucētāju, un termisko noteikšanu tikpat viegli izraisa meža ugunsgrēks vai lauksaimniecības dedzināšana kā jebkas cits. Nekas no tā pats par sevi neietekmē šī projekta WATCH/WARN vērtējumu; lasiet to kopā ar reālu kontekstu, nekad atrauti.</p>",
    "map_aria": 'aria-label="Karte ar nesenajām AIS, militāro gaisa kuģu, GPS traucējumu un termisko karsto punktu pozīcijām Baltijas jūrā"',
    "prev": 'aria-label="Iepriekšējais skenējums"',
    "slider": 'aria-label="Skenējuma laiks"',
    "next": 'aria-label="Nākamais skenējums"',
    "latest": '<button type="button" id="ts-live">Jaunākais</button>',
    "note": '<p id="map-note">Tiešsaistes pozīciju dati īslaicīgi nav pieejami — kartes fons un kabeļu atsauces slānis darbojas, bet nesenās AIS, militārās, GPS traucējumu un FIRMS pozīcijas šoreiz neizdevās ielādēt. Mēģiniet pārlādēt lapu vai skatiet Telegram kanālu.</p>',
    "loading": '<span id="map-generated">Ielādē nesenās pozīcijas…</span>',
    "lg_ais": "🚢</span> AIS kuģi</div>",
    "lg_mil": "✈️</span> Militārie gaisa kuģi</div>",
    "lg_jam": "🛰️</span> GPS traucējumu šūnas</div>",
    "lg_firms": "🔥</span> Termiskie karstie punkti</div>",
    "lg_cable": '<span class="legend-swatch line"></span> Zemūdens kabeļi (atsaucei)</div>',
    "h2": "<h2>Kā lasīt šo karti</h2>",
    "p_ais": "<h3>🚢 AIS kuģi</h3>\n      <p>Pozīcijas no īsa tiešsaistes klausīšanās loga aisstream.io katrā skenējumā — tie kuģi, kas tieši tajā logā raidīja, nevis pilns pārklājums. Kuģis, kas parādīts kā militārs, tiesībaizsardzības vai nekaujas kuģis, nolasa sava transpondera paša paziņoto tipa kodu, nevis pārbaudītu identitāti. Laika slīdnis zem kartes jebkurā brīdī rāda tikai viena, jaunākā skenējuma kuģus — tā paša kuģa vecākie novērojumi neuzkrājas, tam pārvietojoties.</p>",
    "p_mil": "<h3>✈️ Militārie gaisa kuģi</h3>\n      <p>ADS-B pozīcijas no adsb.lol bezmaksas plūsmas ar militāri atzīmētiem gaisa kuģiem. Rāda tikai tos, kas aktīvi raida — daudzi militārie lidojumi notiek ar izslēgtu, viltotu vai nepieejamu signālu, tāpēc šī ir daļēja aina, nekad ne pilns pārklājums. Tāpat kā AIS kuģiem, laika slīdnis jebkurā brīdī rāda tikai jaunākā skenējuma gaisa kuģus, nevis visu iepriekšējo novērojumu uzkrājumu.</p>",
    "p_jam": "<h3>🛰️ GPS traucējumu šūnas</h3>\n      <p>GPSJam „augstu traucējumu” H3 šūnas (kopīgi vākti dati no gaisa kuģu ziņotās GPS precizitātes), attēlotas katras šūnas centrā. Korelē ar reāliem traucējumiem, bet tos neapstiprina — un šajā reģionā ir hronisks fona traucējumu līmenis pat parastā dienā. Atšķirībā no kuģiem un gaisa kuģiem katra šūna tiek reģistrēta tikai reizi dienā, tāpēc laika slīdnis tās uzkrāj visā logā, nevis rāda tikai jaunāko skenējumu.</p>",
    "p_firms": "<h3>🔥 Termiskie karstie punkti</h3>\n      <p>NASA FIRMS (VIIRS) satelītu siltuma signālu noteikšanas. Neapstrādāti termiskie dati, nevis apstiprināta militāra vai drošības aktivitāte — meža ugunsgrēki, lauksaimniecības dedzināšana un rūpnieciskās lāpas izraisa noteikšanu tikpat viegli kā jebkas cits. Katra noteikšana tiek reģistrēta vienreiz, tāpēc, tāpat kā GPS traucējumu šūnas, tās laika slīdnī uzkrājas, nevis rāda tikai jaunāko skenējumu.</p>",
    "p_cable_h": "<h3>Zemūdens kabeļi un cauruļvadi</h3>",
    "p_cable_1": "<p>Statisks atsauces slānis, nevis skenējumu dati — reāli zemūdens telekomunikāciju kabeļu maršruti un krasta pieslēguma punkti Baltijas reģionā no",
    "p_cable_link": ">TeleGeography",
    "p_cable_2": "Submarine Cable Map</a> (© TeleGeography, CC BY-NC-SA 3.0), apgriezti līdz šim reģionam un iekļauti vietnē, nevis ielādēti tiešsaistē. Parādīti kontekstam — tā ir infrastruktūra, kas šajā reģionā laiku pa laikam ir bojāta, — nevis tāpēc, ka kaut kas virs tās attēlotais būtu ar to saistīts.</p>",
    "p_off": "<h3>Nav oficiāla brīdināšanas sistēma</h3>\n      <p>Ja uztraucaties par reālu ārkārtas situāciju, vienmēr vispirms pārbaudiet savas valsts oficiālos kanālus: Igaunija — kriis.ee · Latvija — vugd.gov.lv · Lietuva — lt72.lt · Somija — 112.fi · Polija — gov.pl/web/rcb.</p>",
    "back": "← Atpakaļ uz galveno lapu</a>",
    "footer": "Baltic Signal Monitor ir neatkarīgs, personīgi veidots pārraudzības rīks — nevis oficiāls valdības, NATO vai izlūkošanas avots, un nav saistīts ar nevienu no tiem.",
    "sec": "Atklāji drošības problēmu?",
    "privacy": '<a href="/lv/privacy/">Privātums</a>',
}

TR["et"] = {
    "title": "Reaalajas kaart — Baltic Signal Monitor",
    "desc": "Reaalajas kaart hiljutisest tegevusest Läänemerel: AIS-laevade asukohad, sõjaväe ADS-B õhusõidukid, GPS-häirete lahtrid ja NASA FIRMS termilised kuumkohad ning veealuste kaablite ja torujuhtmete viitekiht.",
    "desc_meta_tail": " Hetktõmmiste andmed, mitte pidev jälgimine — iseenesest ei ole see kunagi hoiatus.",
    "desc_og_tail": " Hetktõmmiste andmed, mitte pidev jälgimine.",
    "twitter": "AIS-laevad, sõjaväe õhusõidukid, GPS-häired ja termilised kuumkohad — hiljutised asukohad Läänemerel ühel kaardil ning viiteks veealused kaablid ja torujuhtmed.",
    "home_aria": 'aria-label="Baltic Signal Monitor — avaleht"',
    "eyebrow": '<p class="eyebrow">Reaalajas kaart · Beeta</p>',
    "h1": "<h1>Hiljutine tegevus Balti piirkonnas kaardil</h1>",
    "lede": "Samad AIS-laevade, sõjaväe ADS-B õhusõidukite, GPS-häirete ja NASA FIRMS termiliste kuumkohtade andmed, mida see projekt juba igal skannil kogub ja Telegrami kaudu omanikule saadab — siin kõigile nähtaval kaardil, all piirkonna tegelike veealuste kaablite ja torujuhtmete staatiline viitekiht.",
    "cav1": "<p><strong>See ei ole reaalajas jälgimine ja miski sellel kaardil ei ole iseenesest hoiatus.</strong> See on hiljutiste skannide hetktõmmiste liikuv aken (projekti täisskann on plaanitud 4 korda päevas), mitte pidev voog.</p>",
    "cav2": "<p>AIS (laevade) ja ADS-B (õhusõidukite) asukohad on <strong>iga laeva või õhusõiduki enda transponderi teatatud</strong> — päris tunnused, kuid kontrollimata ja võltsitavad, nagu kõik AIS/ADS-B andmed, mida igaüks saab juba tasuta näha flightradar24-s või marinetrafficus. GPS-häirete lahtrid (GPSJam) ja termilised kuumkohad (NASA FIRMS) on töötlemata, kinnitamata, informatiivsed andmed — häirelahter ei kinnita tegelikku segajat ja termilise tuvastuse käivitab metsatulekahju või põllupõletus sama kergesti kui miski muu. Miski sellest ei mõjuta iseenesest projekti WATCH/WARN hinnangut; loe seda koos päris kontekstiga, mitte kunagi eraldi.</p>",
    "map_aria": 'aria-label="Kaart hiljutiste AIS-, sõjaväe õhusõidukite, GPS-häirete ja termiliste kuumkohtade asukohtadega Läänemerel"',
    "prev": 'aria-label="Eelmine skann"',
    "slider": 'aria-label="Skanni aeg"',
    "next": 'aria-label="Järgmine skann"',
    "latest": '<button type="button" id="ts-live">Viimane</button>',
    "note": '<p id="map-note">Reaalajas asukohaandmed ei ole ajutiselt saadaval — kaardi taust ja kaablite viitekiht töötavad, kuid hiljutisi AIS-, sõjaväe-, GPS-häirete ja FIRMS-i asukohti seekord laadida ei õnnestunud. Proovi lehte uuesti laadida või vaata Telegrami kanalit.</p>',
    "loading": '<span id="map-generated">Hiljutiste asukohtade laadimine…</span>',
    "lg_ais": "🚢</span> AIS-laevad</div>",
    "lg_mil": "✈️</span> Sõjaväe õhusõidukid</div>",
    "lg_jam": "🛰️</span> GPS-häirete lahtrid</div>",
    "lg_firms": "🔥</span> Termilised kuumkohad</div>",
    "lg_cable": '<span class="legend-swatch line"></span> Veealused kaablid (viide)</div>',
    "h2": "<h2>Kuidas seda kaarti lugeda</h2>",
    "p_ais": "<h3>🚢 AIS-laevad</h3>\n      <p>Asukohad aisstream.io lühikesest reaalajas kuulamisaknast igal skannil — need laevad, mis just selles aknas teatasid, mitte täielik katvus. Laev, mis on näidatud sõjaväe-, õiguskaitse- või mittevõitleva laevana, loeb oma transponderi enda teatatud tüübikoodi, mitte kontrollitud identiteeti. Kaardi all olev ajaliugur näitab igal hetkel ainult ühe, viimase skanni laevu — sama laeva vanemad vaatlused ei kuhju selle liikudes.</p>",
    "p_mil": "<h3>✈️ Sõjaväe õhusõidukid</h3>\n      <p>ADS-B asukohad adsb.lol-i tasuta sõjaväeliseks märgitud voost. Näitab ainult aktiivselt edastavaid õhusõidukeid — paljud sõjaväelennud lendavad signaal välja lülitatult, võltsituna või kättesaamatuna, nii et see on osaline pilt, mitte kunagi täielik katvus. Nagu AIS-laevade puhul, näitab ajaliugur igal hetkel ainult viimase skanni õhusõidukeid, mitte kõigi varasemate vaatluste kuhja.</p>",
    "p_jam": "<h3>🛰️ GPS-häirete lahtrid</h3>\n      <p>GPSJami enda „kõrgete häiretega” H3-lahtrid (ühisandmed õhusõidukite teatatud GPS-täpsusest), näidatud iga lahtri keskpunktis. On seotud tegelike häiretega, kuid ei kinnita neid — ja selles piirkonnas on krooniline taustahäire ka tavalisel päeval. Erinevalt laevadest ja õhusõidukitest registreeritakse iga lahter ainult kord päevas, nii et ajaliugur kogub neid kogu akna ulatuses, mitte ei näita ainult viimast skanni.</p>",
    "p_firms": "<h3>🔥 Termilised kuumkohad</h3>\n      <p>NASA FIRMS-i (VIIRS) satelliitide soojussignaali tuvastused. Töötlemata termilised andmed, mitte kinnitatud sõjaline või julgeolekutegevus — metsatulekahjud, põllupõletused ja tööstuslikud tõrvikud käivitavad tuvastuse sama kergesti kui miski muu. Iga tuvastus registreeritakse üks kord, nii et nagu GPS-häirete lahtrid, kogunevad need ajaliuguril, mitte ei näita ainult viimast skanni.</p>",
    "p_cable_h": "<h3>Veealused kaablid ja torujuhtmed</h3>",
    "p_cable_1": "<p>Staatiline viitekiht, mitte skanniandmed — Balti piirkonna tegelikud veealuste sidekaablite trassid ja maabumiskohad allikast",
    "p_cable_link": ">TeleGeography",
    "p_cable_2": "Submarine Cable Map</a> (© TeleGeography, CC BY-NC-SA 3.0), kärbitud selle piirkonna järgi ja lisatud saidile, mitte laaditud reaalajas. Näidatud konteksti jaoks — see on taristu, mida selles piirkonnas on aeg-ajalt kahjustatud — mitte seetõttu, et miski selle kohal näidatu oleks sellega seotud.</p>",
    "p_off": "<h3>Ei ole ametlik hoiatussüsteem</h3>\n      <p>Kui oled mures tegeliku hädaolukorra pärast, kontrolli alati kõigepealt oma riigi ametlikke kanaleid: Eesti — kriis.ee · Läti — vugd.gov.lv · Leedu — lt72.lt · Soome — 112.fi · Poola — gov.pl/web/rcb.</p>",
    "back": "← Tagasi avalehele</a>",
    "footer": "Baltic Signal Monitor on sõltumatu, isiklikult ehitatud jälgimistööriist — mitte ametlik valitsuse, NATO ega luureallikas, ega ole nendega seotud.",
    "sec": "Leidsid turvaprobleemi?",
    "privacy": '<a href="/et/privacy/">Privaatsus</a>',
}

TR["lt"] = {
    "title": "Tiesioginis žemėlapis — Baltic Signal Monitor",
    "desc": "Tiesioginis naujausios veiklos Baltijos jūroje žemėlapis: AIS laivų padėtys, kariniai ADS-B orlaiviai, GPS trukdžių langeliai ir NASA FIRMS šiluminiai karštieji taškai, taip pat povandeninių kabelių ir dujotiekių informacinis sluoksnis.",
    "desc_meta_tail": " Momentinių nuotraukų duomenys, ne nuolatinis sekimas — savaime niekada nėra perspėjimas.",
    "desc_og_tail": " Momentinių nuotraukų duomenys, ne nuolatinis sekimas.",
    "twitter": "AIS laivai, kariniai orlaiviai, GPS trukdžiai ir šiluminiai karštieji taškai — naujausios padėtys Baltijos jūroje viename žemėlapyje, taip pat povandeniniai kabeliai ir dujotiekiai kaip nuoroda.",
    "home_aria": 'aria-label="Baltic Signal Monitor — pradinis puslapis"',
    "eyebrow": '<p class="eyebrow">Tiesioginis žemėlapis · Beta</p>',
    "h1": "<h1>Naujausia veikla Baltijos regione žemėlapyje</h1>",
    "lede": "Tie patys AIS laivų, karinių ADS-B orlaivių, GPS trukdžių ir NASA FIRMS šiluminių karštųjų taškų duomenys, kuriuos šis projektas jau gauna kiekvieno nuskaitymo metu ir per Telegram siunčia savininkui, — čia pavaizduoti visiems matomi, o apačioje — statinis tikrų regiono povandeninių kabelių ir dujotiekių informacinis sluoksnis.",
    "cav1": "<p><strong>Tai nėra tiesioginis sekimas, ir niekas šiame žemėlapyje savaime nėra perspėjimas.</strong> Tai slenkantis naujausių nuskaitymų momentinių nuotraukų langas (pilnas projekto nuskaitymas suplanuotas 4 kartus per dieną), o ne nuolatinis srautas.</p>",
    "cav2": "<p>AIS (laivų) ir ADS-B (orlaivių) padėtis <strong>praneša kiekvieno laivo ar orlaivio paties atsakiklis</strong> — tikri identifikatoriai, bet nepatikrinti ir suklastojami, kaip ir bet kokie AIS/ADS-B duomenys, kuriuos kiekvienas jau dabar gali nemokamai matyti flightradar24 ar marinetraffic. GPS trukdžių langeliai (GPSJam) ir šiluminiai karštieji taškai (NASA FIRMS) yra neapdoroti, nepatvirtinti, informaciniai duomenys — trukdžių langelis nepatvirtina tikro trukdytuvo, o šiluminį aptikimą taip pat lengvai sukelia miško gaisras ar žemės ūkio deginimas, kaip ir bet kas kita. Niekas iš to savaime neįtakoja šio projekto WATCH/WARN vertinimo; skaitykite tai kartu su tikru kontekstu, niekada atskirai.</p>",
    "map_aria": 'aria-label="Naujausių AIS, karinių orlaivių, GPS trukdžių ir šiluminių karštųjų taškų padėčių Baltijos jūroje žemėlapis"',
    "prev": 'aria-label="Ankstesnis nuskaitymas"',
    "slider": 'aria-label="Nuskaitymo laikas"',
    "next": 'aria-label="Kitas nuskaitymas"',
    "latest": '<button type="button" id="ts-live">Naujausias</button>',
    "note": '<p id="map-note">Tiesioginiai padėties duomenys laikinai nepasiekiami — žemėlapio fonas ir kabelių sluoksnis veikia, bet naujausių AIS, karinių, GPS trukdžių ir FIRMS padėčių šį kartą įkelti nepavyko. Pabandykite perkrauti puslapį arba žiūrėkite Telegram kanalą.</p>',
    "loading": '<span id="map-generated">Įkeliamos naujausios padėtys…</span>',
    "lg_ais": "🚢</span> AIS laivai</div>",
    "lg_mil": "✈️</span> Kariniai orlaiviai</div>",
    "lg_jam": "🛰️</span> GPS trukdžių langeliai</div>",
    "lg_firms": "🔥</span> Šiluminiai karštieji taškai</div>",
    "lg_cable": '<span class="legend-swatch line"></span> Povandeniniai kabeliai (nuoroda)</div>',
    "h2": "<h2>Kaip skaityti šį žemėlapį</h2>",
    "p_ais": "<h3>🚢 AIS laivai</h3>\n      <p>Padėtys iš trumpo tiesioginio klausymosi lango aisstream.io kiekvieno nuskaitymo metu — tie laivai, kurie tuo metu pranešė, o ne visa aprėptis. Laivas, rodomas kaip karinis, teisėsaugos ar nekovinis, skaito savo atsakiklio paties nurodytą tipo kodą, o ne patikrintą tapatybę. Laiko slankiklis po žemėlapiu bet kuriuo metu rodo tik vieno, naujausio nuskaitymo laivus — senesni to paties laivo stebėjimai nesikaupia jam judant.</p>",
    "p_mil": "<h3>✈️ Kariniai orlaiviai</h3>\n      <p>ADS-B padėtys iš nemokamo adsb.lol srauto su kariniais pažymėtais orlaiviais. Rodo tik aktyviai transliuojančius orlaivius — daugelis karinių skrydžių vyksta su išjungtu, suklastotu ar nepasiekiamu signalu, todėl tai dalinis vaizdas, niekada ne visa aprėptis. Kaip ir AIS laivų atveju, laiko slankiklis bet kuriuo metu rodo tik naujausio nuskaitymo orlaivius, o ne visų ankstesnių stebėjimų sankaupą.</p>",
    "p_jam": "<h3>🛰️ GPS trukdžių langeliai</h3>\n      <p>GPSJam „didelių trukdžių“ H3 langeliai (bendruomenės surinkti duomenys iš orlaivių praneštų GPS tikslumo verčių), pažymėti kiekvieno langelio centre. Koreliuoja su tikrais trukdžiais, bet jų nepatvirtina — o šiame regione net ir įprastą dieną yra nuolatinių foninių trukdžių. Skirtingai nuo laivų ir orlaivių, kiekvienas langelis užregistruojamas tik kartą per dieną, todėl laiko slankiklis juos kaupia per visą langą, o ne rodo tik naujausią nuskaitymą.</p>",
    "p_firms": "<h3>🔥 Šiluminiai karštieji taškai</h3>\n      <p>NASA FIRMS (VIIRS) palydovų šiluminių signalų aptikimai. Neapdoroti šiluminiai duomenys, o ne patvirtinta karinė ar saugumo veikla — miško gaisrai, žemės ūkio deginimas ir pramoniniai fakelai sukelia aptikimą taip pat lengvai, kaip ir bet kas kita. Kiekvienas aptikimas užregistruojamas vieną kartą, todėl, kaip ir GPS trukdžių langeliai, jie laiko slankiklyje kaupiasi, o ne rodo tik naujausią nuskaitymą.</p>",
    "p_cable_h": "<h3>Povandeniniai kabeliai ir dujotiekiai</h3>",
    "p_cable_1": "<p>Statinis informacinis sluoksnis, ne nuskaitymų duomenys — tikri povandeninių telekomunikacijų kabelių maršrutai ir išėjimo į krantą taškai Baltijos regione iš",
    "p_cable_link": ">TeleGeography",
    "p_cable_2": "Submarine Cable Map</a> (© TeleGeography, CC BY-NC-SA 3.0), apkirpti iki šio regiono ir įtraukti į svetainę, o ne įkeliami tiesiogiai. Rodomi dėl konteksto — tai infrastruktūra, kuri šiame regione kartais buvo pažeista, — o ne todėl, kad kas nors virš jos pavaizduota būtų su ja susiję.</p>",
    "p_off": "<h3>Tai nėra oficiali perspėjimo sistema</h3>\n      <p>Jei nerimaujate dėl tikros ekstremalios situacijos, visada pirmiausia patikrinkite savo šalies oficialius kanalus: Estija — kriis.ee · Latvija — vugd.gov.lv · Lietuva — lt72.lt · Suomija — 112.fi · Lenkija — gov.pl/web/rcb.</p>",
    "back": "← Atgal į pagrindinį puslapį</a>",
    "footer": "Baltic Signal Monitor yra nepriklausomas, asmeniškai sukurtas stebėjimo įrankis — ne oficialus vyriausybės, NATO ar žvalgybos šaltinis, ir nesusijęs su jokiu iš jų.",
    "sec": "Radai saugumo problemą?",
    "privacy": '<a href="/lt/privacy/">Privatumas</a>',
}

TR["ru"] = {
    "title": "Карта в реальном времени — Baltic Signal Monitor",
    "desc": "Карта недавней активности в Балтийском море: позиции судов AIS, военные воздушные суда ADS-B, ячейки помех GPS и тепловые точки NASA FIRMS, а также справочный слой подводных кабелей и трубопроводов.",
    "desc_meta_tail": " Снимки данных, а не непрерывное отслеживание — сама по себе никогда не является предупреждением.",
    "desc_og_tail": " Снимки данных, а не непрерывное отслеживание.",
    "twitter": "Суда AIS, военные воздушные суда, помехи GPS и тепловые точки — недавние позиции в Балтийском море на одной карте, а также подводные кабели и трубопроводы для справки.",
    "home_aria": 'aria-label="Baltic Signal Monitor — главная"',
    "eyebrow": '<p class="eyebrow">Карта · Бета</p>',
    "h1": "<h1>Недавняя активность на Балтике на карте</h1>",
    "lede": "Те же данные о судах AIS, военных воздушных судах ADS-B, помехах GPS и тепловых точках NASA FIRMS, которые проект уже получает при каждом сканировании и отправляет владельцу через Telegram, — здесь они нанесены на карту для всех, а под ними лежит статический справочный слой реальных подводных кабелей и трубопроводов региона.",
    "cav1": "<p><strong>Это не отслеживание в реальном времени, и ничто на этой карте само по себе не является предупреждением.</strong> Это скользящее окно недавних снимков сканирования (полное сканирование проекта запланировано 4 раза в сутки), а не непрерывный поток.</p>",
    "cav2": "<p>Позиции AIS (суда) и ADS-B (воздушные суда) <strong>сообщает транспондер самого судна или самолёта</strong> — реальные идентификаторы, но непроверенные и подделываемые, как и любые данные AIS/ADS-B, которые каждый уже может бесплатно видеть на flightradar24 или marinetraffic. Ячейки помех GPS (GPSJam) и тепловые точки (NASA FIRMS) — необработанные, неподтверждённые, справочные данные: ячейка помех не подтверждает реальный глушитель, а тепловое обнаружение так же легко вызывает лесной пожар или сельскохозяйственный пал, как и что-либо другое. Ничто из этого само по себе не влияет на оценку WATCH/WARN этого проекта; читайте это вместе с реальным контекстом, никогда в отрыве от него.</p>",
    "map_aria": 'aria-label="Карта недавних позиций AIS, военных воздушных судов, помех GPS и тепловых точек в Балтийском море"',
    "prev": 'aria-label="Предыдущее сканирование"',
    "slider": 'aria-label="Время сканирования"',
    "next": 'aria-label="Следующее сканирование"',
    "latest": '<button type="button" id="ts-live">Последнее</button>',
    "note": '<p id="map-note">Данные о позициях временно недоступны — подложка карты и слой кабелей работают, но недавние позиции AIS, военных, помех GPS и FIRMS в этот раз загрузить не удалось. Попробуйте перезагрузить страницу или загляните в Telegram-канал.</p>',
    "loading": '<span id="map-generated">Загрузка недавних позиций…</span>',
    "lg_ais": "🚢</span> Суда AIS</div>",
    "lg_mil": "✈️</span> Военные воздушные суда</div>",
    "lg_jam": "🛰️</span> Ячейки помех GPS</div>",
    "lg_firms": "🔥</span> Тепловые точки</div>",
    "lg_cable": '<span class="legend-swatch line"></span> Подводные кабели (справка)</div>',
    "h2": "<h2>Как читать эту карту</h2>",
    "p_ais": "<h3>🚢 Суда AIS</h3>\n      <p>Позиции из короткого окна прослушивания aisstream.io при каждом сканировании — те суда, которые передавали данные именно в это окно, а не полный охват. Судно, показанное как военное, правоохранительное или невоенное, передаёт код типа, заявленный его собственным транспондером, а не проверенную личность. Ползунок времени под картой в любой момент показывает суда только одного, последнего сканирования — более старые наблюдения того же судна не накапливаются по мере его движения.</p>",
    "p_mil": "<h3>✈️ Военные воздушные суда</h3>\n      <p>Позиции ADS-B из бесплатного потока adsb.lol с пометкой «военные». Показывает только активно передающие воздушные суда — многие военные полёты выполняются с выключенным, подделанным или недоступным сигналом, поэтому это частичная картина, никогда не полный охват. Как и для судов AIS, ползунок времени в любой момент показывает только воздушные суда последнего сканирования, а не накопление всех прошлых наблюдений.</p>",
    "p_jam": "<h3>🛰️ Ячейки помех GPS</h3>\n      <p>Собственные ячейки H3 сервиса GPSJam с «высоким уровнем помех» (краудсорсинговые данные о точности GPS, сообщаемой самолётами), отмеченные в центре каждой ячейки. Коррелируют с реальными помехами, но не подтверждают их — а в этом регионе хронические фоновые помехи есть даже в обычный день. В отличие от судов и самолётов, каждая ячейка записывается только раз в сутки, поэтому ползунок времени накапливает их по всему окну, а не показывает только последнее сканирование.</p>",
    "p_firms": "<h3>🔥 Тепловые точки</h3>\n      <p>Обнаружения тепловых сигнатур спутниками NASA FIRMS (VIIRS). Необработанные тепловые данные, а не подтверждённая военная активность или угроза безопасности — лесные пожары, сельскохозяйственные палы и промышленные факелы вызывают обнаружение так же легко, как и что-либо другое. Каждое обнаружение записывается один раз, поэтому, как и ячейки помех GPS, они накапливаются на ползунке времени, а не показывают только последнее сканирование.</p>",
    "p_cable_h": "<h3>Подводные кабели и трубопроводы</h3>",
    "p_cable_1": "<p>Статический справочный слой, а не данные сканирования — реальные маршруты подводных телекоммуникационных кабелей и точки их выхода на берег в Балтийском регионе по данным",
    "p_cable_link": ">TeleGeography",
    "p_cable_2": "Submarine Cable Map</a> (© TeleGeography, CC BY-NC-SA 3.0), обрезанные по этому региону и встроенные в сайт, а не загружаемые в реальном времени. Показаны для контекста — это инфраструктура, которая в этом регионе время от времени повреждалась, — а не потому, что что-либо нанесённое поверх неё с ней связано.</p>",
    "p_off": "<h3>Не официальная система оповещения</h3>\n      <p>Если вы беспокоитесь о реальной чрезвычайной ситуации, всегда сначала проверяйте официальные каналы своей страны: Эстония — kriis.ee · Латвия — vugd.gov.lv · Литва — lt72.lt · Финляндия — 112.fi · Польша — gov.pl/web/rcb.</p>",
    "back": "← Назад на главную</a>",
    "footer": "Baltic Signal Monitor — независимый инструмент наблюдения, созданный частным лицом, а не официальный источник правительства, НАТО или разведки, и не связан ни с одним из них.",
    "sec": "Нашёл проблему безопасности?",
    "privacy": '<a href="/ru/privacy/">Приватность</a>',
}

NAV = {
    "et": ("Meetod", "Olek", "Kaart", "Redel (test)", "KKK"),
    "lv": ("Metode", "Statuss", "Karte", "Kāpnes (tests)", "BUJ"),
    "lt": ("Metodas", "Būsena", "Žemėlapis", "Laiptai (bandymas)", "DUK"),
    "ru": ("Метод", "Статус", "Карта", "Лестница (тест)", "Вопросы"),
}

# JS string block per language. Keep the keys identical to the English
# block in map/index.html; check() below fails the build if they differ.
STRINGS = {
    "lv": {
        "shipType": {35: "Militāras operācijas", 55: "Tiesībaizsardzība", 59: "Nekaujas kuģis (RR Res. 18)"},
        "navStatus": {2: "nevadāms", 3: "ierobežota manevrētspēja", 6: "uzsēdies uz sēkļa"},
        "layerAis": "🚢 AIS kuģi", "layerMil": "✈️ Militārie gaisa kuģi", "layerJam": "🛰️ GPS traucējumu šūnas",
        "layerFirms": "🔥 Termiskie karstie punkti", "layerCables": "Zemūdens kabeļi (atsaucei)", "layersLabel": "Kartes slāņi",
        "vessel": "AIS kuģis", "selfType": "Paša paziņotais tips: ", "navStatusLabel": "Navigācijas statuss: ",
        "noCallsign": "(bez izsaukuma signāla)", "jamCell": "GPS traucējumu šūna", "badGps": "% gaisa kuģu ziņo par sliktu GPS",
        "date": "Datums: ", "hotspot": "Termiskais karstais punkts", "confidence": "Ticamība: ",
        "months": ["janv.", "febr.", "marts", "apr.", "maijs", "jūn.", "jūl.", "aug.", "sept.", "okt.", "nov.", "dec."],
        "dayMonth": "function (d, m) { return d + '. ' + m; }",
        "through": "function (when, i, n) { return 'Aktivitāte līdz ' + when + ' — skenējums ' + i + ' no ' + n + '.'; }",
        "counts": "function (ships, aircraft, cells, spots) { return ships + ', ' + aircraft + ' (jaunākais skenējums) — ' + cells + ', ' + spots + ' (šajā logā).'; }",
        "ships": {"zero": "kuģu", "one": "kuģis", "other": "kuģi"},
        "aircraft": {"zero": "gaisa kuģu", "one": "gaisa kuģis", "other": "gaisa kuģi"},
        "cells": {"zero": "traucējumu šūnu", "one": "traucējumu šūna", "other": "traucējumu šūnas"},
        "spots": {"zero": "karsto punktu", "one": "karstais punkts", "other": "karstie punkti"},
        "nothing": "Šajā logā nav attēlotu pozīciju.",
        "generated": "function (when, h) { return 'Pozīcijas ģenerētas ' + when + ', aptver pēdējās ' + h + ' h.'; }",
        "unavailable": "Neseno pozīciju dati nav pieejami.",
        "cable": "Kabelis", "landing": "Krasta pieslēguma punkts", "subCable": "Zemūdens kabelis",
        "zoomIn": "Tuvināt", "zoomOut": "Tālināt", "closePopup": "Aizvērt", "osmContrib": "līdzautori",
    },
    "et": {
        "shipType": {35: "Sõjalised operatsioonid", 55: "Õiguskaitse", 59: "Mittevõitlev laev (RR Res. 18)"},
        "navStatus": {2: "juhitamatu", 3: "piiratud manööverdusvõimega", 6: "madalikul"},
        "layerAis": "🚢 AIS-laevad", "layerMil": "✈️ Sõjaväe õhusõidukid", "layerJam": "🛰️ GPS-häirete lahtrid",
        "layerFirms": "🔥 Termilised kuumkohad", "layerCables": "Veealused kaablid (viide)", "layersLabel": "Kaardikihid",
        "vessel": "AIS-laev", "selfType": "Enda teatatud tüüp: ", "navStatusLabel": "Navigatsiooniolek: ",
        "noCallsign": "(kutsungita)", "jamCell": "GPS-häirete lahter", "badGps": "% õhusõidukitest teatab halvast GPS-ist",
        "date": "Kuupäev: ", "hotspot": "Termiline kuumkoht", "confidence": "Usaldusväärsus: ",
        "months": ["jaan", "veebr", "märts", "apr", "mai", "juuni", "juuli", "aug", "sept", "okt", "nov", "dets"],
        "dayMonth": "function (d, m) { return d + '. ' + m; }",
        "through": "function (when, i, n) { return 'Tegevus kuni ' + when + ' — skann ' + i + '/' + n + '.'; }",
        "counts": "function (ships, aircraft, cells, spots) { return ships + ', ' + aircraft + ' (viimane skann) — ' + cells + ', ' + spots + ' (selles aknas).'; }",
        "ships": {"one": "laev", "other": "laeva"},
        "aircraft": {"one": "õhusõiduk", "other": "õhusõidukit"},
        "cells": {"one": "häirelahter", "other": "häirelahtrit"},
        "spots": {"one": "kuumkoht", "other": "kuumkohta"},
        "nothing": "Selles aknas pole ühtegi asukohta.",
        "generated": "function (when, h) { return 'Asukohad koostatud ' + when + ', hõlmates viimast ' + h + ' tundi.'; }",
        "unavailable": "Hiljutisi asukohaandmeid pole saadaval.",
        "cable": "Kaabel", "landing": "Maabumiskoht", "subCable": "Veealune kaabel",
        "zoomIn": "Suurenda", "zoomOut": "Vähenda", "closePopup": "Sulge", "osmContrib": "kaastöötajad",
    },
    "lt": {
        "shipType": {35: "Karinės operacijos", 55: "Teisėsauga", 59: "Nekovinis laivas (RR Res. 18)"},
        "navStatus": {2: "nevaldomas", 3: "ribotas manevringumas", 6: "užplaukęs ant seklumos"},
        "layerAis": "🚢 AIS laivai", "layerMil": "✈️ Kariniai orlaiviai", "layerJam": "🛰️ GPS trukdžių langeliai",
        "layerFirms": "🔥 Šiluminiai karštieji taškai", "layerCables": "Povandeniniai kabeliai (nuoroda)", "layersLabel": "Žemėlapio sluoksniai",
        "vessel": "AIS laivas", "selfType": "Paties nurodytas tipas: ", "navStatusLabel": "Navigacijos būsena: ",
        "noCallsign": "(be šaukinio)", "jamCell": "GPS trukdžių langelis", "badGps": "% orlaivių praneša apie prastą GPS",
        "date": "Data: ", "hotspot": "Šiluminis karštasis taškas", "confidence": "Patikimumas: ",
        "months": ["saus.", "vas.", "kov.", "bal.", "geg.", "birž.", "liep.", "rugp.", "rugs.", "spal.", "lapkr.", "gruod."],
        "dayMonth": "function (d, m) { return m + ' ' + d + ' d.'; }",
        "through": "function (when, i, n) { return 'Veikla iki ' + when + ' — nuskaitymas ' + i + ' iš ' + n + '.'; }",
        "counts": "function (ships, aircraft, cells, spots) { return ships + ', ' + aircraft + ' (naujausias nuskaitymas) — ' + cells + ', ' + spots + ' (šiame lange).'; }",
        "ships": {"one": "laivas", "few": "laivai", "many": "laivo", "other": "laivų"},
        "aircraft": {"one": "orlaivis", "few": "orlaiviai", "many": "orlaivio", "other": "orlaivių"},
        "cells": {"one": "trukdžių langelis", "few": "trukdžių langeliai", "many": "trukdžių langelio", "other": "trukdžių langelių"},
        "spots": {"one": "karštasis taškas", "few": "karštieji taškai", "many": "karštojo taško", "other": "karštųjų taškų"},
        "nothing": "Šiame lange padėčių nėra.",
        "generated": "function (when, h) { return 'Padėtys sugeneruotos ' + when + ', apima paskutines ' + h + ' val.'; }",
        "unavailable": "Naujausių padėčių duomenys nepasiekiami.",
        "cable": "Kabelis", "landing": "Išėjimo į krantą taškas", "subCable": "Povandeninis kabelis",
        "zoomIn": "Priartinti", "zoomOut": "Atitolinti", "closePopup": "Uždaryti", "osmContrib": "bendraautoriai",
    },
    "ru": {
        "shipType": {35: "Военные операции", 55: "Правоохранительные органы", 59: "Невоенное судно (RR Res. 18)"},
        "navStatus": {2: "не управляется", 3: "ограничено в возможности маневрировать", 6: "на мели"},
        "layerAis": "🚢 Суда AIS", "layerMil": "✈️ Военные воздушные суда", "layerJam": "🛰️ Ячейки помех GPS",
        "layerFirms": "🔥 Тепловые точки", "layerCables": "Подводные кабели (справка)", "layersLabel": "Слои карты",
        "vessel": "Судно AIS", "selfType": "Заявленный тип: ", "navStatusLabel": "Навигационный статус: ",
        "noCallsign": "(без позывного)", "jamCell": "Ячейка помех GPS", "badGps": "% самолётов сообщают о плохом GPS",
        "date": "Дата: ", "hotspot": "Тепловая точка", "confidence": "Достоверность: ",
        "months": ["янв.", "февр.", "марта", "апр.", "мая", "июня", "июля", "авг.", "сент.", "окт.", "нояб.", "дек."],
        "dayMonth": "function (d, m) { return d + ' ' + m; }",
        "through": "function (when, i, n) { return 'Активность по ' + when + ' — сканирование ' + i + ' из ' + n + '.'; }",
        "counts": "function (ships, aircraft, cells, spots) { return ships + ', ' + aircraft + ' (последнее сканирование) — ' + cells + ', ' + spots + ' (в этом окне).'; }",
        "ships": {"one": "судно", "few": "судна", "many": "судов", "other": "судна"},
        "aircraft": {"one": "воздушное судно", "few": "воздушных судна", "many": "воздушных судов", "other": "воздушного судна"},
        "cells": {"one": "ячейка помех", "few": "ячейки помех", "many": "ячеек помех", "other": "ячейки помех"},
        "spots": {"one": "тепловая точка", "few": "тепловые точки", "many": "тепловых точек", "other": "тепловой точки"},
        "nothing": "В этом окне нет нанесённых позиций.",
        "generated": "function (when, h) { return 'Позиции сформированы ' + when + ', охватывают последние ' + h + ' ч.'; }",
        "unavailable": "Данные о недавних позициях недоступны.",
        "cable": "Кабель", "landing": "Точка выхода на берег", "subCable": "Подводный кабель",
        "zoomIn": "Приблизить", "zoomOut": "Отдалить", "closePopup": "Закрыть", "osmContrib": "участники",
    },
}

FUNCS = ("through", "counts", "generated", "dayMonth")


def js_value(key, v):
    if key in FUNCS:
        return v  # already JS source
    return json.dumps(v, ensure_ascii=False)


def strings_block(lang):
    s = STRINGS[lang]
    body = ",\n".join("    %s: %s" % (k, js_value(k, v)) for k, v in s.items())
    return ("  // BEGIN MAP STRINGS\n  // Generated by tools/map_pages.py -- edit the STRINGS table there.\n"
            "  var T = {\n" + body + "\n  };\n  // END MAP STRINGS")


def flex(en):
    """Regex for an English chunk where any whitespace run matches any other."""
    parts = re.split(r"\s+", en.strip())
    return re.compile(r"\s+".join(re.escape(p) for p in parts))


def english_keys(src):
    m = re.search(r"// BEGIN MAP STRINGS\n(.*?)// END MAP STRINGS", src, re.S)
    if not m:
        sys.exit("map/index.html: MAP STRINGS block not found")
    keys = re.findall(r"^\s{4}(\w+):", m.group(1), re.M) + re.findall(r",\s(\w+):", m.group(1))
    # Skip keys of nested objects: AIS code numbers and plural categories.
    nested = {"zero", "one", "two", "few", "many", "other"}
    return [k for k in keys if not k.isdigit() and k not in nested]


def build(src, lang):
    t = src
    tr = TR[lang]
    missing = [k for k, _ in EN_KEYS if k not in tr]
    if missing:
        sys.exit("%s: no translation for %s" % (lang, missing))
    # Head/meta strings appear several times (title, og, twitter, ld+json):
    # replace every occurrence, but require at least one.
    for key in ("title", "desc_meta_tail", "desc_og_tail", "desc", "twitter"):
        en = dict(EN_KEYS)[key]
        if en not in t:
            sys.exit("%s: %r not found in map/index.html" % (lang, key))
        t = t.replace(en, tr[key])
    for key, en in EN_KEYS:
        if key in ("title", "desc_meta_tail", "desc_og_tail", "desc", "twitter"):
            continue
        rx = flex(en)
        n = len(rx.findall(t))
        if n != 1:
            sys.exit("%s: pair %r matched %d times (expected 1) -- the English in "
                     "map/index.html changed; update tools/map_pages.py" % (lang, key, n))
        t = rx.sub(lambda _m: tr[key], t)
    # Script strings.
    t, n = re.subn(r"  // BEGIN MAP STRINGS\n.*?// END MAP STRINGS", lambda _m: strings_block(lang), t, flags=re.S)
    assert n == 1
    # Page furniture.
    rep = [
        ('<html lang="en">', '<html lang="%s">' % lang),
        ('<link rel="canonical" href="https://balticsignalmonitor.com/map/">',
         '<link rel="canonical" href="https://balticsignalmonitor.com/%s/map/">' % lang),
        ('<meta property="og:url" content="https://balticsignalmonitor.com/map/">',
         '<meta property="og:url" content="https://balticsignalmonitor.com/%s/map/">' % lang),
        ('"url": "https://balticsignalmonitor.com/map/"', '"url": "https://balticsignalmonitor.com/%s/map/"' % lang),
        ('"inLanguage": "en"', '"inLanguage": "%s"' % lang),
        ('<a class="wordmark" href="/"', '<a class="wordmark" href="/%s/"' % lang),
        ('<a class="back" href="/">', '<a class="back" href="/%s/">' % lang),
    ]
    method, status, mapn, ladder, faq = NAV[lang]
    rep += [
        ('<a href="/#how">Method</a>', '<a href="/%s/#how">%s</a>' % (lang, method)),
        ('<a href="/#status">Status</a>', '<a href="/%s/#status">%s</a>' % (lang, status)),
        ('<a href="/map/" class="active">Map</a>', '<a href="/%s/map/" class="active">%s</a>' % (lang, mapn)),
        ('<a href="/ladder/">Ladder (test)</a>', '<a href="/%s/ladder/">%s</a>' % (lang, ladder)),
        ('<a href="/#faq">FAQ</a>', '<a href="/%s/#faq">%s</a>' % (lang, faq)),
        ('<a href="/map/" class="active">EN</a>', '<a href="/map/">EN</a>'),
        ('<a href="/%s/map/">%s</a>' % (lang, lang.upper()),
         '<a href="/%s/map/" class="active">%s</a>' % (lang, lang.upper())),
    ]
    for old, new in rep:
        if old.startswith('"inLanguage"') and old not in t:
            continue  # optional
        c = t.count(old)
        if c != 1:
            sys.exit("%s: furniture %r found %d times" % (lang, old, c))
        t = t.replace(old, new)
    return t


def check(src):
    en = english_keys(src)
    for lang in LANGS:
        got = list(STRINGS[lang])
        if set(got) != set(en):
            sys.exit("%s: STRINGS keys differ from map/index.html: missing %s, extra %s"
                     % (lang, sorted(set(en) - set(got)), sorted(set(got) - set(en))))


def main():
    src = open(SRC, encoding="utf-8").read()
    check(src)
    out = {lang: build(src, lang) for lang in LANGS}  # all or nothing
    for lang, t in out.items():
        d = os.path.join(ROOT, lang, "map")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(t)
        print("wrote %s/map/index.html (%d bytes, %d pairs)" % (lang, len(t.encode()), len(EN_KEYS)))


if __name__ == "__main__":
    main()
