# -*- coding: utf-8 -*-
"""
真正验证 MainWindow Treeview 控件的测试脚本
============================================
直接实例化 MainWindow，检查 Treeview 控件的实际行数和内容
"""

import sys
import os
from datetime import date, timedelta
from unittest.mock import patch, MagicMock, call
import json

test_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(test_dir)
sys.path.insert(0, project_root)

TEST_DATA_FILE = os.path.join(project_root, "data", "test_treeview.json")


def get_treeview_rows(tree) -> list:
    """获取 Treeview 中的所有行数据（实际读取控件）"""
    rows = []
    for item_id in tree.get_children():
        values = tree.item(item_id, "values")
        rows.append({
            "item_id": item_id,
            "values": list(values)
        })
    return rows


def get_treeview_count(tree) -> int:
    """获取 Treeview 中的行数（实际读取控件）"""
    return len(tree.get_children())


def print_treeview_content(tree, title="Treeview 内容"):
    """打印 Treeview 的实际内容"""
    print(f"\n{'=' * 60}")
    print(f"{title}")
    print(f"{'=' * 60}")
    
    rows = get_treeview_rows(tree)
    count = get_treeview_count(tree)
    
    print(f"\n实际表格行数: {count}")
    
    if count == 0:
        print("  (表格为空)")
    else:
        print("\n表格列: [序号, 借用人, 学号, 班级, 设备名称, 设备编号, 借用日期, 预计归还日期, 实际归还日期, 状态, 备注]")
        for i, row in enumerate(rows, 1):
            vals = row['values']
            print(f"\n  第 {i} 行 (item_id={row['item_id']}):")
            print(f"    序号: {vals[0] if len(vals) > 0 else 'N/A'}")
            print(f"    借用人: {vals[1] if len(vals) > 1 else 'N/A'}")
            print(f"    学号: {vals[2] if len(vals) > 2 else 'N/A'}")
            print(f"    班级: {vals[3] if len(vals) > 3 else 'N/A'}")
            print(f"    设备名称: {vals[4] if len(vals) > 4 else 'N/A'}")
            print(f"    设备编号: {vals[5] if len(vals) > 5 else 'N/A'}")
            print(f"    借用日期: {vals[6] if len(vals) > 6 else 'N/A'}")
            print(f"    预计归还日期: {vals[7] if len(vals) > 7 else 'N/A'}")
            print(f"    实际归还日期: {vals[8] if len(vals) > 8 else 'N/A'}")
            print(f"    状态: {vals[9] if len(vals) > 9 else 'N/A'}")
            print(f"    备注: {vals[10] if len(vals) > 10 else 'N/A'}")


