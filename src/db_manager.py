import sqlite3
import pandas as pd
import json
from datetime import datetime
import os
from typing import List, Dict, Optional

class DBManager:
    """
    Manages SQLite database operations for extracted documents.
    """
    def __init__(self, db_path="extracted_data.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Initializes the database table if it doesn't exist."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    filename TEXT,
                    extracted_data TEXT,
                    created_at TIMESTAMP
                )
            ''')
            conn.commit()

    def save_record(self, filename: str, data: dict):
        """Saves a new extraction record."""
        # Ensure timestamp exists
        if "created_at" not in data:
            data["created_at"] = datetime.now().isoformat()
            
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO records (filename, extracted_data, created_at)
                VALUES (?, ?, ?)
            ''', (filename, json.dumps(data), datetime.now()))
            conn.commit()

    def get_all_records(self) -> List[Dict]:
        """Retrieves all records, ordered by newest first."""
        records = []
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT id, filename, extracted_data, created_at FROM records ORDER BY created_at DESC")
                rows = cursor.fetchall()
                
                for row in rows:
                    record_id, filename, data_str, created_at = row
                    try:
                        data = json.loads(data_str)
                        # Flatten for table view
                        data['id'] = record_id
                        data['filename'] = filename
                        data['created_at'] = created_at
                        records.append(data)
                    except json.JSONDecodeError:
                        continue
        except Exception as e:
            print(f"Error fetching records: {e}")
            
        return records

    def export_to_excel(self, output_path="extracted_data.xlsx") -> Optional[str]:
        """Exports all records to an Excel file."""
        records = self.get_all_records()
        if not records:
            return None
        
        try:
            df = pd.DataFrame(records)
            # Reorder columns to put metadata first
            cols = ['id', 'filename', 'created_at'] + [c for c in df.columns if c not in ['id', 'filename', 'created_at']]
            df = df[cols]
            df.to_excel(output_path, index=False)
            return output_path
        except Exception as e:
            print(f"Export failed: {e}")
            return None

    def export_to_csv(self, output_path="extracted_data.csv") -> Optional[str]:
        """Exports all records to a CSV file."""
        records = self.get_all_records()
        if not records:
            return None
        
        try:
            df = pd.DataFrame(records)
            # Reorder columns to put metadata first
            cols = ['id', 'filename', 'created_at'] + [c for c in df.columns if c not in ['id', 'filename', 'created_at']]
            df = df[cols]
            df.to_csv(output_path, index=False)
            return output_path
        except Exception as e:
            print(f"Export failed: {e}")
            return None
