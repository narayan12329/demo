## School Fee Management (Django + Djongo)

This is a minimal fee management module for a school using Django REST Framework and Djongo (MongoDB).

### Prerequisites
- Docker and Docker Compose

### Quick start

1. Build and start services:

```bash
docker compose up --build
```

2. Open the API at `http://localhost:8000/api/fees/`.

### API endpoints
- `GET/POST /api/fees/students/`
- `GET/POST /api/fees/fee-types/`
- `GET/POST /api/fees/fee-structures/`
- `GET/POST /api/fees/invoices/`
- `POST /api/fees/invoices/generate/` generate invoices for students
- `POST /api/fees/invoices/{id}/pay/` record a payment

### Environment
The Django app connects to MongoDB via Djongo. You can adjust connection settings in environment variables used by `docker-compose.yml`.