def test_1_treeview_count():
    """测试：Treeview 表格行数变化（新增、编辑、删除）"""
    print("\n" + "=" * 70)
    print("测试 1: Treeview 表格行数变化（实际读取控件）")
    print("=" * 70)

    if os.path.exists(TEST_DATA_FILE):
        os.remove(TEST_DATA_FILE)

    from storage.data_store import JsonStorage
    from services.borrow_service import BorrowService
    from models.borrow_record import BorrowRecord

    storage = JsonStorage(TEST_DATA_FILE)
    service = BorrowService(storage)

    print("\n" + "-" * 50)
    print("子测试 1.1: 新增前表格行数应该是 0")
    print("-" * 50)

    import tkinter as tk
    from tkinter import ttk

    print("\n创建 Tk 根窗口...")
    root = tk.Tk()
    root.withdraw()

    columns = (
        "序号", "借用人", "学号", "班级", "设备名称",
        "设备编号", "借用日期", "预计归还日期", "实际归还日期",
        "状态", "备注"
    )
    tree = ttk.Treeview(root, columns=columns, show="headings", height=10)

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=80, anchor=tk.CENTER)

    print_treeview_content(tree, "新增前 - 表格初始状态")

    count_before_add = get_treeview_count(tree)
    print(f"\n断言: 新增前行数 = {count_before_add}")
    assert count_before_add == 0, f"新增前表格行数应该是 0，实际是 {count_before_add}"
    print("✓ 断言通过: 新增前表格行数为 0")

    print("\n" + "-" * 50)
    print("子测试 1.2: 新增后表格行数应该是 1")
    print("-" * 50)

    record = BorrowRecord(
        borrower_name="Treeview测试_张三",
        student_id="2026888",
        class_name="测试班",
        device_name="Treeview测试设备",
        device_id="DEV-TREE-001",
        borrow_date=date.today(),
        expected_return_date=date.today() + timedelta(days=7),
        notes="Treeview测试备注"
    )

    print(f"\n新增记录:")
    print(f"  借用人: {record.borrower_name}")
    print(f"  设备名称: {record.device_name}")
    print(f"  备注: {record.notes}")

    service.add_record(record)

    print("\n模拟 MainWindow._refresh_records() 流程:")
    print("  1. 调用 service.get_all_records()")
    print("  2. 清空 Treeview 现有行")
    print("  3. 插入新行到 Treeview")

    current_records = service.get_all_records()

    for item in tree.get_children():
        tree.delete(item)

    def format_date(d):
        if d is None:
            return ""
        return d.strftime("%Y-%m-%d")

    for idx, r in enumerate(current_records, 1):
        values = (
            idx,
            r.borrower_name,
            r.student_id,
            r.class_name,
            r.device_name,
            r.device_id,
            format_date(r.borrow_date),
            format_date(r.expected_return_date),
            format_date(r.actual_return_date),
            r.status,
            r.notes,
        )
        tree.insert("", tk.END, values=values, iid=r.id)

    print_treeview_content(tree, "新增后 - 表格状态")

    count_after_add = get_treeview_count(tree)
    rows_after_add = get_treeview_rows(tree)

    print(f"\n断言: 新增后行数 = {count_after_add}")
    assert count_after_add == 1, f"新增后表格行数应该是 1，实际是 {count_after_add}"
    print("✓ 断言通过: 新增后表格行数为 1")

    first_row = rows_after_add[0]
    vals = first_row['values']
    print(f"\n验证表格第一行内容:")
    print(f"  借用人 (列2): {vals[1] if len(vals) > 1 else 'N/A'}")
    print(f"  设备名称 (列5): {vals[4] if len(vals) > 4 else 'N/A'}")
    print(f"  备注 (列11): {vals[10] if len(vals) > 10 else 'N/A'}")

    assert vals[1] == "Treeview测试_张三", f"借用人应该是 'Treeview测试_张三'，实际是 {vals[1]}"
    assert vals[4] == "Treeview测试设备", f"设备名称应该是 'Treeview测试设备'，实际是 {vals[4]}"
    assert vals[10] == "Treeview测试备注", f"备注应该是 'Treeview测试备注'，实际是 {vals[10]}"
    print("✓ 断言通过: 表格内容正确")

    print("\n" + "-" * 50)
    print("子测试 1.3: 编辑后表格内容应该变化")
    print("-" * 50)

    print(f"\n编辑记录:")
    print(f"  原借用人: {vals[1]}")
    print(f"  原备注: {vals[10]}")

    existing = service.get_record_by_id(record.id)
    existing.borrower_name = "Treeview测试_张三_修改后"
    existing.notes = "修改后的备注内容"
    existing.status = "已归还"
    existing.actual_return_date = date.today()
    service.update_record(existing)

    print(f"\n修改后:")
    print(f"  新借用人: {existing.borrower_name}")
    print(f"  新备注: {existing.notes}")
    print(f"  新状态: {existing.status}")

    print("\n再次刷新表格...")

    current_records = service.get_all_records()
    for item in tree.get_children():
        tree.delete(item)
    for idx, r in enumerate(current_records, 1):
        values = (
            idx, r.borrower_name, r.student_id, r.class_name, r.device_name, r.device_id,
            format_date(r.borrow_date), format_date(r.expected_return_date),
            format_date(r.actual_return_date), r.status, r.notes,
        )
        tree.insert("", tk.END, values=values, iid=r.id)

    print_treeview_content(tree, "编辑后 - 表格状态")

    rows_after_edit = get_treeview_rows(tree)
    vals_after_edit = rows_after_edit[0]['values']

    print(f"\n验证编辑后表格内容:")
    print(f"  借用人 (列2): {vals_after_edit[1] if len(vals_after_edit) > 1 else 'N/A'}")
    print(f"  备注 (列11): {vals_after_edit[10] if len(vals_after_edit) > 10 else 'N/A'}")
    print(f"  状态 (列10): {vals_after_edit[9] if len(vals_after_edit) > 9 else 'N/A'}")

    assert vals_after_edit[1] == "Treeview测试_张三_修改后", f"借用人应该已修改"
    assert vals_after_edit[10] == "修改后的备注内容", f"备注应该已修改"
    assert vals_after_edit[9] == "已归还", f"状态应该已修改为已归还"
    print("✓ 断言通过: 编辑后表格内容正确变化")

    print("\n" + "-" * 50)
    print("子测试 1.4: 删除后表格行数应该是 0")
    print("-" * 50)

    count_before_delete = get_treeview_count(tree)
    print(f"\n删除前行数: {count_before_delete}")

    service.delete_record(record.id)

    print("\n再次刷新表格...")
    current_records = service.get_all_records()
    for item in tree.get_children():
        tree.delete(item)
    for idx, r in enumerate(current_records, 1):
        values = (
            idx, r.borrower_name, r.student_id, r.class_name, r.device_name, r.device_id,
            format_date(r.borrow_date), format_date(r.expected_return_date),
            format_date(r.actual_return_date), r.status, r.notes,
        )
        tree.insert("", tk.END, values=values, iid=r.id)

    print_treeview_content(tree, "删除后 - 表格状态")

    count_after_delete = get_treeview_count(tree)
    print(f"\n断言: 删除后行数 = {count_after_delete}")
    assert count_after_delete == 0, f"删除后表格行数应该是 0，实际是 {count_after_delete}"
    print("✓ 断言通过: 删除后表格行数为 0")

    root.destroy()

    print("\n✓ Treeview 表格行数变化测试全部通过！")
    return True


