# 🛒 Serverless E-Commerce API

![AWS](https://img.shields.io/badge/AWS-Serverless-FF9900?style=for-the-badge&logo=amazon-aws)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python)
![DynamoDB](https://img.shields.io/badge/DynamoDB-4053D6?style=for-the-badge&logo=amazon-dynamodb)

A fully serverless e-commerce backend — like the core of Noon or Amazon — built without a single server to manage.

---

## 🏗️ Architecture

```
  Mobile App / Website
          │
          ▼
  ┌───────────────────────────────────────┐
  │          API Gateway                  │
  │   GET  /products  ──────────────┐    │
  │   POST /order     ──────────┐   │    │
  │   GET  /orders    ───────┐  │   │    │
  └─────────────────────────────────────┘
                           │  │   │
                           ▼  ▼   ▼
                      ⚡ Lambda Function
                           │
               ┌───────────┴───────────┐
               ▼                       ▼
        DynamoDB                  DynamoDB
        (products)                (orders)
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/products` | List all products with stock |
| `POST` | `/order` | Place a new order |
| `GET` | `/orders` | View all orders |

---

## 📦 Example Usage

**Browse products:**
```bash
curl https://your-api/products
```

**Place an order:**
```bash
curl -X POST https://your-api/order \
  -H "Content-Type: application/json" \
  -d '{"username": "Mohamed", "product_id": "p001"}'
```

**Response:**
```json
{
  "message": "✅ Order #03b4061e placed!",
  "order": {
    "id": "03b4061e",
    "product": "Samsung Laptop",
    "price": 3500,
    "status": "⏳ Processing",
    "ordered_at": "2026-05-19T04:29:43"
  }
}
```

---

## 🧠 SA Design Decisions

| Decision | Why |
|----------|-----|
| API Gateway + Lambda | No server to provision, patch, or scale |
| DynamoDB over RDS | Orders are key-value lookups — no joins needed, infinite scale |
| PAY_PER_REQUEST billing | No capacity planning — scales to zero and to millions |
| Separate products/orders tables | Independent scaling and access patterns |

---

## 🚀 Deploy Locally (with LocalStack)

```bash
# Start LocalStack
docker run -d --name localstack -p 4566:4566 localstack/localstack:3.8.1

export AWS_ACCESS_KEY_ID=test
export AWS_SECRET_ACCESS_KEY=test
export AWS_DEFAULT_REGION=us-east-1

# Deploy full stack
cd 02-ecommerce-api
python3 deploy.py

# Test all endpoints
python3 test_store.py
```

---

## 📂 Project Structure

```
02-ecommerce-api/
├── store.py       # Lambda handler — all business logic
├── deploy.py      # Deploys API Gateway + Lambda + DynamoDB
├── test_store.py  # Integration tests
└── README.md
```

---

## 💡 Real-World Use Cases

- Retail e-commerce backend
- Food delivery order management
- Ticket booking system
- Any CRUD API without server management

---

*Runs locally with LocalStack — zero AWS cost during development.*
