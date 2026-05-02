# -*- coding: utf-8 -*-
"""
模型包
包含设备借用记录的数据模型定义
"""

from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Optional
import uuid


@dataclass
class BorrowRecord:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    borrower_name: str = ""
    student_id: str = ""
    class_name: str = ""
    device_name: str = ""
    device_id: str = ""
    borrow_date: date = field(default_factory=date.today)
    expected_return_date: Optional[date] = None
    actual_return_date: Optional[date] = None
    status: str = "借用中"
    notes: str = ""

    def is_overdue(self) -> bool:
        if self.status == "已归还":
            return False
        if self.expected_return_date is None:
            return False
        return date.today() > self.expected_return_date

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "borrower_name": self.borrower_name,
            "student_id": self.student_id,
            "class_name": self.class_name,
            "device_name": self.device_name,
            "device_id": self.device_id,
            "borrow_date": self.borrow_date.isoformat() if self.borrow_date else None,
            "expected_return_date": self.expected_return_date.isoformat() if self.expected_return_date else None,
            "actual_return_date": self.actual_return_date.isoformat() if self.actual_return_date else None,
            "status": self.status,
            "notes": self.notes,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "BorrowRecord":
        def parse_date(date_str: Optional[str]) -> Optional[date]:
            if not date_str:
                return None
            try:
                return date.fromisoformat(date_str)
            except ValueError:
                try:
                    return datetime.strptime(date_str, "%Y-%m-%d").date()
                except ValueError:
                    return None

        return cls(
            id=data.get("id", str(uuid.uuid4())),
            borrower_name=data.get("borrower_name", ""),
            student_id=data.get("student_id", ""),
            class_name=data.get("class_name", ""),
            device_name=data.get("device_name", ""),
            device_id=data.get("device_id", ""),
            borrow_date=parse_date(data.get("borrow_date")) or date.today(),
            expected_return_date=parse_date(data.get("expected_return_date")),
            actual_return_date=parse_date(data.get("actual_return_date")),
            status=data.get("status", "借用中"),
            notes=data.get("notes", ""),
        )