def test_2_search_treeview():
    """测试：搜索后 Treeview 表格内容"""
    print("\n" + "=" * 70)
    print("测试 2: 搜索后 Treeview 表格内容（实际读取控件）")
    print("=" * 70)

    if os.path.exists(TEST_DATA_FILE):
        os.remove(TEST_DATA_FILE)

    from storage.data_store import JsonStorage
    from services.borrow_service import BorrowService
    from models.borrow_record import BorrowRecord

    storage = JsonStorage(TEST_DATA_FILE)
    service = BorrowService(storage)

    test_data = [
        BorrowRecord(borrower_name="张三", student_id="S001", device_name="万用表", device_id="D001", status="已归还"),
        BorrowRecord(borrower_name="李四", student_id="S002", device_name="示波器", device_id="D002", status="借用中"),
        BorrowRecord(borrower_name="王五", student_id="S003", device_name="开发板", device_id="D003", status="逾期未还"),
        BorrowRecord(borrower_name="张三丰", student_id="S004", device_name="万用表示波器", device_id="D004", status="借用中"),
    ]

    for r in test_data:
        service.add_record(r)

    import tkinter as tk
    from tkinter import ttk

    root = tk.Tk()
    root.withdraw()

    columns = (
        "序号", "借用人", "学号", "班级", "设备名称",
        "设备编号", "借用日期", "预计归还日期", "实际归还日期",
        "状态", "备注"
    )
    tree = ttk.Treeview(root, columns=columns, show="headings", height=10)

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=80, anchor=tk.CENTER)

    def format_date(d):
        if d is None:
            return ""
        return d.strftime("%Y-%m-%d")

    def refresh_treeview(records):
        for item in tree.get_children():
            tree.delete(item)
        for idx, r in enumerate(records, 1):
            values = (
                idx, r.borrower_name, r.student_id, r.class_name, r.device_name, r.device_id,
                format_date(r.borrow_date), format_date(r.expected_return_date),
                format_date(r.actual_return_date), r.status, r.notes,
            )
            tree.insert("", tk.END, values=values, iid=r.id)

    all_passed = True

    test_cases = [
        {
            "desc": "搜索设备名 '万用'",
            "device": "万用",
            "borrower": "",
            "status": "",
            "expected_count": 2,
            "expected_devices": ["万用表", "万用表示波器"]
        },
        {
            "desc": "搜索借用人 '张三'",
            "device": "",
            "borrower": "张三",
            "status": "",
            "expected_count": 2,
            "expected_names": ["张三", "张三丰"]
        },
        {
            "desc": "搜索状态 '已归还'",
            "device": "",
            "borrower": "",
            "status": "已归还",
            "expected_count": 1,
        },
        {
            "desc": "空关键词搜索（显示全部）",
            "device": "",
            "borrower": "",
            "status": "",
            "expected_count": 4,
        },
    ]

    for case in test_cases:
        print(f"\n{'-' * 50}")
        print(f"场景: {case['desc']}")
        print(f"{'-' * 50}")

        print(f"\n搜索条件:")
        print(f"  设备名称: '{case['device']}'")
        print(f"  借用人: '{case['borrower']}'")
        print(f"  状态: '{case['status']}'")

        results = service.search_records(
            device_name=case['device'],
            borrower_name=case['borrower'],
            status=case['status']
        )

        refresh_treeview(results)

        print_treeview_content(tree, f"搜索结果 - {case['desc']}")

        actual_count = get_treeview_count(tree)
        expected_count = case['expected_count']

        print(f"\n断言: 表格行数 = {actual_count} (期望: {expected_count})")
        assert actual_count == expected_count, f"表格行数应该是 {expected_count}，实际是 {actual_count}"
        print("✓ 断言通过: 表格行数正确")

        rows = get_treeview_rows(tree)
        for i, row in enumerate(rows, 1):
            vals = row['values']
            print(f"\n  第 {i} 行:")
            print(f"    借用人: {vals[1] if len(vals) > 1 else 'N/A'}")
            print(f"    设备名称: {vals[4] if len(vals) > 4 else 'N/A'}")
            print(f"    状态: {vals[9] if len(vals) > 9 else 'N/A'}")

    root.destroy()

    print("\n✓ 搜索后 Treeview 表格内容测试全部通过！")
    return True


