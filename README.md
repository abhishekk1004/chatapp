    # FastAPI Role-Based Chat

    A role-aware real-time chat application built with FastAPI, SQLAlchemy, Jinja2, and WebSockets.

    ## Features

    - User registration and login
    - JWT bearer authentication and secure HTTP-only web sessions
    - Role-based authorization for admin operations
    - Persistent chat rooms and message history
    - Real-time WebSocket broadcasting
    - Admin-only analytics and CSV export
    - SQLite for local development and PostgreSQL support for production

    ## Requirements

    - Python 3.11+
    - PostgreSQL for production deployments

    ## Local setup

    ```bash
    git clone https://github.com/abhishekk1004/chatapp.git
    cd chatapp
    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    cp .env.example .env
    uvicorn main:app --reload
    ```

    Open <http://127.0.0.1:8000>.

    ## Configuration

    | Variable | Description | Default |
    | --- | --- | --- |
    | `ENVIRONMENT` | Runtime environment | `development` |
    | `DATABASE_URL` | SQLAlchemy database URL | `sqlite:///./chatapp.db` |
    | `SECRET_KEY` | JWT signing secret | Development-only fallback |
    | `ALGORITHM` | JWT algorithm | `HS256` |
    | `ACCESS_TOKEN_EXPIRE_MINUTES` | Access-token lifetime | `60` |

    Set `ENVIRONMENT=production` and `SECRET_KEY` explicitly outside local development.

    Example PostgreSQL URL:

    ```text
    postgresql://chatapp_user:password@localhost:5432/chatapp
    ```

    ## API overview

    | Method | Endpoint | Access |
    | --- | --- | --- |
    | `POST` | `/signup` | Public |
    | `POST` | `/login` | Public |
    | `GET` | `/health` | Public |
    | `GET` | `/dashboard` | Authenticated |
    | `POST` | `/rooms` | Authenticated |
    | `WebSocket` | `/ws/{room_id}?token=...` | Authenticated |
    | `GET` | `/analytics/*` | Admin |
    | `GET` | `/export/messages` | Admin |

    Interactive API documentation is available at `/docs` in development.

    ## Tests

    ```bash
    pytest -q
    ```

    ## Project structure

    ```text
    main.py
    auth.py
    database.py
    dependencies.py
    models.py
    schemas.py
    analytics.py
    websocket.py
    templates/
    static/
    utils/
    tests/
    ```

    ## License

    MIT
