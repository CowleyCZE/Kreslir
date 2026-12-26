# AGENTS.md – Kreslir

> Stav: **pozastavený projekt** (rozhodnutí z auditu 26. 12. 2026). Provádí se
> jen minimální hygiena a označení stavu; nové funkce se bez pokynu uživatele
> nepřidávají.

Multiplayer kreslicí párty hra „Koncept Kreslíři“: hráči skládají frázi
(vlastnost + subjekt + činnost), umělec kreslí, ostatní hádají v reálném čase.

## Struktura

- `backend/main.py` – FastAPI + WebSockety (`/ws/{game_code}/{username}`),
  REST `/api/...` (leaderboard), SQLite `games.db`, balíčky slov
  `backend/word_packages.json`. Stav místností je in-memory
  (`ConnectionManager`), takže backend musí běžet v jednom procesu.
- `backend/rate_limit.py` – sliding-window limiter četnosti zpráv per hráč
  (drawing_data / guess / ostatní), limity v `RATE_LIMITS` v `main.py`.
- `frontend/` – React + TypeScript + Vite + Tailwind.
- `kreslir.service`, `kreslir.nginx` – nasazení (systemd + nginx).
- `popis.txt`, `navod.txt` – původní popis hry a návod.

## Příkazy

```bash
# backend (z adresáře backend/, kvůli relativním cestám k games.db a slovům)
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000

# testy místností a limiteru (navíc: pip install pytest httpx)
python -m pytest tests -q

# frontend
cd frontend && npm install && npm run dev   # build: npm run build
```

## Poznámky

- Kód hry: 6 alfanumerických znaků; první připojený hráč je host.
- V repozitáři jsou historicky commitnuté artefakty (`backend/games.db`,
  `backend/server.log`, `frontend/dist/`) – jejich odstranění je samostatné
  rozhodnutí, neprovádět bez pokynu.
- Draft PR #4 a #5 (Jules, 13. 11. 2025) jsou překonané současným `main`;
  odůvodnění uzavření je v auditním návrhu z 26. 12. 2026.
