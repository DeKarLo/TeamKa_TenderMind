# etl_to_mongo.py

import os
import time
import requests
from dotenv import load_dotenv
from pymongo import MongoClient, UpdateOne
from urllib.parse import urlparse

load_dotenv()

# === CONFIG ===
DATE_FROM = os.getenv("DATE_FROM", "2023-01-01")
DATE_TO = os.getenv("DATE_TO", "2024-01-01")


BASE_URL = os.getenv("BASE_URL", "https://ows.goszakup.gov.kz/v3")
API_TOKEN = os.getenv("API_TOKEN", "")
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB = os.getenv("MONGO_DB", "ai_procure")

# максимум записей, которые тянем с одного эндпоинта
MAX_ITEMS_PER_ENDPOINT = int(os.getenv("MAX_ITEMS_PER_ENDPOINT", "1000000"))

# derive host for relative next_page like "/v3/lots?page=2..."
parsed = urlparse(BASE_URL)
API_HOST = f"{parsed.scheme}://{parsed.netloc}"

session = requests.Session()
session.headers.update({
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json",
})

mongo_client = MongoClient(MONGO_URI)
db = mongo_client[MONGO_DB]


# ================== CORE FETCHER WITH DATE + NEXT_PAGE ==================

def fetch_with_date_and_pagination(
    path: str,
    date_from: str,
    date_to: str,
    extra_params: dict | None = None,
    max_items: int | None = MAX_ITEMS_PER_ENDPOINT,
):
    """
    Universal fetcher:
    - adds ?date_from=...&date_to=...
    - follows `next_page` until None
    - works for endpoints like /lots, /contract, /acts, etc.
    - останавливается, когда достигнут max_items
    """
    if extra_params is None:
        extra_params = {}

    # base params (you can change param names here if API differs)
    params = {
        "date_from": date_from,
        "date_to": date_to,
        "limit": 500,      # max page size, API still cuts to 500
        **extra_params,
    }

    base_url = BASE_URL.rstrip("/")
    url = base_url + path

    all_items: list[dict] = []
    next_page_url: str | None = url
    first_call = True

    while next_page_url:
        if first_call:
            # first call → use base URL + params
            full_url = next_page_url
            query_params = params
            first_call = False
        else:
            # next_page already includes full query → no params
            full_url = next_page_url
            query_params = None

        print(f"[FETCH] {full_url} params={query_params}")
        resp = session.get(full_url, params=query_params, timeout=60)

        if resp.status_code != 200:
            print(f"[ERROR] {resp.status_code} {resp.text[:300]}")
            break

        data = resp.json()

        # expected structure: { "items": [...], "next_page": "/v3/..." }
        items = data.get("items")
        if isinstance(items, list):
            all_items.extend(items)
        else:
            # fallback: if data itself is a list or another format
            if isinstance(data, list):
                all_items.extend(data)
            else:
                print("[WARN] unexpected response format, stopping.")
                break

        # === LIMIT CHECK ===
        if max_items is not None and len(all_items) >= max_items:
            all_items = all_items[:max_items]
            print(f"[LIMIT] {path}: reached max_items={max_items}, stopping pagination.")
            break

        next_page = data.get("next_page")
        if next_page:
            # can be full URL or relative path
            if next_page.startswith("http"):
                next_page_url = next_page
            else:
                next_page_url = f"{API_HOST}{next_page}"
        else:
            next_page_url = None

        print(f"[PROGRESS] {path}: total_loaded={len(all_items)}")
        time.sleep(0.15)

    print(f"[DONE] {path}: final_total={len(all_items)}")
    return all_items


# ================== MONGO UPSERT ==================

def upsert_many(collection_name: str, items: list[dict], id_field: str = "id"):
    if not items:
        print(f"[SKIP] {collection_name}: no items")
        return

    coll = db[collection_name]
    ops = []

    for item in items:
        doc_id = item.get(id_field)
        if doc_id is None:
            print(f"[WARN] {collection_name}: no {id_field} in item")
            continue

        ops.append(
            UpdateOne(
                {"_id": doc_id},
                {"$set": item},
                upsert=True
            )
        )

    if not ops:
        print(f"[SKIP] {collection_name}: no ops")
        return

    result = coll.bulk_write(ops, ordered=False)
    print(
        f"[UPSERT] {collection_name}: "
        f"matched={result.matched_count}, "
        f"upserted={len(result.upserted_ids)}, "
        f"modified={result.modified_count}"
    )


# ================== SYNC FUNCTIONS FOR EACH ENDPOINT ==================
# If some endpoint does NOT support date_from/date_to,
# remove them from that particular sync_* and call a simpler fetch.


def sync_participants():
    # /subject/all might not support date_from/date_to — if it fails, remove them.
    items = fetch_with_date_and_pagination("/subject/all", DATE_FROM, DATE_TO)
    upsert_many("participants", items, id_field="pid")


def sync_rnu_requests():
    items = fetch_with_date_and_pagination("/rnu", DATE_FROM, DATE_TO)
    upsert_many("rnu_requests", items, id_field="pid")


def sync_customers():
    items = fetch_with_date_and_pagination("/plans", DATE_FROM, DATE_TO)
    upsert_many("customers", items, id_field="pid")


def sync_plan_points():
    items = fetch_with_date_and_pagination("/plans/all", DATE_FROM, DATE_TO)
    upsert_many("plan_points", items, id_field="id")


def sync_lots():
    # /lots with date_from/date_to + next_page + max_items
    items = fetch_with_date_and_pagination("/lots", DATE_FROM, DATE_TO)
    upsert_many("lots", items, id_field="id")


def sync_applications():
    items = fetch_with_date_and_pagination("/trd-app", DATE_FROM, DATE_TO)
    upsert_many("applications", items, id_field="id")


def sync_contracts():
    items = fetch_with_date_and_pagination("/contract", DATE_FROM, DATE_TO)
    upsert_many("contracts", items, id_field="id")


def sync_contract_items():
    items = fetch_with_date_and_pagination("/contract/all", DATE_FROM, DATE_TO)
    upsert_many("contract_items", items, id_field="id")


def sync_acts():
    items = fetch_with_date_and_pagination("/acts", DATE_FROM, DATE_TO)
    upsert_many("acts", items, id_field="id")


def sync_payments():
    items = fetch_with_date_and_pagination("/treasury-pay", DATE_FROM, DATE_TO)
    upsert_many("payments", items, id_field="id")


# ================== MAIN ==================

def main():
    print(f"Using date_from={DATE_FROM}, date_to={DATE_TO}")
    print(f"Max items per endpoint = {MAX_ITEMS_PER_ENDPOINT}")

   
    sync_rnu_requests()
   
    sync_plan_points()
    sync_lots()
    sync_applications()
    sync_contracts()
    sync_contract_items()
    sync_acts()
    sync_payments()


if __name__ == "__main__":
    main()

