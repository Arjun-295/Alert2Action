"""
ACOD — Firebase Client
=======================
Initializes the Firebase Admin SDK and provides a Firestore client.
"""

import firebase_admin
from firebase_admin import credentials, firestore
import os

from config.settings import FIREBASE_CREDENTIALS_PATH
from utils.logger import get_logger

log = get_logger(__name__)

_db = None

def get_firestore_client():
    """
    Returns a singleton Firestore client.
    Initializes the SDK if it hasn't been already.
    """
    global _db
    if _db is not None:
        return _db

    if not os.path.exists(FIREBASE_CREDENTIALS_PATH):
        log.warning(f"Firebase credentials not found at {FIREBASE_CREDENTIALS_PATH}. Firestore operations will fail.")
        return None

    try:
        cred = credentials.Certificate(FIREBASE_CREDENTIALS_PATH)
        firebase_admin.initialize_app(cred)
        _db = firestore.client()
        log.info("[FIREBASE] Firestore client initialized successfully.")
        return _db
    except Exception as e:
        log.error(f"[FIREBASE] Failed to initialize Firestore: {e}")
        return None
