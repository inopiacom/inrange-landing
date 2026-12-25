#!/usr/bin/env python3
"""getinrange.ai/test — playful landing page in front of the tester sign-up form (Jonas 2026-12-25 15:13).

Copy rule (Jonas 15:30/15:32): no "game"/"spel"/XP/level/power-up words anywhere (challenges/utmaningar are fine; "gamification" only in Jonas's hello line, Jonas 15:34); the game feel lives in the design.
Generates static pages (GitHub Pages, no build step on the server):
  test/index.html        picks the language (?lang=… → browser language → en) and forwards ?src=… to /test/<lang>/
  test/<lang>/index.html one page per app language (sv en es de fr tr), each with its own title/description/OG image
  og/test-<lang>.jpg     1200×630 share image per language (rendered with headless Chrome, see og.html below)
The "Bli testare" button goes to https://reply.getinrange.ai/test?lang=<lang>&src=<src> (src cleaned the same way
Reply does: a-z 0-9 _ -, max 60). Edit the copy in T below, then: python3 tools/test-page/build.py [--og]
Copy rules: short and personal (Jonas 2026-12-25 15:05), "inRange" with a small i, no invented numbers,
"not a medical device, no doses".
"""
import html
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FORM = "https://reply.getinrange.ai/test"
LANGS = ["en", "sv", "es", "de", "fr", "tr"]
NAMES = {"en": "English", "sv": "Svenska", "es": "Español", "de": "Deutsch", "fr": "Français", "tr": "Türkçe"}
LOCALE = {"en": "en_US", "sv": "sv_SE", "es": "es_ES", "de": "de_DE", "fr": "fr_FR", "tr": "tr_TR"}