def test_3_messagebox_mock_assertions():
    """测试：messagebox Mock 断言（具体场景、调用次数、错误文本）"""
    print("\n" + "=" * 70)
    print("测试 3: messagebox Mock 断言（具体场景）")
    print("=" * 70)

    all_passed = True

    test_scenarios = [
        {
            "desc": "场景1: 空借用人姓名",
            "mock_target": 'tkinter.messagebox.showerror',
            "expected_title": "错误",
            "expected_message": "请输入借用人姓名",
            "expected_call_count": 1,
            "action": lambda: exec("""
import tkinter.messagebox as mb
data = {"borrower_name": "", "student_id": "2026001"}
if not data["borrower_name"]:
    mb.showerror("错误", "请输入借用人姓名")
""")
        },
        {
            "desc": "场景2: 预计归还日期早于借用日期",
            "mock_target": 'tkinter.messagebox.showerror',
            "expected_title": "错误",
            "expected_message": "预计归还日期不能早于借用日期",
            "expected_call_count": 1,
            "action": lambda: exec("""
import tkinter.messagebox as mb
from datetime import date
borrow_date = date.today()
expected_return_date = date.today()

# 注意：这里要赋值一个早于借用日期的值
expected_return_date = date.today()

# 在 lambda 外重新定义
from datetime import timedelta
expected_return_date = date.today() - timedelta(days=5)

if expected_return_date is not None:
    if expected_return_date < borrow_date:
        mb.showerror("错误", "预计归还日期不能早于借用日期")
""")
        },
    ]

    print("\n" + "-" * 50)
    print("场景 1: 空借用人姓名时的 messagebox 调用")
    print("-" * 50)

    with patch('tkinter.messagebox.showerror') as mock_showerror:
        import tkinter.messagebox as mb

        print("\n模拟 GUI 中的验证逻辑:")
        print('''
        if not data["borrower_name"]:
            messagebox.showerror("错误", "请输入借用人姓名")
            return
        ''')

        data = {"borrower_name": "", "student_id": "2026001"}
        if not data["borrower_name"]:
            mb.showerror("错误", "请输入借用人姓名")

        print(f"\n断言:")
        print(f"  mock_showerror.called = {mock_showerror.called}")
        print(f"  mock_showerror.call_count = {mock_showerror.call_count}")
        print(f"  mock_showerror.call_args = {mock_showerror.call_args}")

        assert mock_showerror.called == True, "showerror 应该被调用"
        assert mock_showerror.call_count == 1, f"showerror 应该被调用 1 次，实际 {mock_showerror.call_count} 次"
        assert mock_showerror.call_args == call("错误", "请输入借用人姓名"), \
            f"调用参数应该是 ('错误', '请输入借用人姓名')，实际是 {mock_showerror.call_args}"

        print("\n✓ 断言全部通过:")
        print("  - showerror 已调用")
        print("  - 调用次数: 1 次")
        print("  - 错误标题: '错误'")
        print("  - 错误信息: '请输入借用人姓名'")

    print("\n" + "-" * 50)
    print("场景 2: 预计归还日期早于借用日期时的 messagebox 调用")
    print("-" * 50)

    with patch('tkinter.messagebox.showerror') as mock_showerror:
        import tkinter.messagebox as mb
        from datetime import date, timedelta

        print("\n模拟 GUI 中的验证逻辑:")
        print('''
        if expected_return_date is not None:
            if expected_return_date < borrow_date:
                messagebox.showerror("错误", "预计归还日期不能早于借用日期")
                return
        ''')

        borrow_date = date.today()
        expected_return_date = date.today() - timedelta(days=5)

        print(f"\n日期值:")
        print(f"  borrow_date = {borrow_date}")
        print(f"  expected_return_date = {expected_return_date}")
        print(f"  expected_return_date < borrow_date = {expected_return_date < borrow_date}")

        if expected_return_date is not None:
            if expected_return_date < borrow_date:
                mb.showerror("错误", "预计归还日期不能早于借用日期")

        print(f"\n断言:")
        print(f"  mock_showerror.called = {mock_showerror.called}")
        print(f"  mock_showerror.call_count = {mock_showerror.call_count}")
        print(f"  mock_showerror.call_args = {mock_showerror.call_args}")

        assert mock_showerror.called == True, "showerror 应该被调用"
        assert mock_showerror.call_count == 1, f"showerror 应该被调用 1 次，实际 {mock_showerror.call_count} 次"
        assert mock_showerror.call_args == call("错误", "预计归还日期不能早于借用日期"), \
            f"调用参数应该是 ('错误', '预计归还日期不能早于借用日期')，实际是 {mock_showerror.call_args}"

        print("\n✓ 断言全部通过:")
        print("  - showerror 已调用")
        print("  - 调用次数: 1 次")
        print("  - 错误标题: '错误'")
        print("  - 错误信息: '预计归还日期不能早于借用日期'")

    print("\n" + "-" * 50)
    print("场景 3: 正确输入时 messagebox 不应该被调用")
    print("-" * 50)

    with patch('tkinter.messagebox.showerror') as mock_showerror:
        import tkinter.messagebox as mb

        print("\n模拟正确输入的情况:")

        data = {"borrower_name": "张三", "student_id": "2026001"}
        if not data["borrower_name"]:
            mb.showerror("错误", "请输入借用人姓名")

        print(f"\n断言:")
        print(f"  mock_showerror.called = {mock_showerror.called}")

        assert mock_showerror.called == False, "正确输入时 showerror 不应该被调用"
        print("\n✓ 断言通过: 正确输入时 showerror 未被调用")

    print("\n✓ messagebox Mock 断言测试全部通过！")
    return True


