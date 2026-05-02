# -*- coding: utf-8 -*-
"""
业务逻辑包
处理设备借用的核心业务逻辑
"""

from datetime import date
from typing import List, Optional
from models.borrow_record import BorrowRecord
from storage.data_store import JsonStorage


class BorrowService:
    STATUS_OPTIONS = ["借用中", "已归还", "逾期未还"]

    def __init__(self, storage: Optional[JsonStorage] = None):
        self.storage = storage or JsonStorage()

    def get_all_records(self) -> List[BorrowRecord]:
        records = self.storage.load_all()
        for record in records:
            self._check_and_update_overdue_status(record)
        return records

    def get_record_by_id(self, record_id: str) -> Optional[BorrowRecord]:
        record = self.storage.get_by_id(record_id)
        if record:
            self._check_and_update_overdue_status(record)
        return record

    def add_record(self, record: BorrowRecord) -> bool:
        if not self._validate_record(record):
            return False
        self._check_and_update_overdue_status(record)
        return self.storage.add(record)

    def update_record(self, record: BorrowRecord) -> bool:
        if not self._validate_record(record):
            return False
        self._check_and_update_overdue_status(record)
        return self.storage.update(record)

    def delete_record(self, record_id: str) -> bool:
        return self.storage.delete(record_id)

    def mark_returned(self, record_id: str, return_date: Optional[date] = None) -> bool:
        record = self.storage.get_by_id(record_id)
        if not record:
            return False
        record.actual_return_date = return_date or date.today()
        record.status = "已归还"
        return self.storage.update(record)

    def search_records(
        self,
        device_name: str = "",
        borrower_name: str = "",
        status: str = "",
    ) -> List[BorrowRecord]:
        records = self.get_all_records()
        results = []

        for record in records:
            match = True

            if device_name and device_name.lower() not in record.device_name.lower():
                match = False
            if borrower_name and borrower_name.lower() not in record.borrower_name.lower():
                match = False
            if status and status != record.status:
                match = False

            if match:
                results.append(record)

        return results

    def get_overdue_records(self) -> List[BorrowRecord]:
        records = self.get_all_records()
        overdue_records = [r for r in records if r.is_overdue()]
        return overdue_records

    def _check_and_update_overdue_status(self, record: BorrowRecord):
        if record.status == "已归还":
            return
        if record.is_overdue():
            if record.status != "逾期未还":
                record.status = "逾期未还"
                self.storage.update(record)

    def _validate_record(self, record: BorrowRecord) -> bool:
        if not record.borrower_name.strip():
            return False
        if not record.student_id.strip():
            return False
        if not record.device_name.strip():
            return False
        if not record.device_id.strip():
            return False

        if record.expected_return_date is not None:
            if record.expected_return_date < record.borrow_date:
                return False

        return True

    def get_validation_error(self, record: BorrowRecord) -> Optional[str]:
        if not record.borrower_name.strip():
            return "借用人姓名不能为空"
        if not record.student_id.strip():
            return "学号不能为空"
        if not record.device_name.strip():
            return "设备名称不能为空"
        if not record.device_id.strip():
            return "设备编号不能为空"

        if record.expected_return_date is not None:
            if record.expected_return_date < record.borrow_date:
                return "预计归还日期不能早于借用日期"

        return None

    def import_initial_data(self, records: List[BorrowRecord]) -> int:
        count = 0
        for record in records:
            if self.add_record(record):
                count += 1
        return count