T = {
    "sv": dict(
        title="Bli testare för inRange",
        h1a="Testa inRange", h1b="före alla andra.",
        lead="En app som gör diabetesvardagen lite roligare, och låter dina närmaste heja på dig.",
        hi="Hej! Jag heter Jonas och har själv diabetes. Jag brinner för gamification och bygger inRange för att hjälpa andra med diabetes, och deras nära och kära, att hålla motivationen uppe.",
        values=[("🔥", "Utmaningar som engagerar", "Små dagliga utmaningar, gärna tillsammans med dem som hejar på dig."),
                ("📣", "Hejarlag", "De som stöttar dig ser vinsterna, inte varje värde."),
                ("🤖", "AI-coach", "Lär sig vad som funkar för just dig."),
                ("🎁", "Gratis", "Allt i appen är gratis under testet.")],
        who="Vi söker dig som har typ 1 eller typ 2 med CGM (från 14 år), och dig som stöttar någon som har det.",
        ask="Vi ber om en sak: en kommentar i veckan om hur det går.",
        cta="Bli testare", cta_sub="Tar en minut att fylla i.",
        disc="Inte ett medicintekniskt hjälpmedel. Inga doser.",
        desc="Testa inRange gratis: utmaningar som engagerar, hejarlag och en AI-coach för livet med diabetes. Vi söker testare med typ 1 eller typ 2 och CGM, och de som stöttar dem.",
        og1="Bli testare", og2="för inRange"),
    "en": dict(
        title="Become an inRange tester",
        h1a="Try inRange", h1b="before everyone else.",
        lead="An app that makes everyday life with diabetes a bit more fun, and lets the people close to you cheer you on.",
        hi="Hi! I'm Jonas. I live with diabetes myself and I'm passionate about gamification. I'm building inRange to help people with diabetes, and the people who love them, stay motivated.",
        values=[("🔥", "Challenges that keep you going", "Small daily challenges, together with the people cheering you on."),
                ("📣", "Cheer Team", "The people who support you see the wins, not every number."),
                ("🤖", "AI coach", "Learns what works for you."),
                ("🎁", "Free", "Everything in the app is free during the test.")],
        who="We're looking for people with type 1 or type 2 on a CGM (from age 14), and the people who support them.",
        ask="All we ask: one comment a week on how it's going.",
        cta="Become a tester", cta_sub="Takes a minute to fill in.",
        disc="Not a medical device. No dosing advice.",
        desc="Try inRange for free: challenges that keep you going, a Cheer Team and an AI coach for life with diabetes. We're looking for testers with type 1 or type 2 on a CGM, and the people who support them.",
        og1="Become a tester", og2="for inRange"),
    "es": dict(
        title="Hazte tester de inRange",
        h1a="Prueba inRange", h1b="antes que nadie.",
        lead="Una app que hace el día a día con diabetes un poco más divertido, y deja que tu gente te anime.",
        hi="¡Hola! Soy Jonas y vivo con diabetes. Me apasiona la gamificación y estoy creando inRange para ayudar a las personas con diabetes, y a quienes las quieren, a mantener la motivación.",
        values=[("🔥", "Retos que te enganchan", "Pequeños retos diarios, junto a quienes te animan."),
                ("📣", "Tu equipo", "Quienes te apoyan ven tus logros, no cada valor."),
                ("🤖", "Coach con IA", "Aprende lo que te funciona a ti."),
                ("🎁", "Gratis", "Todo en la app es gratis durante la prueba.")],
        who="Buscamos personas con diabetes tipo 1 o tipo 2 que usan un MCG (desde los 14 años), y a quienes las apoyan.",
        ask="Solo pedimos una cosa: un comentario a la semana sobre cómo te va.",
        cta="Quiero ser tester", cta_sub="Se rellena en un minuto.",
        disc="No es un producto sanitario. Sin dosis.",
        desc="Prueba inRange gratis: retos que te enganchan, tu equipo de ánimo y un coach con IA para la vida con diabetes. Buscamos testers con tipo 1 o tipo 2 y MCG, y a quienes los apoyan.",
        og1="Hazte tester", og2="de inRange"),
    "de": dict(
        title="Werde Tester für inRange",
        h1a="Teste inRange", h1b="vor allen anderen.",
        lead="Eine App, die den Alltag mit Diabetes ein bisschen schöner macht, und bei der deine Liebsten dich anfeuern.",
        hi="Hallo! Ich bin Jonas und habe selbst Diabetes. Ich liebe Gamification und baue gerade inRange, damit Menschen mit Diabetes und ihre Liebsten motiviert bleiben.",
        values=[("🔥", "Challenges, die dranbleiben lassen", "Kleine tägliche Challenges, gern zusammen mit denen, die dich anfeuern."),
                ("📣", "Cheer Team", "Wer dich unterstützt, sieht die Erfolge, nicht jeden Wert."),
                ("🤖", "KI-Coach", "Lernt, was für dich funktioniert."),
                ("🎁", "Kostenlos", "Während des Tests ist alles in der App kostenlos.")],
        who="Wir suchen Menschen mit Typ 1 oder Typ 2 und CGM (ab 14 Jahren) und alle, die sie unterstützen.",
        ask="Wir bitten nur um eins: einen Kommentar pro Woche, wie es läuft.",
        cta="Tester werden", cta_sub="Dauert eine Minute.",
        disc="Kein Medizinprodukt. Keine Dosierungen.",
        desc="Teste inRange kostenlos: Challenges, die dranbleiben lassen, ein Cheer Team und ein KI-Coach für das Leben mit Diabetes. Wir suchen Tester mit Typ 1 oder Typ 2 und CGM, und alle, die sie unterstützen.",
        og1="Werde Tester", og2="für inRange"),
    "fr": dict(
        title="Devenez testeur d'inRange",
        h1a="Testez inRange", h1b="avant tout le monde.",
        lead="Une app qui rend le quotidien avec le diabète un peu plus fun, et qui laisse vos proches vous encourager.",
        hi="Bonjour ! Je m'appelle Jonas et je vis moi-même avec le diabète. Passionné de gamification, je crée inRange pour aider les personnes diabétiques, et ceux qui les aiment, à garder la motivation.",
        values=[("🔥", "Des défis qui motivent", "De petits défis quotidiens, avec ceux qui vous encouragent."),
                ("📣", "Supporters", "Ceux qui vous soutiennent voient vos victoires, pas chaque valeur."),
                ("🤖", "Coach IA", "Apprend ce qui marche pour vous."),
                ("🎁", "Gratuit", "Tout est gratuit dans l'app pendant le test.")],
        who="Nous cherchons des personnes avec un diabète de type 1 ou 2 sous capteur (CGM, dès 14 ans), et celles qui les soutiennent.",
        ask="Une seule demande : un commentaire par semaine sur comment ça se passe.",
        cta="Devenir testeur", cta_sub="Une minute pour remplir.",
        disc="Pas un dispositif médical. Aucune dose.",
        desc="Testez inRange gratuitement : des défis qui motivent, des supporters et un coach IA pour la vie avec le diabète. Nous cherchons des testeurs de type 1 ou 2 sous capteur, et ceux qui les soutiennent.",
        og1="Devenez testeur", og2="d'inRange"),
    "tr": dict(
        title="inRange test kullanıcısı ol",
        h1a="inRange'i", h1b="herkesten önce dene.",
        lead="Diyabetle günlük hayatı biraz daha eğlenceli hale getiren ve yakınlarının seni desteklemesini sağlayan bir uygulama.",
        hi="Merhaba! Ben Jonas, ben de diyabetle yaşıyorum. Oyunlaştırmaya tutkuyla bağlıyım ve inRange'i diyabetli insanların ve onları sevenlerin motivasyonunu korumak için geliştiriyorum.",
        values=[("🔥", "Seni motive eden görevler", "Küçük günlük görevler, seni destekleyenlerle birlikte."),
                ("📣", "Destek ekibi", "Seni destekleyenler her değeri değil, başarılarını görür."),
                ("🤖", "Yapay zekâ koçu", "Sana neyin iyi geldiğini öğrenir."),
                ("🎁", "Ücretsiz", "Test süresince uygulamadaki her şey ücretsiz.")],
        who="Tip 1 veya tip 2 diyabeti olan ve CGM kullananları (14 yaş ve üstü) ve onlara destek olanları arıyoruz.",
        ask="Tek isteğimiz: haftada bir, nasıl gittiğine dair bir yorum.",
        cta="Test kullanıcısı ol", cta_sub="Doldurmak bir dakika sürer.",
        disc="Tıbbi cihaz değildir. Doz önerisi yoktur.",
        desc="inRange'i ücretsiz dene: seni motive eden görevler, destek ekibi ve diyabetle yaşam için bir yapay zekâ koçu. Tip 1 veya tip 2 ve CGM kullanan test kullanıcılarını ve onlara destek olanları arıyoruz.",
        og1="Test kullanıcısı ol", og2="inRange için"),
}

