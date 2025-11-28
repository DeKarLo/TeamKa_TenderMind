# build_index_csv.py

import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer

# ---------------------- 1. Настройки ----------------------
CSV_PATH = "lots_supplier_items.csv"   # <-- сюда путь к твоему CSV
OUTPUT_INDEX = "tenders_index.npz"

# ---------------------- 2. Читаем CSV ----------------------
df = pd.read_csv(CSV_PATH)

print(f"[OK] Loaded CSV: {df.shape}")

# Проверим, что нужные колонки вообще есть
required_cols = [
    "lot_id",
    "name",
    "customer_bin",
    "supplier_bin",
    "price_per_unit",
    "quantity",
    "total_sum",
    "date",
]

missing = [c for c in required_cols if c not in df.columns]
if missing:
    raise ValueError(f"В CSV нет обязательных колонок: {missing}")

# Оставляем только строки, где есть supplier_bin и адекватное name
df = df[df["supplier_bin"].notna()].copy()
df["name"] = df["name"].fillna("").astype(str).str.strip()
df = df[df["name"] != ""]

print(f"[OK] After filtering by supplier_bin & name: {df.shape}")

if df.empty:
    raise SystemExit("Нет строк для индекса после фильтрации!")

# ---------------------- 3. Подготовка данных ----------------------
texts = df["name"].tolist()
lot_ids = df["lot_id"].tolist()
names = df["name"].tolist()
customer_bins = df["customer_bin"].astype(str).tolist()
supplier_bins = df["supplier_bin"].astype(str).tolist()
prices = df["price_per_unit"].astype(float).tolist()
quantities = df["quantity"].astype(float).tolist()
totals = df["total_sum"].astype(float).tolist()
dates = df["date"].astype(str).tolist()

print(f"Текстов для эмбеддингов: {len(texts)}")

# ---------------------- 4. Загружаем модель ----------------------
model = SentenceTransformer(
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
    device="cpu",   # если есть GPU → "cuda"
)

# ---------------------- 5. Считаем эмбеддинги ----------------------
lot_embeddings = model.encode(
    texts,
    convert_to_numpy=True,
    normalize_embeddings=True,
    batch_size=128,
)

lot_embeddings = lot_embeddings.astype(np.float32)

# ---------------------- 6. Сохраняем индекс ----------------------
np.savez(
    OUTPUT_INDEX,
    lot_embeddings=lot_embeddings,
    lot_ids=np.array(lot_ids),
    names=np.array(names, dtype=object),
    customer_bins=np.array(customer_bins, dtype=object),
    supplier_bins=np.array(supplier_bins, dtype=object),
    prices=np.array(prices, dtype=np.float32),
    quantities=np.array(quantities, dtype=np.float32),
    totals=np.array(totals, dtype=np.float32),
    dates=np.array(dates, dtype=object),
)

print(f"[OK] Индекс сохранён в {OUTPUT_INDEX}")
