# HBntory

HBntory is an inventory management system for a company with several physical branches. It has two parts:

- **Backoffice:** a web interface for authenticated internal users. Common users manage the stock at their branch, and the admin user manages the common users.
- **Client Web Interface:** a public web page where external users ask questions about products in plain English. An AI agent answers them using live product and stock data.

Product information (names, SKUs, prices) belongs to an external, read-only **Product API**. HBntory never stores product details: its database holds only product IDs, plus its own users, branches, sessions, roles and stock quantities.

## Team

| Member | Main focus |
| --- | --- |
| Yasmin So | Database, authentication and authorisation, APIs |
| Munya Murare | Backoffice web interface |
| Zac Downie | AI agent, MCP server, Client Web Interface |

## Architecture summary

```mermaid
flowchart TB
  subgraph Backoffice
    BO[Backoffice web pages<br/>HTML / CSS / JS]
    API[Backoffice API<br/>FastAPI · port 8000]
    DB[(PostgreSQL 18<br/>Docker · port 5432)]
  end
  subgraph Client
    CW[Client Web Interface<br/>HTML / CSS / JS]
    AG[AI Query Service<br/>Google ADK agent · port 4000<br/>Llama 3.1 via Ollama]
    MCP[MCP server<br/>FastMCP · port 8002]
  end
  PAPI[Product API<br/>external Docker · port 5001 · read-only]

  BO <-->|REST + session cookie| API
  API <-->|SQLAlchemy| DB
  BO -->|product list| PAPI
  CW <-->|REST /run| AG
  AG <-->|MCP over HTTP| MCP
  MCP -->|product lookups| PAPI
  MCP -->|branches and stock| API
```

| Component | Folder | Technology | Address |
| --- | --- | --- | --- |
| Backoffice web pages | `backoffice/` | HTML, CSS, JavaScript | `http://127.0.0.1:3000/backoffice/login.html` |
| Client Web Interface | `client_web/` | HTML, CSS, JavaScript | `http://127.0.0.1:3000/client_web/client.html` |
| Backoffice API | `backoffice/api/` | FastAPI, Pydantic, SQLAlchemy 2 | `http://127.0.0.1:8000` (docs at `/docs`) |
| Database | `database/`, `docker-compose.yml` | PostgreSQL 18 in Docker | `localhost:5432` |
| AI Query Service | `ai_agent/` | Google ADK, LiteLLM, Ollama (Llama 3.1) | `http://localhost:4000` |
| MCP server | `product_mcp_server/` | FastMCP | `http://127.0.0.1:8002/mcp` |
| Product API | provided separately | Docker | `http://localhost:5001` |

Key points:

- Only the Backoffice API talks to the database.
- The AI agent never touches data directly. It can only call the MCP server's tools, and those tools call the Product API and the Backoffice API.
- Product details always come from the Product API.

### Database

The database has six tables: `users`, `branches`, `roles`, `sessions`, `stocks` and `products`.

![Database ER diagram](docs/images/database-er-diagram.png)

- `products` holds only product IDs, copied from the Product API when the database is initialised.
- `stocks` has one row per product per branch (a unique constraint on `branch_id, product_id`), and the quantity can never go below 0.
- `sessions` stores a SHA-256 hash of each login token, never the token itself.
- `roles` holds `admin` (id 1) and `common` (id 2).
- Users and stock are soft-deleted with a `deleted_at` timestamp.

More detail, including the user flow diagrams, is in [docs/HBntory System Architecture.md](docs/HBntory%20System%20Architecture.md).

## Setup

### Prerequisites

