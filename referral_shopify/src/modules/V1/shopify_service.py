import httpx
import uuid
import logging

logger = logging.getLogger("uvicorn")

async def create_discount_code(
    shop: str,
    access_token: str,
    code_prefix: str,
    reward_type: str, # "percentage" or "fixed_amount"
    reward_value: float,
    expiration_days: int = 30
):
    """
    Creates a unique discount code in Shopify for the referee.
    """
    unique_code = f"{code_prefix}-{uuid.uuid4().hex[:6].upper()}"
    
    # Calculate timestamps (optional, for now just start immediately)
    # Using 'value_type' mapping
    # Shopify types: 'fixed_amount', 'percentage'
    
    shopify_value_type = "fixed_amount"
    value = f"-{reward_value}"
    
    if reward_type == "percentage":
        shopify_value_type = "percentage"
        value = f"-{reward_value}" # Shopify expects negative for percentage off? Actually usually just negative number.
    
    # Price Rule Payload
    price_rule_payload = {
        "price_rule": {
            "title": f"Referral Reward: {unique_code}",
            "target_type": "line_item",
            "target_selection": "all",
            "allocation_method": "across",
            "value_type": shopify_value_type,
            "value": value,
            "customer_selection": "all",
            "usage_limit": 1,
            "starts_at": "2024-01-01T00:00:00Z" # Ideally current time
        }
    }
    
    headers = {"X-Shopify-Access-Token": access_token}
    url = f"https://{shop}/admin/api/2023-10/price_rules.json"
    
    async with httpx.AsyncClient() as client:
        # 1. Create Price Rule
        resp = await client.post(url, json=price_rule_payload, headers=headers)
        if resp.status_code != 201:
            logger.error(f"Shopify Price Rule Error: {resp.text}")
            return None
            
        price_rule = resp.json().get("price_rule")
        price_rule_id = price_rule["id"]
        
        # 2. Create Discount Code
        code_url = f"https://{shop}/admin/api/2023-10/price_rules/{price_rule_id}/discount_codes.json"
        code_payload = {
            "discount_code": {
                "code": unique_code
            }
        }
        
        resp_code = await client.post(code_url, json=code_payload, headers=headers)
        if resp_code.status_code != 201:
            logger.error(f"Shopify Discount Code Error: {resp_code.text}")
            return None
            
    return unique_code

from src.modules.V1.models import ReferralProgram


async def ensure_program_price_rule(shop: str, access_token: str, program: ReferralProgram):
    """
    Creates (or finds) a Master Price Rule for the given Referral Program.
    """
    url = f"https://{shop}/admin/api/2023-10/price_rules.json"
    headers = {"X-Shopify-Access-Token": access_token}
    
    # 1. Deterministic Title
    title = f"REFERRAL-PROGRAM-{program.id}-REWARD" 
    
    async with httpx.AsyncClient() as client:
        # Strategy: Try to CREATE first. If it exists (422), then FIND it.
        # This is more efficient than listing 1000s of rules.
        
        reward_type = program.referee_reward_type
        reward_value = float(program.referee_reward_value)
        
        shopify_value_type = "fixed_amount"
        value = f"-{reward_value}"
        if reward_type == "percentage":
             shopify_value_type = "percentage"
             value = f"-{reward_value}" 
             
        price_rule_payload = {
            "price_rule": {
                "title": title,
                "target_type": "line_item",
                "target_selection": "all",
                "allocation_method": "across",
                "value_type": shopify_value_type,
                "value": value,
                "customer_selection": "all",
                "starts_at": "2024-01-01T00:00:00Z"
            }
        }
        
        resp_create = await client.post(url, json=price_rule_payload, headers=headers)
        
        if resp_create.status_code == 201:
             logger.info(f"Created new Master Price Rule: {title}")
             return resp_create.json()["price_rule"]["id"]
        
        # If 422, it might mean "Title has already been taken"
        if resp_create.status_code == 422:
             logger.info(f"Master Price Rule {title} likely exists (422), searching found...")
        else:
             logger.warning(f"Failed to create Master Price Rule {title}: {resp_create.text}")
             # We still try to find it just in case
        
        # Fallback: Search for it (handling pagination if needed, but let's try strict title match)
        # We use limit=250 to catch most
        params = {"limit": 250} 
        resp_list = await client.get(url, headers=headers, params=params)
        
        if resp_list.status_code == 200:
            existing_rules = resp_list.json().get("price_rules", [])
            for rule in existing_rules:
                if rule["title"] == title:
                     # CRITICAL FIX: Ensure usage_limit is None (Unlimited)
                     # If it has a limit, we must remove it, otherwise only N referrals work total.
                     if rule.get("usage_limit") is not None:
                         logger.info(f"Fixing usage_limit on Master Price Rule {rule['id']}...")
                         update_url = f"https://{shop}/admin/api/2023-10/price_rules/{rule['id']}.json"
                         update_payload = {
                             "price_rule": {
                                 "id": rule['id'],
                                 "usage_limit": None 
                             }
                         }
                         await client.put(update_url, json=update_payload, headers=headers)
                         
                     return rule["id"]
                     
        logger.error(f"Could not find or create Price Rule: {title}")
        return None

async def create_referral_discount_code(shop: str, access_token: str, program: ReferralProgram, code: str):
    """
    Attaches a specific referral code (e.g., REF-123) to the program's Master Price Rule.
    """
    # 1. Get Master Rule ID
    rule_id = await ensure_program_price_rule(shop, access_token, program)
    if not rule_id:
        logger.error("Failed to obtain Rule ID")
        return False
        
    # 2. Create Discount Code attached to this Rule
    url = f"https://{shop}/admin/api/2023-10/price_rules/{rule_id}/discount_codes.json"
    headers = {"X-Shopify-Access-Token": access_token}
    
    payload = {
        "discount_code": {
            "code": code
        }
    }
    
    async with httpx.AsyncClient() as client:
        resp = await client.post(url, json=payload, headers=headers)
        
        if resp.status_code == 201:
            logger.info(f"Registered referral code in Shopify: {code}")
            return True
            
        if resp.status_code == 422: # Already exists
            # Check if it really exists or if it's another error
            errors = resp.json().get("errors", {})
            if "code" in errors and "has already been taken" in str(errors["code"]):
                logger.info(f"Referral code already exists in Shopify: {code}")
                return True
            
        logger.error(f"Failed to register discount code {code}: {resp.text}")
        return False
