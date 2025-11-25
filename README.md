ColKarta Prototype (MVP)

Quickstart
- Backend: FastAPI + SQLite + JWT + Pillow
- Features (MVP):
  - Roles: MASTER, COMPANY_ADMIN, USER
  - Auth (JWT), Companies, Users
  - Image templates upload (Company Admin)
  - Preview and Generate (Image only) with variable overlays
  - Credits (purchase mock, allocate to user, deduct on generate)
  - Basic Analytics summary

Run locally
1) Create venv and install deps
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

2) Start API
```
uvicorn backend.app.main:app --reload --port 8000
```

3) Bootstrap demo data
- Open http://localhost:8000/docs
- Call POST /dev/bootstrap

4) Login to get token
- POST /auth/token with form:
  - username: admin@democo.local
  - password: admin123
- Copy access_token

5) Upload a template (image only)
- Use token from step 4 (Authorize button)
- POST /templates/upload (multipart form):
  - name: Demo Poster
  - file: choose a PNG/JPG/WEBP file
  - metadata_json (optional), example:
```
{
  "placements": [
    {"variable": "first_name", "x": 60, "y": 80, "font_size": 48, "color": "#1f2937"},
    {"variable": "mobile_1", "x": 60, "y": 140, "font_size": 36, "color": "#111827"}
  ]
}
```

6) Preview
- POST /render/{template_id}/preview with body:
```
{"variables": {"first_name": "Akshat", "mobile_1": "+91-98765-43210"}}
```
- Response includes preview_url under /files

7) Generate (deducts 1 credit)
- POST /render/{template_id}/generate with same body as preview
- Response includes download_url under /files

8) Credits
- As COMPANY_ADMIN, POST /credits/purchase {"amount": 10}
- Allocate to user: POST /credits/allocate/{user_id} {"amount": 5}

Notes
- This is an MVP prototype focused on images. PDFs/videos, MFA, queues, S3/CDN, payment gateways, and AI are stubbed for future work.
- Storage is local under backend/storage for demo. In production, use S3 with presigned URLs.
- Security: Do not use default secrets in production.

Frontend (Vite + React)
1) `cd frontend && npm install`
2) Copy `.env.example` (or create `.env`) and set `VITE_API_BASE_URL=http://localhost:8000`
3) `npm run dev` and open http://localhost:5173
4) The navigation bar has a Profile tab/button that opens the profile modal. It fetches `/users/me` on open and PUTs updates back to `/users/me`.

Profile API additions
- `GET /users/me` now returns richer metadata including phone, job_title, address fields, profile_image_url, company summary, created_at, and status.
- `PUT /users/me` lets authenticated users/company admins update their account details (email/full name/contact/address/profile image).
- Legacy databases pick up the new nullable columns automatically via a lightweight startup migration. Delete `backend/app.db` if you need a clean slate.
