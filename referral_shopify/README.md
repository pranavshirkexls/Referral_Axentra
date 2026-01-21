# Shopify Referral API Backend

This is the backend service for the Shopify Referral system, built with **FastAPI**. It handles referral tracking, webhook processing from Shopify, and managing referral rewards.

## Features

- **Shopify Integration**: Handles authenticating with Shopify and receiving webhooks (Orders, Customers).
- **Referral Logic**: Tracks referrals using a unique code system.
- **Database**: Uses PostgreSQL for storing referral data, rewards, and logs.
- **REST API**: Provides endpoints for the frontend to retrieve referral stats and manage settings.

## How It Works

### 1. Authentication
The app uses **OAuth** to connect with Shopify.
- **Endpoints**: `/api/v1/auth/install`, `/api/v1/auth/callback`
- Stores the shop's Access Token in the database (`shopify_details` table) to make future API calls.

### 2. Generating Referrals
When a user sees the referral widget on the frontend:
- **Endpoint**: `POST /api/v1/referral/create`
- The backend checks if the user exists.
- If not, it creates a new user and generates a unique **Referral Code** (e.g., `REF-1234-abc`).
- Returns a unique shareable link: `https://store.com?ref=REF-1234-abc`.

### 3. Tracking & Commission (Webhooks)
When a purchase is made on Shopify:
- The app listens for the `orders/paid` webhook at `/api/v1/webhooks/orders/paid`.
- It analyzes the order's **Landing Site** URL or Cart Attributes to find the `ref` code.
- **Fraud Check**: Ensures a user cannot refer themselves or refer the same person twice.
- **Reward**: If valid, records a commission (currently set to a flat **$5.00**) in the `referrals` table.

### 4. Redeeming Earnings
Users can redeem their accumulated earnings:
- **Endpoint**: `POST /api/v1/referral/redeem`
- The backend sums up all `paid` (unredeemed) referrals.
- It calls Shopify's API to generate a unique **Discount Code** for that amount.
- Marks the referrals as `redeemed` and returns the discount code to the user.

## proper cleanup of unwanted files

This project structure has been cleaned up to remove temporary debugging scripts. The core logic resides in `referral_shopify/src`.

## Prerequisites

- [Python 3.10+](https://www.python.org/downloads/)
- [PostgreSQL](https://www.postgresql.org/)
- `pip` (Python package manager)

## Installation

1.  **Clone or navigate to the repository**:
    ```bash
    cd c:\Users\Pranav\Desktop\Referral_Backend
    ```

2.  **Create a Virtual Environment** (optional but recommended):
    ```bash
    python -m venv venv
    .\venv\Scripts\activate
    ```

3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## Configuration

Ensure you have a `.env` file in `referral_shopify/` (or the root where you run the app) with the following variables:

```env
DATABASE_URL=postgresql://user:password@localhost:5432/dbname
DB_HOST=localhost
DB_PORT=5432
DB_NAME=<your_db_name>
DB_USER=<your_db_user>
DB_PASSWORD=<your_db_password>

SHOPIFY_API_KEY=<your_shopify_api_key>
SHOPIFY_API_SECRET=<your_shopify_api_secret>
SHOPIFY_APP_URL=<your_ngrok_or_hosted_url>
```

## Running the Application

Run the FastAPI server using `uvicorn`:

```bash
uvicorn referral_shopify.src.app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.
Link to API Docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

## Project Structure

- `referral_shopify/src/app`: Core application setup (FastAPI app, database connection, settings).
- `referral_shopify/src/modules`: Feature modules (V1, etc.) containing models, schemas, and routers.
