import os
import json
import pandas as pd
from datetime import datetime
from typing import List, Dict, Optional

class FileManager:
    """
    Manages file-based storage operations for extracted documents.
    """
    def __init__(self, storage_dir="saved_records"):
        self.storage_dir = storage_dir
        self._ensure_dir()

    def _ensure_dir(self):
        """Creates the storage directory if it doesn't exist."""
        if not os.path.exists(self.storage_dir):
            os.makedirs(self.storage_dir)

    def _get_file_path(self, filename: str) -> str:
        """Returns the full path for a given filename."""
        if not filename.endswith(".json"):
            filename += ".json"
        return os.path.join(self.storage_dir, filename)

    def save_record(self, filename: str, data: dict) -> str:
        """Saves data to a JSON file."""
        # Clean filename to be safe
        safe_filename = "".join([c for c in filename if c.isalpha() or c.isdigit() or c in (' ', '-', '_')]).rstrip()
        file_path = self._get_file_path(safe_filename)
        
        # Add metadata if not present
        if "created_at" not in data:
            data["created_at"] = datetime.now().isoformat()
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
            
        return safe_filename

    def list_records(self) -> List[Dict]:
        """Lists all saved JSON records with metadata."""
        records = []
        if not os.path.exists(self.storage_dir):
            return records

        for filename in os.listdir(self.storage_dir):
            if filename.endswith(".json"):
                file_path = os.path.join(self.storage_dir, filename)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        
                    # Basic metadata for list view
                    created_at = data.get("created_at", os.path.getctime(file_path))
                    records.append({
                        "filename": filename,
                        "created_at": created_at,
                        "path": file_path
                    })
                except Exception as e:
                    print(f"Error reading {filename}: {e}")
        
        # Sort by newest first
        records.sort(key=lambda x: str(x['created_at']), reverse=True)
        return records

    def read_record(self, filename: str) -> Optional[Dict]:
        """Reads the content of a specific record."""
        file_path = self._get_file_path(filename)
        if os.path.exists(file_path):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error reading record: {e}")
                return None
        return None

    def rename_record(self, old_filename: str, new_filename: str) -> bool:
        """Renames a record file."""
        # Ensure extensions are correct for internal handling
        old_path = self._get_file_path(old_filename)
        
        # Sanitize new filename
        clean_new_name = "".join([c for c in new_filename if c.isalpha() or c.isdigit() or c in (' ', '-', '_')]).rstrip()
        if not clean_new_name:
            return False
            
        new_path = self._get_file_path(clean_new_name)

        if os.path.exists(old_path) and not os.path.exists(new_path):
            os.rename(old_path, new_path)
            return True
        return False

    def delete_record(self, filename: str) -> bool:
        """Deletes a record file."""
        file_path = self._get_file_path(filename)
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
        return False

    def export_to_excel(self, data: dict, output_filename: str) -> Optional[str]:
        """Exports a single record to Excel."""
        try:
            # Flatten dictionary if needed for basic key-value pairs
            # For complex nested structures, this might need refinement, but fine for now
            df = pd.DataFrame([data])
            output_path = f"{output_filename}.xlsx"
            df.to_excel(output_path, index=False)
            return output_path
        except Exception as e:
            print(f"Export failed: {e}")
            return None
