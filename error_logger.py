# meddata/error_logger.py
import threading
import requests  # used if you choose to fetch GUIDs from the external API
from typing import Optional

UUID_API = "https://www.uuidtools.com/api/generate/v1"  # provided in the brief

class ErrorLoggerSingleton:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls, storage):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._storage = storage
            return cls._instance

    def log(self, src_path, errors, use_external_guid: bool = False) -> str:
        """
        Log errors and return GUID (if used) or local placeholder.
        """
        guid = None
        if use_external_guid:
            try:
                r = requests.get(UUID_API, timeout=5)
                if r.status_code == 200:
                    # API returns json array like ["uuid-string"]
                    arr = r.json()
                    if isinstance(arr, list) and arr:
                        guid = arr[0]
            except Exception:
                guid = None
        # fallback: use md5 as unique id or store None
        log_path = self._storage.log_error(src_path, errors, guid)
        return guid or "LOCAL-" + (src_path.name)
