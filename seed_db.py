"""
Seed the healthcare_db MongoDB database from the sample data in data/db/.

The repository ships with realistic sample data (patients, doctors,
appointments, rooms, news, operations...) as plain JSON files, but nothing
in the project ever loaded them into MongoDB - a fresh clone of this repo
had an empty database and nothing on the site actually worked.

Usage:
    python seed_db.py                 # seed using MONGO_URI from the
                                       # environment (see .env.example)
    python seed_db.py --drop          # drop each collection first,
                                       # for a clean re-seed
"""
import argparse
import json
import os
from pathlib import Path

from bson import json_util
from pymongo import MongoClient

DATA_DIR = Path(__file__).resolve().parent / "data" / "db"

# admin.json is an older, superseded export: its three accounts already
# exist in users.json (with real password hashes - admin.json's are
# placeholder strings, not valid hashes), and no route in the app reads
# from an "admin" collection. It's left out of seeding on purpose.
COLLECTIONS = [
    "users",
    "patients",
    "doctors",
    "departments",
    "appointments",
    "operations",
    "rooms",
    "news",
]


def seed(mongo_uri: str, db_name: str, drop: bool = False) -> None:
    client = MongoClient(mongo_uri)
    db = client[db_name]

    for name in COLLECTIONS:
        path = DATA_DIR / f"{name}.json"
        if not path.exists():
            print(f"  skip {name}: no {path.name} file found")
            continue

        with open(path, encoding="utf-8") as f:
            docs = json_util.loads(f.read())

        if drop:
            db[name].drop()

        if not docs:
            print(f"  {name}: 0 documents (file was empty)")
            continue

        if db[name].count_documents({}) > 0 and not drop:
            print(f"  skip {name}: already has documents (use --drop to replace)")
            continue

        db[name].insert_many(docs)
        print(f"  {name}: inserted {len(docs)} documents")

    print(f"\nDone seeding '{db_name}' at {mongo_uri}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--drop", action="store_true",
                         help="drop each collection before inserting")
    args = parser.parse_args()

    mongo_uri = os.environ.get("MONGO_URI", "mongodb://localhost:27017/")
    db_name = os.environ.get("MONGO_DB_NAME", "healthcare_db")

    print(f"Seeding {db_name} from {DATA_DIR} ...")
    seed(mongo_uri, db_name, drop=args.drop)
