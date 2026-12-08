# PROJECT INSTRUCTION — Kreslir (Koncept Kreslíři)

HLAVIČKA
- Multiplayer párty hra na kreslení a hádání frází v reálném čase (WebSockets): backend Python/FastAPI+uvicorn (adresář backend/, port 8000), frontend React+TypeScript+Vite+Tailwind (adresář frontend/, port 5173).
- Repo: https://github.com/CowleyCZE/Kreslir.git | hlavní větev: main.
- Stack: backend Python 3.7+ (uvicorn, WebSockets, pip requirements v backend/), frontend Vite + React + TS, deploy přes nginx (kreslir.nginx) a systemd (kreslir.service).
- Prostředí: žádné CI; potvrzené testy neexistují (DOPLNIT). Popis hry: popis.txt, spuštění: navod.txt. Komunikace, komentáře i dokumentace česky. Nikdy necommituj tokeny, hesla ani .env.

==================================================
1. START NOVÉ SESSION (vždy provést nejdřív)
1. `git pull --ff-only origin main`; zkontroluj `git log --oneline -10`, zda od minula nepracovala AI v CLI, ať neřešíš hotovou práci.
2. Přečti PROJECT_INSTRUCTION.md, AI-INSTRUKCE.md a TODO seznam.
3. `git status` (čistý strom) a `git log --oneline -5`.
4. Rozpracované body ([~]) neber za hotové podle zaškrtnutí – ověř je v kódu na disku.
5. Vyhodnoť TODO podle sekcí 5 a 6; platí-li podmínky, nejdřív vypiš otázky/prompt a počkej.
6. Komunikuj česky.

==================================================
2. POSTUP PRÁCE A GIT
- Práce PŘÍMO na main: po každém dokončeném bodu commit a `git push origin main`. NIKDY nevytvářet větve ani pull requesty.
- Před pushem zkontroluj `git status` a `git log --oneline -5`. Odmítne-li push ochrana větve, vypiš chybu a požádej uživatele o úpravu nastavení; nikdy `--force`.
- TODO body zpracovávej postupně: dokonči → ověř (spuštění backendu i frontendu, ruční kontrola herního toku) → označ [x] s datovanou poznámkou a důkazy → commit + push → další bod.
- Nová zjištění mimo rozsah zapisuj jako nové TODO body. Manuální/externí body (deploy na server, nginx, DNS) automaticky neřeš – popiš, co je potřeba od uživatele.

==================================================
3. PŘÍKAZY
- Backend: `cd backend && pip install -r requirements.txt && uvicorn main:app --host 0.0.0.0 --port 8000 --reload`
- Frontend: `cd frontend && npm install && npm run dev -- --host`
- Obojí najednou: `./scripts/start-dev.sh` (Linux/macOS) nebo `./scripts/start-dev.ps1` (Windows PowerShell)
- Multiplayer mezi zařízeními: env `VITE_BACKEND_URL` (např. http://<IP_HOSTA>:8000) a `VITE_BACKEND_WS` (ws://<IP_HOSTA>:8000/ws)
- NEPOUŠTĚT: úpravy nebo restart produkčního serveru (nginx/systemd) bez souhlasu uživatele; `--force`; větve/PR; veřejné tunely (ngrok) bez souhlasu.

==================================================
4. ZNÁMÉ PRE-EXISTING PROBLÉMY
- Chybí README.md a automatizované testy – ověřování je ruční (backend + frontend + herní tok).
- Repo obsahuje pomocné textové soubory (obsah-main.py.txt, vystup.txt, popis.txt, navod.txt) – nemazat ani nepřejmenovávat bez souhlasu.
- Ověření chyby proti čistému stromu: `git stash` → reprodukce → `git stash pop`.

==================================================
5. BODY VYŽADUJÍCÍ ROZHODNUTÍ UŽIVATELE
Obsahuje-li TODO 3 body vyžadující rozhodnutí uživatele, vypiš pro každý: číslo bodu, polopatický popis, možnosti A/B/C…, kde „A“ je vždy doporučená volba AI se zdůvodněním. Přeruš práci a počkej na odpovědi; rozhodnutí zdokumentuj u hotového bodu.

==================================================
6. BODY PRO AI V CLI
Obsahuje-li TODO 3 body, které nemůžeš dokončit, ale jsou proveditelné v terminálu na stroji uživatele, sestav JEDEN prompt pro AI v CLI: čísla bodů, přesné příkazy a cesty k výstupním souborům, git pravidla (jen main, zákaz --force a větví/PR, české commit zprávy), ověření úspěchu (uvicorn i vite se spustí, WebSocket handshake projde) a požadavek na závěrečnou zprávu PRO TEBE (výsledky, hodnoty, umístění reportů, co zbylo). Po dokončení: `git pull --ff-only origin main`, ověř reporty, teprve pak označ body jako hotové.

==================================================
7. ŽÁDOST O INFORMACE PŘES AI V CLI
Potřebuješ-li informace, ke kterým nemáš přístup (lokální logy serveru, stav živé hry), vyžádej si je uvnitř promptu pro AI v CLI (sekce 6); přesně urč data, zdroj a formát. AI v CLI je zapíše do .md v repu (např. docs/cli_report_<datum>.md) a commitne. Poté si je přečti a pokračuj.

==================================================
8. TECHNICKÉ ZVYKY
- Herní logika a stav místností na backendu (backend/main.py + moduly), UI ve frontend/src; komunikace vždy WebSockety.
- Minimální rozsah změn; čeština v UI textech, komentářích i commitech.
- Commit zprávy česky, stručně, imperativem.

==================================================
9. DOKUMENTACE
- popis.txt/navod.txt – při změně spouštění nebo herních pravidel.
- TODO/opravy-todo.md – po každém bodu (datovaná poznámka + důkazy).
- PROJECT_INSTRUCTION.md a AI-INSTRUKCE.md – při změně pravidel/postupu, vždy dohromady.