- **Python 3.14.** We developed with 3.14.7.
- **Docker** with Docker Compose, for PostgreSQL and the Product API.
- **[Ollama](https://ollama.com)**, to run the Llama 3.1 model locally.
- **The Product API project** provided with the brief.
- A modern browser such as Chrome or Firefox.

### 1. Start the Product API

From the Product API project's folder (not this repository), run:

```bash
docker compose up --build
```

The API will be at `http://localhost:5001`. Leave it running. The database setup scripts and the MCP server both need it.

### 2. Configure the environment

The `.env` file is not committed. Create one in the root of this repository:

```env
POSTGRES_USER=hbntory
POSTGRES_PASSWORD=change_me
POSTGRES_DB=hbntory
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
```

Any user, password and database name will work. Docker Compose uses these values to create the database, and the Python code uses them to connect.

### 3. Start PostgreSQL

From the repository root, run:

```bash
docker compose up -d
```

This starts PostgreSQL 18 on port 5432, with its data kept in a Docker volume named `pgdata`.

### 4. Install the Python dependencies

From the repository root, run:

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install uvicorn "psycopg[binary]" google-adk litellm
```

The second `pip install` adds packages the code needs that are not yet listed in `requirements.txt`: uvicorn runs the API, psycopg is the PostgreSQL driver, and google-adk and litellm run the AI agent.

### 5. Download the AI model

Make sure Ollama is installed and running (the desktop app, or `ollama serve`), then run:

```bash
ollama pull llama3.1
```

## Initialise the database

The Product API must be running first: the scripts copy every product ID from it.

Two scripts are provided. Each one **drops all existing tables** and creates them again, so run one only when you want a fresh database. Run them from inside the `database` folder:

```bash
cd database
python3 create_tables_with_mock.py   # recommended for evaluation
# or
python3 create_tables_empty.py       # admin user only, no mock data
cd ..
```

**`create_tables_with_mock.py`** creates:

- the `admin` and `common` roles
- the default admin user
- every product ID from the Product API
- five branches: springvale, sydenham, bundoora, keilor plains and yarraville
- four common users
- stock for every product at every branch, with a random quantity from 0 to 100

**`create_tables_empty.py`** creates the roles, an `admin` branch and a `common` branch, the default admin user and the product IDs. It creates no common users or stock.

### Login details

| Username | Password | Role | Branch |
| --- | --- | --- | --- |
| `admin` | `admin` | Admin | admin |
| `Zdownie` | `PassWord` | Common | springvale |
| `MissYasminSo` | `password` | Common | sydenham |
| `string` | `string` | Common | bundoora |
| `Dzirare` | `psswrd` | Common | keilor plains |

The common users exist only if you ran `create_tables_with_mock.py`.

## Run the services

Each service runs in its own terminal. Activate the virtual environment in each Python terminal (`source .venv/bin/activate`). Start them in this order:

| # | Service | Run from | Command | Address |
| --- | --- | --- | --- | --- |
| 1 | Product API | Product API project | `docker compose up --build` | `http://localhost:5001` |
| 2 | PostgreSQL | repository root | `docker compose up -d` | `localhost:5432` |
| 3 | Backoffice API | repository root | `uvicorn backoffice.api.endpoints:app --reload` | `http://127.0.0.1:8000` |
| 4 | MCP server | `product_mcp_server/` | `python3 server.py` | `http://127.0.0.1:8002/mcp` |
| 5 | AI agent | repository root | see below | `http://localhost:4000` |
| 6 | Web pages | repository root | `python3 -m http.server 3000` | `http://127.0.0.1:3000` |

Start the AI agent (service 5) from the repository root, so that ADK finds the `ai_agent` folder:

```bash
adk api_server --port 4000 --allow_origins=http://localhost:3000 --allow_origins=http://127.0.0.1:3000
```

Notes:

- The Backoffice API's interactive documentation is at `http://127.0.0.1:8000/docs`.
- The MCP server asks the Product API for its product count when it starts, so start the Product API first.
- Ollama must be running for the agent to answer.

## Access the Backoffice

1. Open **`http://127.0.0.1:3000/backoffice/login.html`**. Use `127.0.0.1`, not `localhost`: the Backoffice API only accepts requests from `http://127.0.0.1:3000`, and the login cookie won't be sent otherwise.
2. Log in with one of the accounts in [Login details](#login-details). The page sends you to the right interface for your role.

**Admin interface (`admin` / `admin`)**

- See every user and their branch.
- Add a common user, choosing their username, password and branch.
- Edit a user's details.
- Delete a user. They can no longer log in.

**Common User interface (for example `Zdownie` / `PassWord`)**

- See your name, your branch, and your branch's stock, with product names from the Product API.
- Change a product's quantity to add or remove stock.

Both interfaces have a log-out button, which ends all of that user's sessions.

## Use the Client Web Interface

1. Open **`http://127.0.0.1:3000/client_web/client.html`**.
2. Type a question and send it. The agent runs locally, so answers can take a few seconds.

Example questions:

- "What product has the ID 8?"
- "Which products have the SKU HB-S?" (returns every product whose SKU starts with that code)
- "What sort of laptops do you have?"
- "What do you have for under $50?"
- "What products do you have?"
- "Which branches do you have?"
- "What do you have at branch 3?"

The agent always looks answers up with its tools and doesn't guess. If it can't find something, or the question is outside its scope (products, brands, branches and stock), it says it can't retrieve that information. The **Backoffice** button on the page links to the Backoffice login.

### MCP tools

| Tool | Used when the user… | Data from |
| --- | --- | --- |
| `get_product_id` | gives a product ID | Product API |
| `get_product_sku` | gives a full or partial SKU | Product API |
| `get_product_name` | names a product, or part of one | Product API |
| `get_product_max_price` | asks what's under a price (discontinued products are left out) | Product API |
| `list_all_products` | asks what is sold in general | Product API |
| `list_all_branches` | asks which branches exist | Backoffice API |
| `product_by_branch` | asks what one branch has in stock | Backoffice API and Product API |
| `get_product_stock_at_branch` | asks about one product at one branch | Backoffice API and Product API |

`formatter` is a small helper that tidies product records for the other tools. Each tool's description tells the agent when to use it and what to say when nothing is found or a call fails.

## Main technical decisions

| Area | Chosen | Instead of | Why |
| --- | --- | --- | --- |
| Database | PostgreSQL | MySQL | Widely used in industry, flexible and worth learning |
| Front-end | REST + plain HTML/CSS/JS | React, server-side rendering | Fewer points of failure; React was too much to learn in the time |
| AI communication | REST | WebSockets | Simpler, and chat history doesn't need to be kept |
| Database hosting | Docker container | Local install | Same versions and dependencies on every team member's machine |
| AI model | Llama 3.1 via Ollama | Qwen | Free, good for chat and easy to run locally |
| Password storage | Argon2 (pwdlib) | SHA-256 | Argon2 is deliberately slow and resists GPU and CPU brute-force attacks; SHA-256 is fast, which makes brute force easier |

Other design decisions:

- **Session cookies.** Logging in creates a random token. The browser gets it in an httpOnly cookie, and the database stores only its SHA-256 hash. Sessions expire after 10 hours and can be revoked.
- **Role checks on writes.** Only the admin can create, edit and delete users. Only common users can create, change and delete stock.
- **A roles table.** Adding a role is a new row, not a code change.
- **A stock ID on every stock row.** One key to look stock up by, which means fewer points of failure.
- **Soft deletes.** A `deleted_at` timestamp keeps history, and deleted users can't log in.
- **MCP as the AI's only route to data.** The agent can't run its own queries, so its answers come from tool results.

## Known limitations

- **Read endpoints are open.** `GET /users`, `/stocks`, `/branches` and `/roles` (and their single-item versions) don't require a login. Passwords are never returned, but usernames are.
- **Addresses are hard-coded.** Service URLs and ports are written into the JavaScript and Python files, and CORS allows only `http://127.0.0.1:3000`. Changing a port means editing the code.
- **Everything runs locally.** Only PostgreSQL runs in Docker. The other services are started by hand, and there is no deployment setup.
- **Database scripts are destructive.** Both scripts drop every table first, so running one again erases all users, sessions and stock changes.
- **The default admin password is `admin`.** Change it before using the system anywhere but a local machine.
- **No new stock rows from the UI.** The Common User page changes existing quantities only. A `POST /stock` endpoint exists, but no page uses it. With the mock data, every branch already has a row for every product.
- **Limited product details in the Backoffice.** The Common User page shows product names, not full product details.
- **AI answers depend on the local model.** Llama 3.1 runs on the evaluator's machine, so answers can be slow, and the model can occasionally choose the wrong tool. Each browser tab has its own agent session.
- **`requirements.txt` is incomplete.** Install the extra packages listed in setup step 4.
- **No automated tests.**

## Features beyond the core brief

- **Create-stock endpoint.** `POST /stock` adds a new stock row for a product at the user's branch. It was outside our initial scope.
- **Mock-data script.** `create_tables_with_mock.py` sets up branches, users and stock for testing.
- **Log out everywhere.** Logging out revokes every session the user has, not just the current one.
- **Soft deletes, with timestamps on users and stock.**
- **Branch-aware AI tools.** The agent can list branches and check one product's stock at one branch.
- **Links between interfaces.** The client page has a button that opens the Backoffice login.