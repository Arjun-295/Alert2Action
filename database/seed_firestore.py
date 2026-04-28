"""
ACOD — Firestore Seed Script
=============================
Migrates the "Spatial Registry" data to Google Firebase Firestore.
"""

from database.seed import SEED_DATA
from database.firebase_client import get_firestore_client
from utils.logger import get_logger

log = get_logger(__name__)

def seed_firestore():
    """Flatten and upload seed data to Firestore."""
    db = get_firestore_client()
    if db is None:
        log.error("Aborting Firestore seed: No client initialized.")
        return

    log.info("[SEED] Starting Firestore migration ...")

    count = 0
    for entry in SEED_DATA:
        loc_data = entry["location"]
        for dev_data in entry["devices"]:
            doc_id = dev_data["device_id"]
            
            # Flatten the structure for NoSQL simplicity
            # This contains both device details and its unified location context.
            record = {
                "device_id":   dev_data["device_id"],
                "device_type": dev_data["device_type"],
                "description": dev_data.get("description", ""),
                "site":        loc_data["site"],
                "structure":   loc_data["structure"],
                "wing":        loc_data.get("wing"),
                "floor":       loc_data["floor"],
                "room":        loc_data["room"],
            }

            try:
                db.collection("spatial_registry").document(doc_id).set(record)
                log.info(f"  [OK] Migrated {doc_id}  →  spatial_registry")
                count += 1
            except Exception as e:
                log.error(f"  [ERR] Failed to migrate {doc_id}: {e}")

    log.info(f"[SEED] Firestore migration complete. Total documents: {count}")

if __name__ == "__main__":
    seed_firestore()
