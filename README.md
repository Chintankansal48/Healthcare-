# Healthcare Backend (Django)

A Django REST Framework backend for a healthcare application.

## Quick start

1. Create virtual environment and activate (local):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Configure environment variables in `.env` (already present):

- `SECRET_KEY`
- `DEBUG` (False)
- `ALLOWED_HOSTS`
- `DB_ENGINE`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`

3. Apply migrations and create admin

```powershell
.venv312\Scripts\python.exe manage.py migrate
.venv312\Scripts\python.exe manage.py createsuperuser
```

4. Run server

```powershell
.venv312\Scripts\python.exe manage.py runserver
```

## API Endpoints

Base path: `/api/`

Authentication
- POST `/api/auth/register/` — Register with `name`, `email`, `password`, `password_confirm`.
- POST `/api/auth/login/` — Obtain JWT `access` and `refresh` tokens. Send JSON: `{ "email": "...", "password": "..." }`.
- POST `/api/auth/refresh/` — Refresh access token using `{ "refresh": "..." }`.

Patients
- POST `/api/patients/` — Create patient (Authenticated). Body: `{ "name": "", "age": 30, "medical_history": "" }`.
- GET `/api/patients/` — List patients (Authenticated).
- GET `/api/patients/<id>/` — Retrieve patient.
- PUT `/api/patients/<id>/` — Update patient.
- DELETE `/api/patients/<id>/` — Delete patient.

Doctors
- POST `/api/doctors/` — Create doctor (Authenticated). Body: `{ "name": "Dr X", "specialization": "" }`.
- GET `/api/doctors/` — List doctors.
- GET `/api/doctors/<id>/` — Retrieve doctor.
- PUT `/api/doctors/<id>/` — Update doctor.
- DELETE `/api/doctors/<id>/` — Delete doctor.

Mappings
- POST `/api/mappings/` — Assign doctor to patient. Body: `{ "patient": <id>, "doctor": <id> }`.
- GET `/api/mappings/` — List mappings.
- GET `/api/mappings/<patient_id>/` — Get doctors for a patient.
- DELETE `/api/mappings/<id>/` — Remove mapping.

## Example curl requests

Register:
```bash
curl -X POST http://127.0.0.1:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"name":"Alice","email":"alice@example.com","password":"Pass12345","password_confirm":"Pass12345"}'
```

Login (get tokens):
```bash
curl -X POST http://127.0.0.1:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"alice@example.com","password":"Pass12345"}'
```

Use token to create patient:
```bash
curl -X POST http://127.0.0.1:8000/api/patients/ \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"name":"Bob","age":40,"medical_history":"None"}'
```

## Notes
- `.env` contains sensitive credentials — do not commit it.
- Recommended: deploy behind HTTPS and rotate `SECRET_KEY` for production.

