# Koncept Kreslíři (Kreslir)

Multiplayerová párty hra na kreslení a hádání v reálném čase. Jeden hráč
(Umělec) si ze tří kategorií (Vlastnost, Subjekt, Činnost) složí frázi,
nakreslí ji na plátno a ostatní hráči v chatu hádají jednotlivá slova.
Body získávají hádající za uhodnutá slova i Umělec za každé uhodnuté slovo;
po stanoveném počtu kol vyhrává hráč s nejvyšším skóre. Podrobný popis hry
je v [`popis.txt`](popis.txt), původní návod v [`navod.txt`](navod.txt).

> Stav projektu: pozastavený prototyp. Tento README a úklid repozitáře
> vznikly v rámci auditu (26. 12. 2026); hra se aktivně nevyvíjí.

## Architektura

- **Frontend** (`frontend/`): React 18 + TypeScript + Vite, stylování
  Tailwind CSS. Komponenty hry jsou ve `frontend/src/components/`
  (plátno, lobby, chat, skóre, žebříčky). Adresy backendu určuje
  `frontend/src/config.ts`.
- **Backend** (`backend/`): FastAPI (`backend/main.py`) s WebSockety.
  REST API běží pod prefixem `/api` (žebříčky, hry), WebSocket komunikace
  pod `/ws/{kód hry}/{uživatel}`. Balíčky slov jsou v
  `backend/word_packages.json`.
- **Databáze**: SQLite soubor `backend/games.db`, který backend při startu
  sám vytvoří (tabulky přes `CREATE TABLE IF NOT EXISTS`). Soubor se
  necommituje – je v `.gitignore`, stejně jako logy a `frontend/dist/`.
- **Komunikace**: kreslení i tipy se přenášejí v reálném čase přes
  WebSockety; v produkci frontend i backend obsluhuje jedna doména přes
  nginx reverse proxy (viz Nasazení).

## Požadavky

- Node.js a npm
- Python 3.10+ a pip

## Lokální spuštění

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Backend poběží na `http://localhost:8000` (API pod `/api`, WebSocket pod
`/ws`). Díky `--host 0.0.0.0` je dostupný i z dalších zařízení v LAN.

### Frontend

```bash
cd frontend
npm install
npm run dev -- --host
```

Frontend poběží na `http://localhost:5173`, s `--host` i na LAN adrese
hostitele (`http://<IP_HOSTA>:5173`), takže se mohou připojit i mobily ve
stejné Wi‑Fi síti. Ve vývoji Vite proxy-uje `/ws` na `localhost:8000`
(viz `frontend/vite.config.ts`).

### Obojí jedním příkazem

```bash
./scripts/start-dev.sh          # Linux/macOS
.\scripts\start-dev.ps1         # Windows PowerShell
```

Skripty spustí backend (uvicorn, port 8000) i frontend (Vite) a při
Ctrl+C obojí ukončí. Předpokládají nainstalované závislosti (backend
ideálně v `backend/venv`, frontend `node_modules` si skript případně
doinstaluje).

### Konfigurace (proměnné prostředí)

Backend v současnosti nečte žádné proměnné prostředí
(`backend/.env.example` je jen placeholder). Frontend čte volitelně
(`frontend/src/config.ts`, vzor ve `frontend/.env.example`):

| Proměnná | Význam |
|---|---|
| `VITE_BACKEND_URL` | Základní URL backendu pro lokální/LAN vývoj, např. `http://192.168.1.100:8000` |
| `VITE_BACKEND_WS` | WebSocket URL, např. `ws://192.168.1.100:8000/ws` |

Bez nich (a vždy v produkčním buildu) frontend používá relativní cesty
`/api` a `/ws` na stejné doméně, tedy za reverse proxy. Pro hraní přes
internet bez vlastního serveru lze backend vystavit tunelem (např. ngrok
na port 8000) a jeho URL nastavit do obou proměnných (pro WebSocket
`wss://…/ws`).

## Nasazení (VPS, nginx + systemd)

V repozitáři jsou připravené vzorové konfigurace `kreslir.nginx` a
`kreslir.service`, které počítají s umístěním aplikace v `/srv/kreslir`
a doménou `moje-hra.cz` (upravte podle svého serveru):

1. Naklonujte repozitář do `/srv/kreslir`, vytvořte uživatele `kreslir`
   a nastavte mu vlastnictví adresáře.
2. Backend: vytvořte `backend/venv`, nainstalujte
   `pip install -r backend/requirements.txt` a navíc `gunicorn`
   (systemd jednotka ho spouští s `uvicorn.workers.UvicornWorker`,
   ale v `requirements.txt` zatím není).
3. Frontend: `cd frontend && npm install && npm run build` – výstup
   `frontend/dist/` servíruje nginx jako statické soubory (necommituje se).
4. Zkopírujte `kreslir.service` do `/etc/systemd/system/`, spusťte
   `systemctl enable --now kreslir` (backend na portu 8000).
5. Zkopírujte `kreslir.nginx` do `/etc/nginx/sites-available/`, upravte
   `server_name`, povolte site a reloadněte nginx. Konfigurace proxy-uje
   `/api/` a `/ws/` na backend a ostatní cesty obsluhuje z `dist/`.
6. Pro HTTPS/WSS přidejte certifikát (např. Certbot), jak naznačuje
   komentář v nginx konfiguraci.

Poznámka: backend má CORS povolené pro všechny originy
(`allow_origins=["*"]` v `backend/main.py`) a běží jako jeden proces
s lokální SQLite databází – pro větší provoz by bylo potřeba obojí
přehodnotit (sdílený stav her je v paměti procesu, takže více workerů
gunicornu nemusí sdílet rozehrané hry).
