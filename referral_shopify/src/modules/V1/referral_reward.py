import httpx

LOYALTY_URL = "http://loyalty_Endpoints"

async def credit_loyalty_points(
    *,
    shop: str,
    email: str,
    points: int,
    order_id: str,
    referral_code: str
):
    url = f"{LOYALTY_URL}/referral/add_points/"

    payload = {
        "shop": shop,
        "email": email,
        "points": points,
        "order_id": order_id,
        "referral_code": referral_code
    }

    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.post(url, json=payload)

        print("LOYALTY URL:", url)
        print("LOYALTY PAYLOAD:", payload)
        print("LOYALTY STATUS:", response.status_code)
        print("LOYALTY RESPONSE:", response.text)

    if response.status_code != 200:
        raise Exception(
            f"Loyalty error {response.status_code}: {response.text}"
        )

    return response.json()
