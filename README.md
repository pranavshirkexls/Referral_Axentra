# Referral Axentra

Referral Axentra is a comprehensive referral marketing solution for Shopify stores. It consists of a modern React-based admin dashboard and a robust FastAPI backend that handles referral tracking, reward distribution, and Shopify integration.

## Project Structure

The project is divided into two main components:

- **`Referral_Frontend/`**: A React application built with Vite for the admin dashboard.
- **`referral_shopify/`**: A FastAPI (Python) backend service handling API requests, webhooks, and database operations.

---

## 🚀 Getting Started

### Prerequisites

- Node.js & npm (for Frontend)
- Python 3.10+ (for Backend)
- PostgreSQL (Database)
- Ngrok (for local webhook testing)

### 1. Backend Setup (`referral_shopify`)

The backend is built with FastAPI and uses SQLAlchemy for database management.

#### Installation

1. Navigate to the backend directory:
   ```bash
   cd referral_shopify
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # Linux/Mac
   source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure Environment Variables:
   - Create a `.env` file in `referral_shopify/` (see `.env.example` if available or settings.py).
   - key variables: `DATABASE_URL`, `SHOPIFY_API_KEY`, `SHOPIFY_API_SECRET`, `JWT_SECRET`.

#### Running the Server

Start the live server (default port 8000):
```bash
uvicorn src.app.main:app --reload
```

#### Key Files & Modules

- **`src/app/main.py`**: The entry point of the FastAPI application. Content includes CORS configuration and router registration.
- **`src/modules/V1/webhooks.py`**: Handles incoming Shopify webhooks (e.g., `orders/paid`) to attribute sales to referrers.
- **`src/modules/V1/referrals.py`**: Contains endpoints for creating referral links, validating codes, and fetching statistics.
- **`src/modules/V1/shopify_service.py`**: Service logic for interacting with the Shopify Admin API (creating Price Rules and Discount Codes).
- **`shopify_scripts/referral_tracking.liquid`**: The client-side script that must be added to the Shopify theme. It handles not just tracking but also displaying the "Welcome" and "Join Program" popups.

### 2. Frontend Setup (`Referral_Frontend`)

The dashboard is built with React, Vite, and Tailwind CSS.

#### Installation

1. Navigate to the frontend directory:
   ```bash
   cd Referral_Frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```

#### Running the Development Server

Start the Vite development server:
```bash
npm run dev
```

#### Key Files

- **`src/pages/analytics.tsx`**: The main analytics dashboard. Displays charts and stats for referral performance (Top Channels, Revenue, etc.).
- **`src/components/`**: Reusable UI components (using Shadcn UI/Radix primitives).
- **`package.json`**: Lists all dependencies including `react`, `recharts` for charts, and `lucide-react` for icons.

---

## 🛠 Features

- **Referral Tracking**: Automatically tracks referrals via unique links (`?ref=CODE`) and manual code entry.
- **Reward System**: Automatically generates Shopify Discount Codes for referees.
- **Dashboard**: Visual analytics for campaign performance.
- **Popups**: custom Liquid scripts to show "You've been referred" and "Join Program" popups on the store.

## 📦 Dependencies

### Backend (Python)
- `fastapi`, `uvicorn`: API Server
- `sqlalchemy`, `asyncpg`: Database ORM and Driver
- `httpx`, `requests`: HTTP Clients
- `pydantic`: Data validation
- `python-dotenv`: Environment management

### Frontend (JavaScript/TypeScript)
- `react`, `react-dom`: UI Framework
- `vite`: Build tool
- `tailwindcss`: Styling
- `wouter`: Routing
- `recharts`: Data Visualization
