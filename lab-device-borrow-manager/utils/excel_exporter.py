# -*- coding: utf-8 -*-
"""
工具包
包含 Excel 导出等辅助功能
"""

from datetime import date
from typing import List, Optional

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

from models.borrow_record import BorrowRecord


class ExcelExporter:
    def __init__(self):
        if not HAS_OPENPYXL:
            raise ImportError("openpyxl 库未安装，请运行 pip install openpyxl")

    def export_to_excel(
        self,
        records: List[BorrowRecord],
        file_path: str,
        title: str = "实验室设备借用记录汇总",
    ) -> bool:
        try:
            wb = Workbook()
            ws = wb.active
            ws.title = "借用记录"

            header_font = Font(bold=True, size=11)
            header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            header_font_white = Font(bold=True, size=11, color="FFFFFF")
            center_alignment = Alignment(horizontal="center", vertical="center")
            thin_border = Border(
                left=Side(style="thin"),
                right=Side(style="thin"),
                top=Side(style="thin"),
                bottom=Side(style="thin"),
            )

            ws.merge_cells("A1:K1")
            title_cell = ws["A1"]
            title_cell.value = title
            title_cell.font = Font(bold=True, size=14)
            title_cell.alignment = center_alignment
            ws.row_dimensions[1].height = 30

            headers = [
                "序号", "借用人", "学号", "班级", "设备名称",
                "设备编号", "借用日期", "预计归还日期", "实际归还日期",
                "状态", "备注"
            ]

            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=2, column=col, value=header)
                cell.font = header_font_white
                cell.alignment = center_alignment
                cell.fill = header_fill
                cell.border = thin_border

            ws.row_dimensions[2].height = 25

            column_widths = [6, 10, 14, 12, 15, 12, 12, 14, 14, 10, 20]
            for i, width in enumerate(column_widths, 1):
                col_letter = chr(64 + i) if i <= 26 else chr(64 + (i - 1) // 26) + chr(64 + (i - 1) % 26 + 1)
                ws.column_dimensions[col_letter].width = width

            overdue_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
            returned_fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
            borrowing_fill = PatternFill(start_color="DEEAF6", end_color="DEEAF6", fill_type="solid")

            for row_idx, record in enumerate(records, 3):
                row_data = [
                    row_idx - 2,
                    record.borrower_name,
                    record.student_id,
                    record.class_name,
                    record.device_name,
                    record.device_id,
                    self._format_date(record.borrow_date),
                    self._format_date(record.expected_return_date),
                    self._format_date(record.actual_return_date),
                    record.status,
                    record.notes,
                ]

                fill = borrowing_fill
                if record.status == "已归还":
                    fill = returned_fill
                elif record.status == "逾期未还" or record.is_overdue():
                    fill = overdue_fill

                for col_idx, value in enumerate(row_data, 1):
                    cell = ws.cell(row=row_idx, column=col_idx, value=value)
                    cell.alignment = center_alignment
                    cell.border = thin_border
                    cell.fill = fill

            if records:
                ws.merge_cells(f"A{len(records) + 4}:C{len(records) + 4}")
                summary_cell = ws.cell(row=len(records) + 4, column=1, value=f"导出时间：{date.today().strftime('%Y-%m-%d')}")
                summary_cell.alignment = Alignment(horizontal="left")
                summary_cell.font = Font(italic=True)

            wb.save(file_path)
            return True

        except Exception as e:
            print(f"导出 Excel 失败: {e}")
            return False

    def _format_date(self, d: Optional[date]) -> str:
        if d is None:
            return ""
        return d.strftime("%Y-%m-%d")