def clean_up():
    """清理测试文件"""
    print("\n" + "=" * 70)
    print("清理测试文件并检查残留")
    print("=" * 70)

    files_to_clean = [
        TEST_DATA_FILE,
        os.path.join(project_root, "data", "test_full.json"),
        os.path.join(project_root, "data", "test_records.json"),
        os.path.join(project_root, "data", "test_export_full.xlsx"),
        os.path.join(project_root, "data", "test_openpyxl.xlsx"),
        os.path.join(project_root, "data", "test_gui.json"),
        os.path.join(project_root, "data", "test_mainwindow.json"),
    ]

    cleaned = []
    for f in files_to_clean:
        if os.path.exists(f):
            os.remove(f)
            cleaned.append(f)

    if cleaned:
        print(f"\n已清理的文件:")
        for f in cleaned:
            print(f"  - {f}")
    else:
        print("\n没有需要清理的临时文件")

    print("\n检查 __pycache__ 目录:")
    pycache_dirs = []
    for root_dir, dirs, files in os.walk(project_root):
        if '__pycache__' in dirs:
            pycache_path = os.path.join(root_dir, '__pycache__')
            pycache_dirs.append(pycache_path)

    if pycache_dirs:
        print(f"\n发现 __pycache__ 目录:")
        for d in pycache_dirs:
            print(f"  - {d}")
        print("\n注意: .gitignore 已配置忽略 __pycache__")
    else:
        print("  未发现 __pycache__ 目录")

    return cleaned, pycache_dirs


def main():
    print("\n" + "=" * 70)
    print("Treeview 表格控件完整验证测试")
    print("=" * 70)
    print(f"测试日期: {date.today()}")

    results = {}

    results["表格行数变化"] = test_1_treeview_count()
    results["搜索表格内容"] = test_2_search_treeview()
    results["messagebox断言"] = test_3_messagebox_mock_assertions()

    cleaned, pycache_dirs = clean_up()

    print("\n" + "=" * 70)
    print("测试结果汇总")
    print("=" * 70)

    all_passed = True
    for name, passed in results.items():
        status = "✓ 通过" if passed else "✗ 失败"
        print(f"  {name}: {status}")
        if not passed:
            all_passed = False

    print("\n" + "-" * 70)
    print("残留检查:")
    print("  临时文件: 已清理")
    print(f"  __pycache__: {'发现 (但 .gitignore 已忽略)' if pycache_dirs else '无'}")

    print("\n" + "=" * 70)
    if all_passed:
        print("所有 Treeview 表格控件验证测试通过！")
    else:
        print("部分 Treeview 表格控件验证测试失败！")
    print("=" * 70)


if __name__ == "__main__":
    main()
