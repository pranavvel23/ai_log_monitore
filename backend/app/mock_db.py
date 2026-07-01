import os
import json
import uuid
from datetime import datetime

class MockCursor:
    def __init__(self, items):
        self.items = items

    def sort(self, key, direction=-1):
        reverse = (direction == -1)
        
        def get_sort_val(x):
            return x.get(key, "")
            
        try:
            self.items.sort(key=get_sort_val, reverse=reverse)
        except Exception:
            self.items.sort(key=lambda x: str(x.get(key, "")), reverse=reverse)
        return self

    def limit(self, count):
        self.items = self.items[:count]
        return self

    def __iter__(self):
        return iter(self.items)

class MockCollection:
    def __init__(self, filename="local_logs.json"):
        # Place it in the backend folder
        backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.filename = os.path.join(backend_dir, filename)
        self._load()

    def _load(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, "r") as f:
                    self.data = json.load(f)
            except Exception:
                self.data = []
        else:
            self.data = []

    def _save(self):
        try:
            serializable_data = []
            for item in self.data:
                clean_item = {}
                for k, v in item.items():
                    if isinstance(v, datetime):
                        clean_item[k] = v.isoformat()
                    else:
                        clean_item[k] = v
                serializable_data.append(clean_item)
            with open(self.filename, "w") as f:
                json.dump(serializable_data, f, indent=2)
        except Exception as e:
            print(f"Failed to save mock DB: {e}")

    def insert_one(self, document):
        self._load()
        doc = document.copy()
        if "_id" not in doc:
            doc["_id"] = str(uuid.uuid4())
        
        self.data.append(doc)
        self._save()
        
        # Pymongo insert_one mutates the input doc to include "_id"
        document["_id"] = doc["_id"]
        
        class InsertResult:
            def __init__(self, inserted_id):
                self.inserted_id = inserted_id
        return InsertResult(doc["_id"])

    def find(self, filter_dict=None):
        self._load()
        if filter_dict:
            filtered = []
            for item in self.data:
                match = True
                for k, v in filter_dict.items():
                    if item.get(k) != v:
                        match = False
                        break
                if match:
                    filtered.append(item.copy())
            return MockCursor(filtered)
        else:
            return MockCursor([item.copy() for item in self.data])