# Jonas 2026-12-25 15:35: "korta ner texten ytterligare". Shortest versions, replace the fields above.
SHORT = {
    "sv": dict(lead="Diabetesvardagen lite roligare, med dina närmaste som hejar.",
               hi="Hej! Jag heter Jonas, har själv diabetes och brinner för gamification. Jag bygger inRange för att hjälpa oss och våra nära att hålla motivationen uppe.",
               values=[("🔥", "Utmaningar som engagerar", "Dagliga, gärna med hejarlaget."),
                       ("📣", "Hejarlag", "Ser vinsterna, inte varje värde."),
                       ("🤖", "AI-coach", "Lär sig vad som funkar för dig."),
                       ("🎁", "Gratis", "Under hela testet.")],
               who="För dig med typ 1 eller typ 2 och CGM (från 14 år), och dig som stöttar.",
               ask="Vi ber om en kommentar i veckan.", cta_sub="Tar en minut."),
    "en": dict(lead="Life with diabetes, a bit more fun, with your people cheering you on.",
               hi="Hi! I'm Jonas. I have diabetes and a passion for gamification. I'm building inRange to help us, and the people who love us, stay motivated.",
               values=[("🔥", "Challenges that keep you going", "Small and daily, with your Cheer Team."),
                       ("📣", "Cheer Team", "They see the wins, not every number."),
                       ("🤖", "AI coach", "Learns what works for you."),
                       ("🎁", "Free", "For the whole test.")],
               who="For people with type 1 or type 2 on a CGM (14+), and those who support them.",
               ask="We ask for one comment a week.", cta_sub="Takes a minute."),
    "es": dict(lead="El día a día con diabetes, más divertido, con tu gente animándote.",
               hi="¡Hola! Soy Jonas, tengo diabetes y me apasiona la gamificación. Estoy creando inRange para ayudarnos, a nosotros y a quienes nos quieren, a seguir motivados.",
               values=[("🔥", "Retos que te enganchan", "Cada día, con tu equipo."),
                       ("📣", "Tu equipo", "Ven tus logros, no cada valor."),
                       ("🤖", "Coach con IA", "Aprende lo que te funciona."),
                       ("🎁", "Gratis", "Durante toda la prueba.")],
               who="Para personas con tipo 1 o tipo 2 y MCG (desde 14 años), y quienes las apoyan.",
               ask="Te pedimos un comentario a la semana.", cta_sub="Un minuto."),
    "de": dict(lead="Diabetes-Alltag, ein bisschen schöner, und deine Liebsten feuern dich an.",
               hi="Hallo! Ich bin Jonas, habe Diabetes und liebe Gamification. Ich baue inRange, damit wir und unsere Liebsten motiviert bleiben.",
               values=[("🔥", "Challenges, die motivieren", "Täglich, mit deinem Cheer Team."),
                       ("📣", "Cheer Team", "Sieht Erfolge, nicht jeden Wert."),
                       ("🤖", "KI-Coach", "Lernt, was für dich passt."),
                       ("🎁", "Kostenlos", "Während des ganzen Tests.")],
               who="Für Menschen mit Typ 1 oder Typ 2 und CGM (ab 14) und alle, die sie unterstützen.",
               ask="Wir bitten um einen Kommentar pro Woche.", cta_sub="Dauert eine Minute."),
    "fr": dict(lead="Le quotidien avec le diabète, plus fun, avec vos proches qui vous encouragent.",
               hi="Bonjour ! Je suis Jonas, diabétique et passionné de gamification. Je crée inRange pour nous aider, nous et nos proches, à rester motivés.",
               values=[("🔥", "Des défis qui motivent", "Chaque jour, à plusieurs."),
                       ("📣", "Supporters", "Vos victoires, pas chaque valeur."),
                       ("🤖", "Coach IA", "Apprend ce qui marche pour vous."),
                       ("🎁", "Gratuit", "Pendant tout le test.")],
               who="Pour les personnes avec un diabète de type 1 ou 2 sous capteur (dès 14 ans), et ceux qui les soutiennent.",
               ask="On vous demande un commentaire par semaine.", cta_sub="Une minute."),
    "tr": dict(lead="Diyabetle günlük hayat biraz daha eğlenceli, sevdiklerin de seni destekliyor.",
               hi="Merhaba! Ben Jonas, diyabetim var ve oyunlaştırmaya tutkuyla bağlıyım. inRange'i, bizim ve sevdiklerimizin motivasyonunu korumak için geliştiriyorum.",
               values=[("🔥", "Seni motive eden görevler", "Her gün, destek ekibinle."),
                       ("📣", "Destek ekibi", "Başarıları görür, her değeri değil."),
                       ("🤖", "Yapay zekâ koçu", "Sana neyin iyi geldiğini öğrenir."),
                       ("🎁", "Ücretsiz", "Test boyunca.")],
               who="Tip 1 veya tip 2 diyabeti olup CGM kullananlar (14+) ve onlara destek olanlar için.",
               ask="Haftada bir yorum rica ediyoruz.", cta_sub="Bir dakika sürer."),
}
for _l, _d in SHORT.items():
    T[_l].update(_d)

