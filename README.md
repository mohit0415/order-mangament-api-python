# Order Management API (Python/FastAPI)

A robust, production-ready RESTful API for order and product management, built with FastAPI, SQLAlchemy, and JWT authentication. This project demonstrates best practices in API design, security, rate limiting, and modular code structure.

## Features

- **User & Admin Authentication** (JWT-based)
- **Order Management**: Place, view, and cancel orders (user)
- **Admin Order Control**: Confirm, ship, deliver, and cancel any order
- **Product Management**: Add new products (admin)
- **Rate Limiting**: Per-endpoint request limits
- **Structured Logging**: For all critical actions and errors
- **Swagger/OpenAPI Docs**: Auto-generated, well-documented endpoints
- **Modular Codebase**: Clear separation of controllers, services, models, helpers, and database

## Tech Stack

- **Python 3.12+**
- **FastAPI**
- **SQLAlchemy** (ORM)
- **SQLite** (default, easily swappable)
- **PyJWT/Jose** (JWT tokens)
- **SlowAPI** (rate limiting)
- **Uvicorn** (recommended ASGI server)

## Project Structure

```
order-mangament-api-python/
├── main.py                # FastAPI app entrypoint
├── controllers/           # API route definitions
├── services/              # Business logic
├── db/                    # Database models & config
├── models/                # Pydantic request/response schemas
├── helpers/               # Utilities, logging, custom exceptions
├── limiters/              # Rate limiting setup
├── logs/                  # Log files
├── README.md
├── .gitignore
└── ...
```

## Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/order-mangament-api-python.git
cd order-mangament-api-python
```

### 2. Create a virtual environment & install dependencies
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt  # or use pyproject.toml/poetry if configured
```

### 3. Run the application
```bash
uvicorn main:myapp --reload
```

- The API will be available at: `http://localhost:8000`
- Swagger UI docs: `http://localhost:8000/docs`

## API Overview

- **/login**: Obtain JWT token (user/admin)
- **/makeOrderUser**: Place a new order (user)
- **/getOrderUser**: List user's orders
- **/getOrdDetailUser/{order_id}**: Get order details (user)
- **/cancelOrdUser/{order_id}**: Cancel user's order
- **/viewOrdAdmin**: List all orders (admin)
- **/viewPerOrdAdmin/{ord_id}**: Get order details (admin)
- **/confirmAdmin/{order_id}**: Confirm order (admin)
- **/shipAdmin/{order_id}**: Ship order (admin)
- **/delAdmin/{order_id}**: Mark order as delivered (admin)
- **/cancelOrdAdmin/{order_id}**: Cancel any order (admin)
- **/addPrdAdmin**: Add a new product (admin)

> See Swagger UI for full request/response models and try out endpoints interactively.

## Authentication
- All endpoints (except `/login`) require a valid JWT token in the `Authorization: Bearer <token>` header.
- Admin endpoints require an admin role.

## Rate Limiting
- Per-user and per-endpoint limits are enforced (see error messages for details).

## Logging
- All actions and errors are logged to `logs/Order_Analyzer.log`.

## Customization
- Update `SECRET_KEY` and other settings in `services/order_services.py` for production use.
- Swap out SQLite for another DB by editing `db/database_config.py`.

## Contributing
Pull requests are welcome! For major changes, please open an issue first to discuss what you would like to change.


---

*Project by MOHIT SAI KUMAR MADIREDDY-BACKEND DEVELOPER. For interview/demo purposes. Contact: your.madireddymohit@gmail.com*