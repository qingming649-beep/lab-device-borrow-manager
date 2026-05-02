# -*- coding: utf-8 -*-
"""
图形界面包
包含主窗口和所有界面组件
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date, datetime
from typing import List, Optional

from models.borrow_record import BorrowRecord
from services.borrow_service import BorrowService
from utils.excel_exporter import ExcelExporter


class MainWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("实验室设备借用登记系统")
        self.root.geometry("1200x700")
        self.root.minsize(1000, 600)

        self.service = BorrowService()
        self.current_records: List[BorrowRecord] = []
        self.selected_id: Optional[str] = None

        self._setup_ui()
        self._refresh_records()

    def _setup_ui(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        title_label = ttk.Label(
            main_frame,
            text="实验室设备借用登记系统",
            font=("微软雅黑", 18, "bold")
        )
        title_label.pack(pady=(0, 10))

        search_frame = ttk.LabelFrame(main_frame, text="搜索条件", padding="10")
        search_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(search_frame, text="设备名称:").grid(row=0, column=0, padx=5, pady=5)
        self.search_device = ttk.Entry(search_frame, width=15)
        self.search_device.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(search_frame, text="借用人:").grid(row=0, column=2, padx=5, pady=5)
        self.search_borrower = ttk.Entry(search_frame, width=15)
        self.search_borrower.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(search_frame, text="状态:").grid(row=0, column=4, padx=5, pady=5)
        self.search_status = ttk.Combobox(search_frame, values=["", "借用中", "已归还", "逾期未还"], width=12)
        self.search_status.grid(row=0, column=5, padx=5, pady=5)
        self.search_status.set("")

        ttk.Button(search_frame, text="搜索", command=self._search_records).grid(row=0, column=6, padx=10, pady=5)
        ttk.Button(search_frame, text="显示全部", command=self._refresh_records).grid(row=0, column=7, padx=5, pady=5)
        ttk.Button(search_frame, text="查看逾期", command=self._show_overdue).grid(row=0, column=8, padx=5, pady=5)

        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Button(button_frame, text="新增借用记录", command=self._add_record, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="编辑记录", command=self._edit_record, width=12).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="标记已归还", command=self._mark_returned, width=12).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="删除记录", command=self._delete_record, width=12).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="导出Excel", command=self._export_excel, width=12).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="导入示例数据", command=self._import_sample_data, width=12).pack(side=tk.LEFT, padx=5)

        columns = (
            "序号", "借用人", "学号", "班级", "设备名称",
            "设备编号", "借用日期", "预计归还日期", "实际归还日期",
            "状态", "备注"
        )
        self.tree = ttk.Treeview(main_frame, columns=columns, show="headings", height=20)

        column_widths = [40, 70, 100, 100, 100, 90, 90, 100, 100, 80, 150]
        for col, width in zip(columns, column_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor=tk.CENTER)

        scrollbar_y = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar_x = ttk.Scrollbar(main_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.bind("<Double-1>", lambda e: self._edit_record())

        status_frame = ttk.Frame(self.root, relief=tk.SUNKEN, borderwidth=1)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)

        self.status_label = ttk.Label(status_frame, text="就绪 | 共 0 条记录", anchor=tk.W)
        self.status_label.pack(fill=tk.X, padx=10, pady=2)

    def _refresh_records(self):
        self.search_device.delete(0, tk.END)
        self.search_borrower.delete(0, tk.END)
        self.search_status.set("")
        self.current_records = self.service.get_all_records()
        self._update_treeview()
        self._update_status()

    def _search_records(self):
        device_name = self.search_device.get().strip()
        borrower_name = self.search_borrower.get().strip()
        status = self.search_status.get().strip()

        self.current_records = self.service.search_records(
            device_name=device_name,
            borrower_name=borrower_name,
            status=status
        )
        self._update_treeview()
        self._update_status()

    def _show_overdue(self):
        self.current_records = self.service.get_overdue_records()
        self._update_treeview()
        self._update_status(f"逾期记录共 {len(self.current_records)} 条")

    def _update_treeview(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        for idx, record in enumerate(self.current_records, 1):
            values = (
                idx,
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
            )

            item_id = self.tree.insert("", tk.END, values=values, iid=record.id)

            if record.status == "逾期未还":
                self.tree.tag_configure("overdue", background="#FFC7CE")
                self.tree.item(item_id, tags=("overdue",))
            elif record.status == "已归还":
                self.tree.tag_configure("returned", background="#E2EFDA")
                self.tree.item(item_id, tags=("returned",))

    def _update_status(self, extra: str = ""):
        count = len(self.current_records)
        overdue = len([r for r in self.current_records if r.status == "逾期未还"])
        status_text = f"就绪 | 共 {count} 条记录"
        if overdue > 0:
            status_text += f" | 逾期 {overdue} 条"
        if extra:
            status_text = f"{extra} | {status_text}"
        self.status_label.config(text=status_text)

    def _on_select(self, event):
        selection = self.tree.selection()
        if selection:
            self.selected_id = selection[0]
        else:
            self.selected_id = None

    def _get_selected_record(self) -> Optional[BorrowRecord]:
        if not self.selected_id:
            messagebox.showwarning("提示", "请先选择一条记录")
            return None

        for record in self.current_records:
            if record.id == self.selected_id:
                return record
        return None

    def _add_record(self):
        self._open_record_dialog("新增借用记录")

    def _edit_record(self):
        record = self._get_selected_record()
        if record:
            self._open_record_dialog("编辑借用记录", record)

    def _open_record_dialog(self, title: str, record: Optional[BorrowRecord] = None):
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.geometry("450x550")
        dialog.transient(self.root)
        dialog.grab_set()

        frame = ttk.Frame(dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)

        entries = {}

        fields = [
            ("借用人姓名 *", "borrower_name"),
            ("学号 *", "student_id"),
            ("班级", "class_name"),
            ("设备名称 *", "device_name"),
            ("设备编号 *", "device_id"),
            ("借用日期 (YYYY-MM-DD)", "borrow_date"),
            ("预计归还日期 (YYYY-MM-DD)", "expected_return_date"),
            ("实际归还日期 (YYYY-MM-DD)", "actual_return_date"),
            ("状态", "status"),
            ("备注", "notes"),
        ]

        for i, (label, key) in enumerate(fields):
            ttk.Label(frame, text=label).grid(row=i, column=0, sticky=tk.W, pady=5)

            if key == "status":
                entry = ttk.Combobox(frame, values=self.service.STATUS_OPTIONS, width=30)
                entry.grid(row=i, column=1, sticky=tk.EW, pady=5)
                if record:
                    entry.set(record.status)
                else:
                    entry.set("借用中")
            else:
                entry = ttk.Entry(frame, width=32)
                entry.grid(row=i, column=1, sticky=tk.EW, pady=5)

                if record:
                    if key in ["borrow_date", "expected_return_date", "actual_return_date"]:
                        date_val = getattr(record, key)
                        if date_val:
                            entry.insert(0, date_val.strftime("%Y-%m-%d"))
                    else:
                        entry.insert(0, getattr(record, key, ""))
                elif key == "borrow_date":
                    entry.insert(0, date.today().strftime("%Y-%m-%d"))

            entries[key] = entry

        def save():
            data = {}
            for key, widget in entries.items():
                if key == "status":
                    data[key] = widget.get()
                else:
                    data[key] = widget.get().strip()

            if not data["borrower_name"]:
                messagebox.showerror("错误", "请输入借用人姓名")
                return
            if not data["student_id"]:
                messagebox.showerror("错误", "请输入学号")
                return
            if not data["device_name"]:
                messagebox.showerror("错误", "请输入设备名称")
                return
            if not data["device_id"]:
                messagebox.showerror("错误", "请输入设备编号")
                return

            try:
                def parse_date_str(date_str: str) -> Optional[date]:
                    if not date_str:
                        return None
                    return datetime.strptime(date_str, "%Y-%m-%d").date()

                borrow_date = parse_date_str(data["borrow_date"])
                expected_return_date = parse_date_str(data["expected_return_date"])
                actual_return_date = parse_date_str(data["actual_return_date"])

                if borrow_date is None:
                    messagebox.showerror("错误", "借用日期格式错误，请使用 YYYY-MM-DD")
                    return

                if expected_return_date is not None:
                    if expected_return_date < borrow_date:
                        messagebox.showerror("错误", "预计归还日期不能早于借用日期")
                        return

            except ValueError:
                messagebox.showerror("错误", "日期格式错误，请使用 YYYY-MM-DD")
                return

            if record:
                updated_record = BorrowRecord(
                    id=record.id,
                    borrower_name=data["borrower_name"],
                    student_id=data["student_id"],
                    class_name=data["class_name"],
                    device_name=data["device_name"],
                    device_id=data["device_id"],
                    borrow_date=borrow_date,
                    expected_return_date=expected_return_date,
                    actual_return_date=actual_return_date,
                    status=data["status"],
                    notes=data["notes"],
                )
                if self.service.update_record(updated_record):
                    messagebox.showinfo("成功", "记录更新成功")
                    dialog.destroy()
                    self._refresh_records()
                else:
                    messagebox.showerror("错误", "更新失败")
            else:
                new_record = BorrowRecord(
                    borrower_name=data["borrower_name"],
                    student_id=data["student_id"],
                    class_name=data["class_name"],
                    device_name=data["device_name"],
                    device_id=data["device_id"],
                    borrow_date=borrow_date,
                    expected_return_date=expected_return_date,
                    actual_return_date=actual_return_date,
                    status=data["status"],
                    notes=data["notes"],
                )
                if self.service.add_record(new_record):
                    messagebox.showinfo("成功", "新增记录成功")
                    dialog.destroy()
                    self._refresh_records()
                else:
                    messagebox.showerror("错误", "新增失败")

        button_frame = ttk.Frame(frame)
        button_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)

        ttk.Button(button_frame, text="保存", command=save, width=12).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="取消", command=dialog.destroy, width=12).pack(side=tk.LEFT, padx=10)

    def _mark_returned(self):
        record = self._get_selected_record()
        if not record:
            return

        if record.status == "已归还":
            messagebox.showinfo("提示", "该记录已标记为已归还")
            return

        if messagebox.askyesno("确认", f"确认将设备 '{record.device_name}' 标记为已归还？"):
            if self.service.mark_returned(record.id):
                messagebox.showinfo("成功", "已标记为已归还")
                self._refresh_records()
            else:
                messagebox.showerror("错误", "操作失败")

    def _delete_record(self):
        record = self._get_selected_record()
        if not record:
            return

        if messagebox.askyesno("确认删除", f"确定要删除这条记录吗？\n\n"
                                             f"借用人: {record.borrower_name}\n"
                                             f"设备: {record.device_name}\n\n"
                                             f"此操作不可恢复！"):
            if self.service.delete_record(record.id):
                messagebox.showinfo("成功", "记录已删除")
                self.selected_id = None
                self._refresh_records()
            else:
                messagebox.showerror("错误", "删除失败")

    def _export_excel(self):
        if not self.current_records:
            messagebox.showwarning("提示", "当前没有可导出的记录")
            return

        file_path = filedialog.asksaveasfilename(
            title="导出 Excel",
            defaultextension=".xlsx",
            filetypes=[("Excel 文件", "*.xlsx"), ("所有文件", "*.*")],
            initialfile=f"设备借用记录_{date.today().strftime('%Y%m%d')}.xlsx"
        )

        if not file_path:
            return

        try:
            exporter = ExcelExporter()
            if exporter.export_to_excel(self.current_records, file_path):
                messagebox.showinfo("成功", f"导出成功！\n文件已保存至:\n{file_path}")
            else:
                messagebox.showerror("错误", "导出失败")
        except ImportError:
            messagebox.showerror("错误", "请先安装 openpyxl 库:\npip install openpyxl")
        except Exception as e:
            messagebox.showerror("错误", f"导出出错: {str(e)}")

    def _import_sample_data(self):
        import json
        import os

        sample_path = os.path.join(os.path.dirname(__file__), "..", "data", "sample_data.json")
        sample_path = os.path.abspath(sample_path)

        if not os.path.exists(sample_path):
            messagebox.showwarning("提示", "未找到示例数据文件")
            return

        try:
            with open(sample_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            records = []
            for item in data.get("records", []):
                records.append(BorrowRecord.from_dict(item))

            if messagebox.askyesno("确认", f"将导入 {len(records)} 条示例数据，是否继续？"):
                count = self.service.import_initial_data(records)
                messagebox.showinfo("成功", f"成功导入 {count} 条记录")
                self._refresh_records()
        except Exception as e:
            messagebox.showerror("错误", f"导入失败: {str(e)}")

    def _format_date(self, d: Optional[date]) -> str:
        if d is None:
            return ""
        return d.strftime("%Y-%m-%d")

    def run(self):
        self.root.mainloop()