# Jonas 2026-12-25 15:37: tap Ember → sheet with all 11 AI coaches and one short superpower line each.
# Lines condensed from docs/coach-personas.md (inrange-backend PR #490). AI coaches, no medical claims, no game words.
COACH_ORDER = ["luma", "iris", "ava", "milo", "ivy", "kai", "zephyr", "blaze", "ember", "ren", "yuki"]
COACH_NAMES = {c: c.capitalize() for c in COACH_ORDER}
POWERS = {
 "sv": ["Minns det du berättade för veckor sedan.", "Gör en rörig vecka till ett nästa steg.", "Ser helheten, inte bara i dag.",
        "Hittar det lätta, aldrig på din bekostnad.", "Missar aldrig en vinst, hur liten den än är.", "Gör ”jag borde…” till en utmaning.",
        "Hjälper dig se mönstret själv.", "Svaret först, en mening om varför.", "Gör dina dagar till små experiment.",
        "Visar vad som upprepas, dag för dag.", "Lyssnar först, i din takt."],
 "en": ["Remembers what you told her weeks ago.", "Turns a messy week into one next step.", "Sees the long view, not just today.",
        "Finds the light side, never at your expense.", "Never misses a win, however small.", "Turns “I should…” into a challenge.",
        "Helps you spot the pattern yourself.", "Answer first, one sentence of why.", "Turns your days into small experiments.",
        "Shows you what repeats, day by day.", "Listens first, at your pace."],
 "es": ["Recuerda lo que le contaste hace semanas.", "Convierte una semana caótica en un siguiente paso.", "Ve el conjunto, no solo el hoy.",
        "Busca el lado ligero, nunca a tu costa.", "No se le escapa ningún logro, por pequeño que sea.", "Convierte un “debería…” en un reto.",
        "Te ayuda a ver el patrón por ti mismo.", "Primero la respuesta, luego una frase de por qué.", "Convierte tus días en pequeños experimentos.",
        "Te muestra lo que se repite, día a día.", "Escucha primero, a tu ritmo."],
 "de": ["Erinnert sich an das, was du vor Wochen erzählt hast.", "Macht aus einer chaotischen Woche einen nächsten Schritt.", "Sieht das große Ganze, nicht nur heute.",
        "Findet die leichte Seite, nie auf deine Kosten.", "Übersieht keinen Erfolg, egal wie klein.", "Macht aus „ich sollte…“ eine Challenge.",
        "Hilft dir, das Muster selbst zu sehen.", "Erst die Antwort, dann ein Satz zum Warum.", "Macht deine Tage zu kleinen Experimenten.",
        "Zeigt dir, was sich wiederholt, Tag für Tag.", "Hört zuerst zu, in deinem Tempo."],
 "fr": ["Se souvient de ce que vous lui avez dit il y a des semaines.", "Transforme une semaine chaotique en une prochaine étape.", "Voit le long terme, pas seulement aujourd'hui.",
        "Trouve le côté léger, jamais à vos dépens.", "Ne rate aucune victoire, même petite.", "Transforme « je devrais… » en défi.",
        "Vous aide à repérer le schéma vous-même.", "La réponse d'abord, puis une phrase pour le pourquoi.", "Transforme vos journées en petites expériences.",
        "Vous montre ce qui se répète, jour après jour.", "Écoute d'abord, à votre rythme."],
 "tr": ["Haftalar önce anlattığını hatırlar.", "Karışık bir haftayı tek bir sonraki adıma çevirir.", "Sadece bugünü değil, büyük resmi görür.",
        "İşin hafif tarafını bulur, asla senin aleyhine değil.", "Ne kadar küçük olursa olsun hiçbir başarıyı kaçırmaz.", "“Yapmalıyım…”ı bir göreve çevirir.",
        "Kalıbı kendin görmene yardım eder.", "Önce cevap, sonra tek cümleyle neden.", "Günlerini küçük deneylere çevirir.",
        "Gün gün neyin tekrarlandığını gösterir.", "Önce dinler, senin hızında."],
}
SHEET = {
 "sv": dict(tap="Möt alla", aria="Visa alla AI-coacher", title="Möt AI-coacherna", sub="11 AI-coacher. Välj den som passar dig.",
            note="AI, inte människor. Inga medicinska råd, inga doser.", close="Stäng"),
 "en": dict(tap="Meet all", aria="Show all AI coaches", title="Meet the AI coaches", sub="11 AI coaches. Pick the one that suits you.",
            note="AI, not people. No medical advice, no doses.", close="Close"),
 "es": dict(tap="Ver todos", aria="Ver todos los coaches con IA", title="Conoce a los coaches con IA", sub="11 coaches con IA. Elige el que va contigo.",
            note="IA, no personas. Sin consejos médicos ni dosis.", close="Cerrar"),
 "de": dict(tap="Alle sehen", aria="Alle KI-Coaches anzeigen", title="Lerne die KI-Coaches kennen", sub="11 KI-Coaches. Such dir den aus, der zu dir passt.",
            note="KI, keine Menschen. Keine medizinischen Ratschläge, keine Dosierungen.", close="Schließen"),
 "fr": dict(tap="Tous les voir", aria="Voir tous les coachs IA", title="Découvrez les coachs IA", sub="11 coachs IA. Choisissez celui qui vous va.",
            note="Des IA, pas des personnes. Aucun conseil médical, aucune dose.", close="Fermer"),
 "tr": dict(tap="Hepsini gör", aria="Tüm yapay zekâ koçlarını göster", title="Yapay zekâ koçlarıyla tanış", sub="11 yapay zekâ koçu. Sana uyanı seç.",
            note="Yapay zekâ, insan değil. Tıbbi tavsiye ve doz yok.", close="Kapat"),
}

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-text-size-adjust:100%}
body{font-family:Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",system-ui,sans-serif;color:#062E35;
  background:linear-gradient(160deg,#2ED3B7 0%,#8FE88A 45%,#CCF03C 100%);min-height:100vh}
a{color:inherit}
.sr{position:absolute;width:1px;height:1px;margin:-1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0}
.wrap{max-width:560px;margin:0 auto;padding:18px 18px 28px}
.top{display:flex;justify-content:space-between;align-items:center}
.top img{height:30px;width:auto}
.langs{display:flex;gap:4px;flex-wrap:wrap;justify-content:flex-end}
.langs a{font:800 12px/1 Nunito,Inter,sans-serif;text-decoration:none;padding:6px 7px;border-radius:9px;background:rgba(255,255,255,.55)}
.langs a.on{background:#062E35;color:#CCF03C}
.hero{text-align:center;margin-top:10px}
.beta{width:170px;height:auto;margin:0 auto -6px;display:block}
h1{font:900 40px/1.04 Nunito,Inter,sans-serif;letter-spacing:-.5px}
h1 span{display:inline-block;background:#fff;border:3px solid #062E35;border-radius:16px;padding:0 10px;margin-top:6px;box-shadow:0 5px 0 #062E35}
.lead{font-size:18px;line-height:1.45;font-weight:600;margin-top:16px}
.btn{display:block;text-align:center;text-decoration:none;font:900 22px/1 Nunito,Inter,sans-serif;background:#CCF03C;color:#062E35;
  border:4px solid #062E35;border-radius:20px;padding:18px 16px;box-shadow:0 7px 0 #062E35;margin-top:22px;transition:transform .08s,box-shadow .08s}
.btn:active{transform:translateY(5px);box-shadow:0 2px 0 #062E35}
.btn.pink{background:#FF8CC6}
.sub{text-align:center;font-size:14px;font-weight:600;margin-top:12px}
.vals{display:grid;grid-template-columns:1fr;gap:12px;margin-top:24px}
.v{background:#fff;border:3px solid #062E35;border-radius:20px;padding:12px 14px;box-shadow:0 6px 0 #062E35;display:grid;grid-template-columns:44px 1fr;column-gap:12px;align-items:center;text-align:left}
.v .i{grid-row:span 2}
.v .i{width:44px;height:44px;border-radius:14px;border:3px solid #062E35;display:flex;align-items:center;justify-content:center;font-size:23px;line-height:1}
.v .i img{width:38px;height:38px;border-radius:50%}
.v b{display:block;font:900 17px/1.15 Nunito,Inter,sans-serif}
.v p{font-size:14px;line-height:1.3;margin-top:2px;font-weight:500}
.c1 .i{background:#CCF03C}.c2 .i{background:#FF8CC6}.c3 .i{background:#B9A6F2}.c4 .i{background:#FFC21A}
.box{background:#062E35;color:#fff;border-radius:22px;padding:18px 18px;margin-top:24px;box-shadow:0 6px 0 #7C3AED}
.box p{font-size:16px;line-height:1.45}
.box p+p{margin-top:10px;color:#CCF03C;font-weight:700}
.me{display:flex;gap:12px;align-items:center;margin-top:22px;background:rgba(255,255,255,.6);border-radius:18px;padding:10px 14px}
.me img{width:56px;height:56px;border-radius:50%;border:3px solid #062E35;flex:none}
.me p{font-size:15px;line-height:1.4;font-weight:600;text-align:left}
.disc{text-align:center;font-size:13px;font-weight:600;margin-top:20px;opacity:.85}
.foot{text-align:center;font-size:12px;margin-top:8px;opacity:.75}

.v.tap{cursor:pointer}
.v.tap .i{position:relative;background:#FF8CC6;animation:pulse 2.2s ease-in-out infinite}
.v.tap .i::after{content:attr(data-tap);position:absolute;bottom:-9px;left:50%;transform:translateX(-50%);white-space:nowrap;
 font:900 9.5px/1 Nunito,Inter,sans-serif;background:#062E35;color:#CCF03C;border-radius:6px;padding:2px 5px}
.v.tap:focus-visible{outline:4px solid #7C3AED;outline-offset:3px}
.sh-list:focus-visible{outline:4px solid #7C3AED;outline-offset:-4px}
@keyframes pulse{0%,100%{box-shadow:0 0 0 0 rgba(124,58,237,.55)}50%{box-shadow:0 0 0 8px rgba(124,58,237,0)}}
dialog.sheet{position:fixed;inset:auto 0 0 0;margin:0 auto;width:100%;max-width:560px;max-height:88vh;border:4px solid #062E35;border-bottom:0;
 border-radius:26px 26px 0 0;padding:0;background:#fff;color:#062E35;overflow:hidden}
dialog.sheet::backdrop{background:rgba(6,46,53,.55)}
.sh{display:flex;flex-direction:column;max-height:88vh}
.sh-top{padding:12px 18px 10px;border-bottom:3px solid #062E35;background:linear-gradient(135deg,#2ED3B7,#CCF03C);position:relative}
.sh-top .grab{width:44px;height:5px;border-radius:3px;background:#062E35;opacity:.35;margin:0 auto 8px}
.sh-top h2{font:900 23px/1.15 Nunito,Inter,sans-serif;padding-right:44px}
.sh-top p{font-size:14px;font-weight:600;margin-top:3px}
.sh-x{position:absolute;top:12px;right:12px;width:40px;height:40px;border-radius:12px;border:3px solid #062E35;background:#fff;
 font:900 22px/1 Nunito,Inter,sans-serif;color:#062E35;cursor:pointer}
.sh-list{overflow-y:auto;padding:8px 16px 4px;-webkit-overflow-scrolling:touch}
.co{display:flex;gap:12px;align-items:center;padding:9px 0;border-bottom:2px solid #EEF3F1}
.co:last-child{border-bottom:0}
.co img{width:52px;height:52px;border-radius:50%;border:3px solid #062E35;flex:none;background:#E8F7F4}
.co b{display:block;font:900 17px/1.1 Nunito,Inter,sans-serif}
.co .d{display:block;font-size:14px;line-height:1.3;margin-top:2px}
.ai-tag{display:inline-block;font:900 10px/1 Nunito,Inter,sans-serif;letter-spacing:.5px;background:#FF8CC6;border:2px solid #062E35;border-radius:5px;padding:2px 5px;margin-left:6px;vertical-align:2px}
.sh-foot{padding:10px 16px 18px;border-top:3px solid #062E35;background:#FAF5EE}
.sh-foot p{font-size:12.5px;font-weight:600;text-align:center}
.sh-foot .btn{margin-top:10px;padding:15px 12px;font-size:20px}
body.lock{overflow:hidden}
@media (min-width:900px){dialog.sheet{inset:0;margin:auto;border-bottom:4px solid #062E35;border-radius:26px;max-height:84vh}.sh{max-height:84vh}}
@media (prefers-reduced-motion:reduce){.v.tap .i{animation:none}}
@media (min-width:900px){
 .wrap{max-width:1040px;padding:28px 40px 40px}
 .grid{display:grid;grid-template-columns:1.05fr 1fr;gap:44px;align-items:start;margin-top:10px}
 .hero{text-align:left;margin-top:26px}
 .beta{width:230px;margin:0 0 -6px}
 h1{font-size:60px}
 .lead{font-size:20px}
 .btn{display:inline-block;padding:20px 40px}
 .sub{text-align:left}
 .vals{margin-top:34px;grid-template-columns:1fr 1fr}
 .disc{text-align:left}
}
@media (prefers-reduced-motion:reduce){.btn{transition:none}}
"""

JS = """<script>
(function(){var q=new URLSearchParams(location.search),s=(q.get('src')||'').toLowerCase().replace(/[^a-z0-9_\\-]/g,'').slice(0,60),
L=document.documentElement.lang,u='%s?lang='+L+(s?'&src='+encodeURIComponent(s):'');
document.querySelectorAll('a[data-form]').forEach(function(a){a.href=u});
if(s)document.querySelectorAll('a[data-lang]').forEach(function(a){a.href=a.getAttribute('href')+'?src='+encodeURIComponent(s)});})();
</script>""" % FORM

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="preload" as="style" href="https://fonts.googleapis.com/css2?family=Inter:wght@500;600;700&amp;family=Nunito:wght@800;900&amp;display=swap" '
         'onload="this.onload=null;this.rel=\'stylesheet\'">'
         '<noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@500;600;700&amp;family=Nunito:wght@800;900&amp;display=swap"></noscript>')


def e(s):
    return html.escape(s, quote=True)


def page(lang: str) -> str:
    t = T[lang]
    url = f"https://getinrange.ai/test/{lang}/"
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="https://getinrange.ai/test/{l}/">' for l in LANGS)
    langs = "".join(f'<a data-lang href="/test/{l}/" class="{"on" if l == lang else ""}" lang="{l}" aria-label="{l.upper()}, {NAMES[l]}"{' aria-current="page"' if l == lang else ""}>{l.upper()}</a>' for l in LANGS)
    vals = ""
    for k, (ic, h, p) in enumerate(t["values"], 1):
        icon = '<img src="/assets/test/ember.webp" alt="Ember" width="38" height="38">' if k == 3 else ic
        if k == 3:
            vals += (f'<div class="v c{k} tap" role="button" tabindex="0" aria-haspopup="dialog" aria-controls="coaches" '
                     f'data-open-coaches><div class="i" data-tap="{e(SHEET[lang]["tap"])}">{icon}</div>'
                     f'<b>{e(h)}</b><p>{e(p)}</p><span class="sr">{e(SHEET[lang]["aria"])}</span></div>')
        else:
            vals += f'<div class="v c{k}"><div class="i" aria-hidden="true">{icon}</div><b role="heading" aria-level="2">{e(h)}</b><p>{e(p)}</p></div>'
    form = f"{FORM}?lang={lang}"
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(t['title'])}</title>
<meta name="description" content="{e(t['desc'])}">
<meta name="theme-color" content="#2ED3B7">
<link rel="canonical" href="{url}">{alts}<link rel="alternate" hreflang="x-default" href="https://getinrange.ai/test/">
<meta property="og:type" content="website"><meta property="og:url" content="{url}">
<meta property="og:title" content="{e(t['title'])}"><meta property="og:description" content="{e(t['desc'])}">
<meta property="og:image" content="https://getinrange.ai/og/test-{lang}.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:locale" content="{LOCALE[lang]}"><meta property="og:site_name" content="inRange">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(t['title'])}">
<meta name="twitter:description" content="{e(t['desc'])}"><meta name="twitter:image" content="https://getinrange.ai/og/test-{lang}.jpg">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
{FONTS}<style>{CSS}</style><script src="/m.js" defer></script></head>
<body><main class="wrap">
<div class="top"><img src="/assets/inrange-wordmark.svg" alt="inRange" width="98" height="30"><nav class="langs" aria-label="Language">{langs}</nav></div>
<div class="grid"><div class="hero">
<img class="beta" src="/assets/test/beta-cheer.webp" alt="" width="220" height="220" fetchpriority="high">
<h1>{e(t['h1a'])}<br><span>{e(t['h1b'])}</span></h1>
<p class="lead">{e(t['lead'])}</p>
<a class="btn" data-form href="{form}">{e(t['cta'])} <span aria-hidden="true">→</span></a>
<p class="sub">{e(t['cta_sub'])}</p>
</div><div>
<div class="vals">{vals}</div>
<div class="box"><p>{e(t['who'])}</p><p>{e(t['ask'])}</p></div>
<div class="me"><img src="/assets/test/jonas.webp" alt="Jonas" width="56" height="56"><p>{e(t['hi'])}</p></div>
<a class="btn pink" data-form href="{form}">{e(t['cta'])} <span aria-hidden="true">→</span></a>
<p class="disc">{e(t['disc'])}</p>
<p class="foot"><a href="/privacy{'' if lang == 'en' else '-' + lang}.html">Privacy</a> · <a href="/">getinrange.ai</a></p>
</div></div></main>{sheet(lang)}{JS}{SHEET_JS}</body></html>
"""


def sheet(lang: str) -> str:
    t, sh = T[lang], SHEET[lang]
    rows = "".join(f'<div class="co"><img data-src="/assets/test/coaches/{c}.webp" alt="{COACH_NAMES[c]}" width="52" height="52">'
                   f'<div><b>{COACH_NAMES[c]}<span class="ai-tag">AI</span></b><span class="d">{e(POWERS[lang][i])}</span></div></div>'
                   for i, c in enumerate(COACH_ORDER))
    return (f'<dialog class="sheet" id="coaches" aria-labelledby="coaches-h"><div class="sh"><div class="sh-top"><div class="grab"></div>'
            f'<h2 id="coaches-h">{e(sh["title"])}</h2><p>{e(sh["sub"])}</p>'
            f'<button class="sh-x" type="button" data-close aria-label="{e(sh["close"])}">×</button></div>'
            f'<div class="sh-list" tabindex="0" role="region" aria-labelledby="coaches-h">{rows}</div><div class="sh-foot"><p>{e(sh["note"])}</p>'
            f'<a class="btn" data-form href="{FORM}?lang={lang}">{e(t["cta"])} <span aria-hidden="true">→</span></a></div></div></dialog>')


SHEET_JS = """<script>
(function(){var d=document.getElementById('coaches'),o=document.querySelector('[data-open-coaches]');if(!d||!o)return;
function open(){d.querySelectorAll('img[data-src]').forEach(function(i){i.src=i.getAttribute('data-src');i.removeAttribute('data-src')});
 document.body.classList.add('lock');if(d.showModal)d.showModal();else d.setAttribute('open','')}
function unlock(){document.body.classList.remove('lock')}
function close(){if(d.close)d.close();else d.removeAttribute('open');unlock();o.focus()}
d.addEventListener('close',function(){unlock();o.focus()});d.addEventListener('cancel',unlock);
o.addEventListener('click',open);o.addEventListener('keydown',function(ev){if(ev.key==='Enter'||ev.key===' '){ev.preventDefault();open()}});
d.querySelector('[data-close]').addEventListener('click',close);
d.addEventListener('click',function(ev){if(ev.target===d)close()});
document.addEventListener('keydown',function(ev){if(ev.key==='Escape'&&d.open)close()});})();
</script>"""


def chooser() -> str:
    t = T["en"]
    links = "".join(f'<li><a href="/test/{l}/" lang="{l}">{NAMES[l]}</a></li>' for l in LANGS)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(t['title'])}</title><meta name="description" content="{e(t['desc'])}">
<link rel="canonical" href="https://getinrange.ai/test/">
<meta property="og:type" content="website"><meta property="og:url" content="https://getinrange.ai/test/">
<meta property="og:title" content="{e(t['title'])}"><meta property="og:description" content="{e(t['desc'])}">
<meta property="og:image" content="https://getinrange.ai/og/test-en.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="https://getinrange.ai/og/test-en.jpg">
<script>
(function(){{var L={json.dumps(LANGS)},q=new URLSearchParams(location.search),l=(q.get('lang')||'').toLowerCase().slice(0,2);
if(L.indexOf(l)<0){{var n=(navigator.languages||[navigator.language||'en']);l='en';for(var i=0;i<n.length;i++){{var c=(n[i]||'').toLowerCase().slice(0,2);if(L.indexOf(c)>=0){{l=c;break}}}}}}
var s=(q.get('src')||'').toLowerCase().replace(/[^a-z0-9_\\-]/g,'').slice(0,60);
location.replace('/test/'+l+'/'+(s?'?src='+encodeURIComponent(s):''));}})();
</script><style>body{{font-family:-apple-system,system-ui,sans-serif;background:#2ED3B7;color:#062E35;padding:40px;text-align:center}}a{{font-weight:800}}li{{list-style:none;margin:8px}}</style>
</head><body><p>inRange</p><ul>{links}</ul></body></html>
"""


OG_HTML = """<!doctype html><html><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
body{width:1200px;height:630px;overflow:hidden;font-family:Nunito,Inter,sans-serif;color:#062E35;
 background:linear-gradient(135deg,#2ED3B7 0%,#8FE88A 50%,#CCF03C 100%);position:relative}
.logo{position:absolute;top:44px;left:64px;height:52px}
h1{position:absolute;left:64px;top:150px;font-weight:900;font-size:92px;line-height:1.02;letter-spacing:-1px;max-width:760px}
h1 span{display:inline-block;background:#fff;border:5px solid #062E35;border-radius:22px;padding:0 18px;margin-top:10px;box-shadow:0 9px 0 #062E35}
.chips{position:absolute;left:64px;bottom:58px;display:flex;gap:14px}
.chips b{font-weight:900;font-size:30px;background:#fff;border:4px solid #062E35;border-radius:16px;padding:8px 16px;box-shadow:0 6px 0 #062E35}
.beta{position:absolute;right:50px;top:110px;width:400px}
</style><link href="https://fonts.googleapis.com/css2?family=Nunito:wght@900&display=block" rel="stylesheet"></head><body>
<img class="logo" src="ROOT/assets/inrange-wordmark.svg"><h1>OG1<br><span>OG2</span></h1>
<div class="chips"><b>🔥</b><b>📣</b><b>🤖</b><b>🎁</b></div>
<img class="beta" src="ROOT/assets/test/beta-cheer.webp"></body></html>"""


def og():
    chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    tmp = ROOT / "tools/test-page/_og.html"
    (ROOT / "og").mkdir(exist_ok=True)
    for l in LANGS:
        tmp.write_text(OG_HTML.replace("ROOT", "file://" + str(ROOT)).replace("OG1", e(T[l]["og1"])).replace("OG2", e(T[l]["og2"])))
        png = ROOT / "tools/test-page/_og.png"
        subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                        "--window-size=1200,630", "--virtual-time-budget=4000", f"--screenshot={png}", tmp.as_uri()],
                       capture_output=True, timeout=120)
        subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "84", str(png), "--out", str(ROOT / f"og/test-{l}.jpg")],
                       capture_output=True, check=True)
        png.unlink()
    tmp.unlink()


def main():
    (ROOT / "test").mkdir(exist_ok=True)
    (ROOT / "test/index.html").write_text(chooser())
    for l in LANGS:
        d = ROOT / "test" / l
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(page(l))
    if "--og" in sys.argv:
        og()
    print("ok")


if __name__ == "__main__":
    main()
