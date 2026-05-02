# -*- coding: utf-8 -*-
"""
存储包
负责数据的本地存储和读取
"""

import json
import os
from typing import List, Optional
from models.borrow_record import BorrowRecord


class JsonStorage:
    def __init__(self, file_path: str = "data/borrow_records.json"):
        self.file_path = file_path
        self._ensure_data_directory()
        self._ensure_file_exists()

    def _ensure_data_directory(self):
        data_dir = os.path.dirname(self.file_path)
        if data_dir and not os.path.exists(data_dir):
            os.makedirs(data_dir)

    def _ensure_file_exists(self):
        if not os.path.exists(self.file_path):
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump([], f, ensure_ascii=False, indent=2)

    def load_all(self) -> List[BorrowRecord]:
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return [BorrowRecord.from_dict(item) for item in data]
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def save_all(self, records: List[BorrowRecord]):
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(
                [record.to_dict() for record in records],
                f,
                ensure_ascii=False,
                indent=2,
            )

    def get_by_id(self, record_id: str) -> Optional[BorrowRecord]:
        records = self.load_all()
        for record in records:
            if record.id == record_id:
                return record
        return None

    def add(self, record: BorrowRecord) -> bool:
        records = self.load_all()
        records.append(record)
        self.save_all(records)
        return True

    def update(self, record: BorrowRecord) -> bool:
        records = self.load_all()
        for i, r in enumerate(records):
            if r.id == record.id:
                records[i] = record
                self.save_all(records)
                return True
        return False

    def delete(self, record_id: str) -> bool:
        records = self.load_all()
        new_records = [r for r in records if r.id != record_id]
        if len(new_records) < len(records):
            self.save_all(new_records)
            return True
        return False
