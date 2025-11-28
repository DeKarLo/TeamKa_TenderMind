# etl_to_mongo.py

import os
import time
import requests
from dotenv import load_dotenv
from pymongo import MongoClient, UpdateOne
from urllib.parse import urlparse

load_dotenv()

# === CONFIG ===
DATE_FROM = os.getenv("DATE_FROM", "2025-11-01")
DATE_TO = os.getenv("DATE_TO", "2025-11-12")

BASE_URL = os.getenv("BASE_URL", "https://ows.goszakup.gov.kz/v3")
API_TOKEN = os.getenv("API_TOKEN", "")
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB = os.getenv("MONGO_DB", "ai_procure")

# максимум записей, которые тянем с одного эндпоинта /v3
MAX_ITEMS_PER_ENDPOINT = int(os.getenv("MAX_ITEMS_PER_ENDPOINT", "15000"))

# derive host for relative next_page типа "/v3/lots?page=2..."
parsed = urlparse(BASE_URL)
API_HOST = f"{parsed.scheme}://{parsed.netloc}"

session = requests.Session()
session.headers.update({
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json",
})

mongo_client = MongoClient(MONGO_URI)
db = mongo_client[MONGO_DB]


# ================== CORE FETCHER /v3 (c датами + next_page) ==================

def fetch_with_date_and_pagination(
    path: str,
    date_from: str,
    date_to: str,
    extra_params: dict | None = None,
    max_items: int | None = MAX_ITEMS_PER_ENDPOINT,
):
    """
    Universal fetcher for /v3:
    - добавляет ?date_from=...&date_to=...
    - ходит по next_page пока не кончатся данные
    - работает для /lots, /contract, /acts, /treasury-pay и т.п.
    - режет по max_items
    """
    if extra_params is None:
        extra_params = {}

    params = {
        "date_from": date_from,
        "date_to": date_to,
        "limit": 500,
        **extra_params,
    }

    base_url = BASE_URL.rstrip("/")
    url = base_url + path

    all_items: list[dict] = []
    next_page_url: str | None = url
    first_call = True

    while next_page_url:
        if first_call:
            full_url = next_page_url
            query_params = params
            first_call = False
        else:
            full_url = next_page_url
            query_params = None

        print(f"[FETCH] {full_url} params={query_params}")
        resp = session.get(full_url, params=query_params, timeout=60)

        if resp.status_code != 200:
            print(f"[ERROR] {resp.status_code} {resp.text[:300]}")
            break

        data = resp.json()

        items = data.get("items")
        if isinstance(items, list):
            all_items.extend(items)
        else:
            if isinstance(data, list):
                all_items.extend(data)
            else:
                print("[WARN] unexpected response format, stopping.")
                break

        if max_items is not None and len(all_items) >= max_items:
            all_items = all_items[:max_items]
            print(f"[LIMIT] {path}: reached max_items={max_items}, stopping pagination.")
            break

        next_page = data.get("next_page")
        if next_page:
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


# ================== FETCHER ДЛЯ /v2/refs ==================

def fetch_refs(ref_name: str):
    """
    Тянет справочник из /v2/refs/<ref_name>
    Без date_from/date_to, обычно без пагинации.
    """
    url = f"https://ows.goszakup.gov.kz/v2/refs/{ref_name}"
    print(f"[FETCH REF] {url}")

    resp = session.get(url, timeout=60)
    if resp.status_code != 200:
        print(f"[ERROR REF] {resp.status_code} {resp.text[:300]}")
        return []

    data = resp.json()

    if isinstance(data, dict) and "items" in data:
        return data["items"]
    if isinstance(data, list):
        return data

    print("[WARN REF] unexpected ref format")
    return []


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


def upsert_refs(collection_name: str, items: list[dict]):
    """
    Для справочников:
    - чистим коллекцию
    - заливаем всё с _id = item.id или item.code
    """
    coll = db[collection_name]
    coll.delete_many({})
    if not items:
        print(f"[REF SKIP] {collection_name}: empty items")
        return

    ops = []
    for item in items:
        item_id = item.get("id") or item.get("code")
        if item_id is None:
            continue
        ops.append(
            UpdateOne(
                {"_id": item_id},
                {"$set": item},
                upsert=True
            )
        )

    if not ops:
        print(f"[REF SKIP] {collection_name}: no ops")
        return

    result = coll.bulk_write(ops, ordered=False)
    print(
        f"[REF UPSERT] {collection_name}: "
        f"upserted={len(result.upserted_ids)}, "
        f"matched={result.matched_count}, "
        f"modified={result.modified_count}"
    )


# ================== SYNC ФУНКЦИИ ДЛЯ /v2/refs ==================

def sync_refs(ref_name: str, collection_name: str):
    items = fetch_refs(ref_name)
    print(f"[REF] {ref_name}: {len(items)} items")
    upsert_refs(collection_name, items)


def sync_all_refs():
    # сюда добавляй любые справочники, которые тебе нужны
    sync_refs("ref_lots_status", "ref_lots_status")
    sync_refs("ref_bids_status", "ref_bids_status")
    sync_refs("ref_contract_status", "ref_contract_status")
    sync_refs("ref_trade_methods", "ref_trade_methods")
    sync_refs("ref_subject_types", "ref_subject_types")
    # пример: sync_refs("ref_units", "ref_units")


# ================== SYNC ФУНКЦИИ ДЛЯ /v3 ==================

def sync_participants():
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

    # 1) сначала тянем справочники /v2/refs
    sync_all_refs()

    # 2) потом тянем "живые" данные /v3
    sync_participants()
    sync_rnu_requests()
    sync_customers()
    sync_plan_points()
    sync_lots()
    sync_applications()
    sync_contracts()
    sync_contract_items()
    sync_acts()
    sync_payments()


if __name__ == "__main__":
    main()
