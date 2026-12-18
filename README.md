# Inspiration Board: Back-end Layer

[![Python CI](https://github.com/thaispbrito/back-end-inspiration-board/actions/workflows/python-ci.yml/badge.svg)](https://github.com/thaispbrito/back-end-inspiration-board/actions/workflows/python-ci.yml)


## Overview

The Inspiration Board backend is a REST API built with Python and Flask. Boards and cards are stored in PostgreSQL (run in Docker locally) and accessed through SQLAlchemy models. Each card has a message and an optional image, which is stored in AWS S3; the database keeps only its URL.

## Features

### Boards
- Retrieve all boards.
- Create a board with a title and owner.
- Retrieve an individual board.
- Delete a board and its associated cards.

### Cards
- Retrieve all cards belonging to a board.
- Create a card with a message.
- Like a card, which updates its `likes_count`.
- Delete a card.

### Card Images
- Add an image to a card, so a card can show text and an image (`multipart/form-data`).
- Store the image file in an AWS S3 bucket.
- Save the image URL on the card in PostgreSQL.
- Remove a card's image, which deletes the file from S3 and clears the URL.

## Technology Stack
| Tech | Purpose |
|---|---|
| ![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white) | Programming language |
| ![Flask](https://img.shields.io/badge/Flask-3BABC3?style=for-the-badge&logo=flask&logoColor=white) | REST API framework |
| ![Flask-SQLAlchemy](https://img.shields.io/badge/Flask--SQLAlchemy-3BABC3?style=for-the-badge&logo=flask&logoColor=white) | Database ORM |
| ![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white) | Database models and queries |
| ![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white) | Relational database |
| ![Alembic](https://img.shields.io/badge/Alembic-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white) | Database migration management |
| ![AWS S3](https://img.shields.io/badge/AWS%20S3-FF9900?style=for-the-badge) | Object storage for card images |
| ![boto3](https://img.shields.io/badge/boto3-FF9900?style=for-the-badge) | AWS SDK used to upload and delete S3 objects |
| ![Docker](https://img.shields.io/badge/Docker-6172FF?style=for-the-badge&logo=docker&logoColor=white) | Runs the local PostgreSQL database (with Docker Compose) |
| ![pytest](https://img.shields.io/badge/pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white) | Backend testing |
| ![Flake8](https://img.shields.io/badge/Flake8-3776AB?style=for-the-badge&logo=python&logoColor=white) | Python linting |
| ![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-00000?style=for-the-badge&logo=githubactions&logoColor=white) | Continuous integration |

## System Architecture

The backend receives HTTP requests from the React frontend and communicates with PostgreSQL to create, retrieve, update, and delete records.

AWS S3 handles card image storage separately from the relational database. The image file goes to S3, and only its URL is saved in the `card` table.

In local development, PostgreSQL runs in a Docker container started with Docker Compose. The Flask app runs on your machine and connects to it on port `5433`. In CI, GitHub Actions starts its own PostgreSQL service container instead.

```mermaid
flowchart LR
    FE["React Frontend"]
    API["Flask REST API<br/>flask run"]
    S3[("AWS S3<br/>card images")]

    subgraph Docker["Docker Compose (local)"]
        DB[("PostgreSQL 16<br/>inspiration_board_db<br/>dev + test databases")]
    end

    FE -->|"HTTP / JSON<br/>multipart/form-data"| API
    API -->|"SQLAlchemy<br/>localhost:5433"| DB
    API -->|"boto3: upload / delete"| S3
    FE -.->|"img src = image_url"| S3
```

## Project Structure

```text
back-end-inspiration-board/
├── .github/
│   └── workflows/
│       └── python-ci.yml
├── app/
│   ├── models/
│   │   ├── board.py
│   │   └── card.py
│   ├── routes/
│   │   ├── board_routes.py
│   │   ├── card_routes.py
│   │   └── route_utilities.py
│   ├── __init__.py
│   └── db.py
├── docker/
│   └── init-test-db.sql
├── migrations/
├── tests/
│   ├── conftest.py
│   ├── test_board_routes.py
│   ├── test_card_routes.py
│   └── test_models.py
├── .env
├── .gitignore
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Database Schema

The application uses PostgreSQL with two primary models: Board and Card.

### Entity Relationship Diagram

```mermaid
erDiagram
    BOARDS ||--o{ CARDS : has

    BOARDS {
        int board_id PK "NOT NULL"
        string title "NOT NULL"
        string owner "NOT NULL"
    }

    CARDS {
        int card_id PK "NOT NULL"
        int board_id FK "NOT NULL"
        string message "NOT NULL"
        int likes_count "NOT NULL, starts at 0"
        string image_url "nullable, null if no image"
    }
```

### Board Model

| Column | Type | Nullable | Description |
|---|---|---|---|
| `board_id` | Integer | No | Primary key, auto-increments |
| `title` | String | No | Board title |
| `owner` | String | No | Board owner |

### Card Model

| Column | Type | Nullable | Description |
|---|---|---|---|
| `card_id` | Integer | No | Primary key, auto-increments |
| `board_id` | Integer | No | Foreign key referencing `board.board_id` |
| `message` | String | No | Card message, 40 characters or less |
| `likes_count` | Integer | No | Number of likes; defaults to 0 |
| `image_url` | String | Yes | Public S3 URL of the card's image; `null` when the card has no image |

`image_url` is the only nullable column. It is added by the image upload migration, so cards that already exist keep working without an image. A card always needs a message; the image is optional.

`card.board_id` was nullable in the first migration. Migration `62654bd324ea` made it NOT NULL, so a card can't be saved without a board.

### Relationships

- A Board can have multiple Cards.
- Each Card belongs to one Board.
- A Card cannot exist without an associated Board.
- Deleting a Board also deletes its associated Cards (cascade).

## Prerequisites

Before running the backend locally, install:

- Python 3.13
- Docker Desktop with Docker Compose (check with `docker --version` and `docker compose version`)
- Git
- An AWS account with access to an S3 bucket (only needed for the image endpoints)

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/thaispbrito/back-end-inspiration-board.git

cd back-end-inspiration-board
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
```

Activate the environment:

**macOS / Linux**

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Environment Variables

Create a `.env` file in the project root.

Example development configuration:

```env
SQLALCHEMY_DATABASE_URI=postgresql://postgres:postgres@localhost:5433/inspiration_board_dev
SQLALCHEMY_TEST_DATABASE_URI=postgresql://postgres:postgres@localhost:5433/inspiration_board_test

AWS_ACCESS_KEY_ID=your-access-key-id
AWS_SECRET_ACCESS_KEY=your-secret-access-key
AWS_REGION=us-west-2
S3_BUCKET_NAME=your-bucket-name
```

| Variable | Used for |
|---|---|
| `SQLALCHEMY_DATABASE_URI` | Development database |
| `SQLALCHEMY_TEST_DATABASE_URI` | Test database used by pytest |
| `AWS_ACCESS_KEY_ID` | AWS credentials; read by boto3 automatically |
| `AWS_SECRET_ACCESS_KEY` | AWS credentials; read by boto3 automatically |
| `AWS_REGION` | Region the S3 bucket is in, e.g. `us-west-2` |
| `S3_BUCKET_NAME` | Name of the bucket that stores card images |

These URLs point at the Docker database on host port `5433`. If `SQLALCHEMY_DATABASE_URI` is not set, the app falls back to the same Docker development database.

**Check the port.** A `.env` that still says `5432` will silently connect to a locally installed PostgreSQL instead of the Docker one, and migrations will run against the wrong database.

Add the same variables in your deployment host's settings when you deploy.

**Do not commit `.env` files, AWS keys, or any other credentials to GitHub.** `.env` is listed in `.gitignore`; check that it stays out of every commit.

## AWS S3 Setup

The image endpoints need an S3 bucket that the API can write to and that browsers can read from.

### 1. Create the bucket

1. In the AWS console, open **S3** and choose **Create bucket**.
2. Pick a globally unique name (this is `S3_BUCKET_NAME`) and the region you'll use for `AWS_REGION`.
3. Leave **Object Ownership** on "ACLs disabled".
4. Under **Block Public Access**, turn off "Block public access to buckets and objects granted through new public bucket or access point policies" and "…through any public bucket or access point policies". This lets the bucket policy below make images readable.

### 2. Allow public reads of card images

Images are shown with `<img src={card.image_url} />`, so the browser must be able to load them without credentials. In the bucket's **Permissions → Bucket policy**, add (replace `your-bucket-name`):

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "PublicReadCardImages",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::your-bucket-name/cards/*"
    }
  ]
}
```

Only objects under `cards/` are public. Nothing else in the bucket is exposed.

### 3. Create credentials for the API

Create an IAM user (or role, on a host that supports one) for the backend, with only the permissions it needs:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["s3:PutObject", "s3:DeleteObject"],
      "Resource": "arn:aws:s3:::your-bucket-name/cards/*"
    }
  ]
}
```

Create an access key for that user and put it in `.env` as `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`. `boto3` reads these two variables on its own.

### How the upload works

1. React sends the image file to `POST /cards/<card_id>/image` as `multipart/form-data`, in a field named `image`.
2. Flask checks that the card exists and that the file is a PNG, JPEG, GIF or WebP image.
3. Flask uploads the file to S3 with `boto3`, under the key `cards/<card_id>/<random-id><ext>`, and sets its `Content-Type`.
4. Flask saves the public URL, `https://<bucket>.s3.<region>.amazonaws.com/<key>`, in the card's `image_url` column and returns the updated card.
5. React shows the image from `card.image_url`.

Removing an image (`DELETE /cards/<card_id>/image`) deletes the S3 object and sets `image_url` back to `null`.

Uploads are capped at 5 MB with `app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024` in `create_app`. Larger files get a `413` response.

**Alternative: private bucket.** Instead of a public-read policy, you can keep the bucket private and return presigned URLs from `s3.generate_presigned_url`. Presigned URLs expire, so they must be generated in `to_dict()` each time instead of saved in the database.

## Database Setup

Every engineer runs the same PostgreSQL 16 database in Docker, so the version, database names, credentials and schema match across the team.

### Docker database

`docker-compose.yml` defines one service, `db`, in a container named `inspiration_board_db`:

| Setting | Value |
|---|---|
| Image | `postgres:16` |
| User / password | `postgres` / `postgres` |
| Host port | `5433` (mapped to `5432` inside the container) |
| Databases | `inspiration_board_dev`, plus `inspiration_board_test` created by `docker/init-test-db.sql` |
| Data | Kept in the `postgres_data` volume between restarts |

Port `5433` is used instead of the default `5432` so it can't clash with a PostgreSQL already installed on your machine.

### Start the database

```bash
docker compose up -d
```

Check that the container is running:

```bash
docker compose ps
```

Stop it at the end of a session:

```bash
docker compose down      # stops the database and keeps your data
docker compose down -v   # stops it and deletes all data
```

**The test database is created only on a fresh volume.** `docker/init-test-db.sql` runs the first time the container starts with an empty `postgres_data` volume. If you started the database before this script was added, `inspiration_board_test` won't exist. Either reset the volume with `docker compose down -v` and `docker compose up -d`, which also deletes your development data, or create it by hand:

```bash
docker exec -it inspiration_board_db psql -U postgres -c "CREATE DATABASE inspiration_board_test;"
```

### Run database migrations

Apply existing migrations:

```bash
flask db upgrade
```

Check the current migration:

```bash
flask db current
```

### Generate a new migration

After modifying a SQLAlchemy model, generate a migration:

```bash
flask db migrate -m "describe your changes"
```

Review the generated migration before applying it.

Apply the migration:

```bash
flask db upgrade
```

For example, the card image column is added with:

```python
# app/models/card.py
from typing import Optional

image_url: Mapped[Optional[str]]
```

Also add `image_url=self.image_url` to `Card.to_dict()`.

```bash
flask db migrate -m "add image_url to card"
flask db upgrade
```

The column is optional, so existing cards without an image keep working.

**Important:** Changes to SQLAlchemy models do not automatically update the PostgreSQL database. Database schema changes must be applied through migrations.

### Team migration workflow

- Only the person who changes a model runs `flask db migrate`, and they commit the new migration file.
- Everyone else runs `flask db upgrade` after pulling.
- Running `flask db migrate` for a change a teammate already migrated creates duplicate migration heads.

## Running the App

With the database running and migrations applied:

```bash
flask run
```

The API is available at `http://127.0.0.1:5000`.

## API Documentation

The API exposes endpoints for managing boards, cards, and card images.

All JSON endpoints use `application/json` unless otherwise specified. The image upload endpoint uses `multipart/form-data`.

### All Routes

| Method | Endpoint | Description | Request body | Response body |
|---|---|---|---|---|
| GET | `/boards` | Retrieve all boards | – | List of Board objects |
| POST | `/boards` | Create a new board | `{ "title": "...", "owner": "..." }` | New Board object |
| GET | `/boards/<board_id>` | Retrieve one board | – | Board object |
| DELETE | `/boards/<board_id>` | Delete a board and its cards | – | Success message |
| GET | `/boards/<board_id>/cards` | Retrieve all cards for a board | – | List of Card objects |
| POST | `/boards/<board_id>/cards` | Create a card for a board | `{ "message": "..." }` | New Card object |
| DELETE | `/cards/<card_id>` | Delete a card | – | Success message |
| PUT | `/cards/<card_id>/like` | Update a card's like count | `{ "delta": 1 }` | Updated Card object |
| POST | `/cards/<card_id>/image` | Add an image to a card | Image file (`multipart/form-data`) | Updated Card with `image_url` |
| DELETE | `/cards/<card_id>/image` | Remove a card's image | – | Updated Card with `image_url: null` |

### Board Routes

#### GET `/boards`

Retrieves all boards, ordered by ID.

Example response (`200`):

```json
[
  {
    "board_id": 1,
    "title": "Pick-me-ups",
    "owner": "Shameka"
  }
]
```

#### POST `/boards`

Creates a new board.

Request body:

```json
{
  "title": "Pick-me-ups",
  "owner": "Jane"
}
```

Both `title` and `owner` are required and cannot be blank. Extra spaces are trimmed.

Example response (`201`):

```json
{
  "board_id": 1,
  "title": "Pick-me-ups",
  "owner": "Jane"
}
```

Returns `400` if `title` or `owner` is missing or blank.

#### GET `/boards/<board_id>`

Retrieves a board by its ID.

Example response (`200`):

```json
{
  "board_id": 1,
  "title": "Pick-me-ups",
  "owner": "Jane"
}
```

Returns `400` for an invalid ID (for example `/boards/abc`) and `404` if the board does not exist.

#### DELETE `/boards/<board_id>`

Deletes a board and its associated cards. Any card images are deleted from S3 too.

Returns a success response when the board is deleted, `400` for an invalid ID, and `404` if the board does not exist.

### Card Routes

#### GET `/boards/<board_id>/cards`

Retrieves all cards associated with a board, ordered by ID. Sorting by message or likes happens in the frontend.

Example response (`200`):

```json
[
  {
    "card_id": 1,
    "board_id": 1,
    "message": "You've got this!",
    "likes_count": 88,
    "image_url": null
  }
]
```

Returns `404` if the board does not exist.

#### POST `/boards/<board_id>/cards`

Creates a card on a board. The board ID comes from the URL, not the request body.

Request body:

```json
{
  "message": "You've got this!"
}
```

`message` is required, cannot be empty, and must be 40 characters or less.

Example response (`201`):

```json
{
  "card_id": 1,
  "board_id": 1,
  "message": "You've got this!",
  "likes_count": 0,
  "image_url": null
}
```

Returns `400` if the message is missing, empty or too long, and `404` if the board does not exist.

#### DELETE `/cards/<card_id>`

Deletes a card. If the card has an image, its S3 object is deleted too.

Returns a success response when the card is deleted, `400` for an invalid ID, and `404` if the card does not exist.

#### PUT `/cards/<card_id>/like`

Adds `delta` to the card's `likes_count`. The +1 button sends `{ "delta": 1 }`. The count never goes below 0.

Request body:

```json
{
  "delta": 1
}
```

`delta` must be an integer. Strings such as `"1"`, decimals, and booleans are rejected.

Example response (`200`):

```json
{
  "card_id": 1,
  "board_id": 1,
  "message": "You've got this!",
  "likes_count": 89,
  "image_url": null
}
```

Returns `400` if `delta` is missing or not an integer, and `404` if the card does not exist.

### Card Image Routes

#### POST `/cards/<card_id>/image`

Uploads an image for a card to S3 and saves its URL on the card. The card must already exist, so create it with `POST /boards/<board_id>/cards` first. Uploading a new image replaces the old one, and the old S3 object is deleted.

Request: `multipart/form-data` with the file in a field named `image`.

Allowed types: `image/png`, `image/jpeg`, `image/gif`, `image/webp`. Maximum size: 5 MB.

Example request from React:

```js
const formData = new FormData();
formData.append("image", file); // file from <input type="file" accept="image/*">
axios.post(`${API_URL}/cards/${cardId}/image`, formData);
```

Don't set the `Content-Type` header yourself; the browser sets it correctly for `FormData`.

Example with curl:

```bash
curl -X POST -F "image=@photo.png" http://127.0.0.1:5000/cards/1/image
```

Example response (`200`):

```json
{
  "card_id": 1,
  "board_id": 1,
  "message": "You've got this!",
  "likes_count": 0,
  "image_url": "https://your-bucket-name.s3.us-west-2.amazonaws.com/cards/1/3f2a9c0e8b1d4e6fa7c5d2b19e0f4a63.png"
}
```

| Status | When |
|---|---|
| `400` | No file in the `image` field, or the file is not an allowed image type |
| `404` | The card does not exist |
| `413` | The file is larger than 5 MB |

#### DELETE `/cards/<card_id>/image`

Deletes the card's image from S3 and sets `image_url` to `null`.

Example response (`200`):

```json
{
  "card_id": 1,
  "board_id": 1,
  "message": "You've got this!",
  "likes_count": 0,
  "image_url": null
}
```

Returns `404` if the card does not exist. If the card has no image, it returns the card unchanged with `image_url: null`.

### Error Responses

Errors return a JSON body with a status code of `400`, `404` or `413`, for example:

```json
{ "message": "Board 99 not found" }
```

Note: `validate_model` errors currently use the key `"message"`, while `create_model` errors use `"details"`. The team plans to agree on one key.

## Testing

The tests use the `inspiration_board_test` database in the Docker container, so start it first with `docker compose up -d`. Docker creates this database for you; see [Docker database](#docker-database) if it's missing.

Run the tests:

```bash
pytest
```


**Image tests never call real S3.** Use pytest's `monkeypatch` to replace the S3 client's `upload_fileobj` and `delete_object`, then check that `image_url` was saved or cleared. This keeps tests fast, free, and runnable without AWS credentials, including in CI.

## Linting

```bash
flake8 .
```

## Continuous Integration

GitHub Actions (`.github/workflows/python-ci.yml`) runs on every push and pull request to `main`. It doesn't use Docker Compose: it starts its own PostgreSQL service container on port `5432`, runs `flask db upgrade`, then runs Flake8 and pytest.

The workflow sets both database variables under `env:`, because the test fixtures read `SQLALCHEMY_TEST_DATABASE_URI`:

```yaml
SQLALCHEMY_DATABASE_URI: postgresql+psycopg2://postgres@localhost:5432/inspiration_board_test
SQLALCHEMY_TEST_DATABASE_URI: postgresql+psycopg2://postgres@localhost:5432/inspiration_board_test
```

CI does not need AWS credentials, because the image tests mock S3.

## Design Decisions

- **Deleting a board deletes its cards.** Cards cannot exist without a board, so the delete cascades.
- **Images stay in object storage.** The image file lives in S3, and the database stores only its URL, so the `card` table stays small and images survive app redeploys.
- **Likes are a counter on the card.** The like endpoint is a PUT that adds `delta` to `likes_count` and returns the updated card.
- **Validation happens twice.** The frontend forms check input before sending, and the API checks it again and returns a `400` with an error message.
- **Sorting happens in the frontend.** The API returns boards and cards in ID order, and `CardList` sorts cards by the user's choice.