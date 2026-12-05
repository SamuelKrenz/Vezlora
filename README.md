# Vezlora — Loja de roupas

## Terminal 1 — Backend (PowerShell)

```powershell
cd edju_backend
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python manage.py migrate
.\.venv\Scripts\python manage.py popular
.\.venv\Scripts\python manage.py createsuperuser
.\.venv\Scripts\python manage.py runserver 127.0.0.1:8002
```

## Terminal 2 — Frontend

```powershell
cd edju_frontend
python -m http.server 5501 --bind 127.0.0.1
```

Acesse http://127.0.0.1:5501/ e mantenha os dois terminais abertos.
O backend fica em http://127.0.0.1:8002/api/produtos/.
O banco SQLite é criado pelas migrações. Consulte os README de cada pasta para detalhes e testes. Pagamento simulado; projeto acadêmico local.
