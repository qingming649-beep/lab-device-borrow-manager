# -*- coding: utf-8 -*-
"""
完整测试脚本 - 验证 Excel 导出和数据同步
============================================
"""

import sys
import os
from datetime import date, timedelta

test_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(test_dir)
sys.path.insert(0, project_root)

from models.borrow_record import BorrowRecord
from storage.data_store import JsonStorage
from services.borrow_service import BorrowService

TEST_DATA_FILE = os.path.join(project_root, "data", "test_full.json")
TEST_EXPORT_FILE = os.path.join(project_root, "data", "test_export_full.xlsx")


def test_excel_export_details():
    """详细测试 Excel 导出：表头、备注列、状态列、实际归还日期"""
    print("\n" + "=" * 70)
    print("测试: Excel 导出详细验证")
    print("=" * 70)

    try:
        from openpyxl import load_workbook
        from utils.excel_exporter import ExcelExporter
    except ImportError as e:
        print(f"✗ 缺少依赖: {e}")
        return False

    all_passed = True

    test_records = [
        BorrowRecord(
            id="TEST-001",
            borrower_name="Excel测试1",
            student_id="2026901",
            class_name="测试班",
            device_name="万用表",
            device_id="DEV-EXCEL-001",
            borrow_date=date(2026, 4, 20),
            expected_return_date=date(2026, 4, 27),
            actual_return_date=date(2026, 4, 26),
            status="已归还",
            notes="这是一条已归还的备注信息"
        ),
        BorrowRecord(
            id="TEST-002",
            borrower_name="Excel测试2",
            student_id="2026902",
            class_name="测试班",
            device_name="示波器",
            device_id="DEV-EXCEL-002",
            borrow_date=date(2026, 4, 15),
            expected_return_date=date(2026, 4, 22),
            actual_return_date=None,
            status="借用中",
            notes="这是一条正在借用中的备注"
        ),
        BorrowRecord(
            id="TEST-003",
            borrower_name="Excel测试3",
            student_id="2026903",
            class_name="测试班",
            device_name="开发板",
            device_id="DEV-EXCEL-003",
            borrow_date=date(2026, 4, 1),
            expected_return_date=date(2026, 4, 8),
            actual_return_date=None,
            status="逾期未还",
            notes="逾期未还的备注"
        ),
    ]

    print("\n[步骤1] 验证模型字段一致性...")
    print(f"  模型字段名: notes")
    print(f"  记录1 notes: '{test_records[0].notes}'")
    print(f"  记录2 notes: '{test_records[1].notes}'")
    print(f"  记录3 notes: '{test_records[2].notes}'")

    print("\n[步骤2] 导出 Excel...")
    if os.path.exists(TEST_EXPORT_FILE):
        os.remove(TEST_EXPORT_FILE)

    exporter = ExcelExporter()
    result = exporter.export_to_excel(test_records, TEST_EXPORT_FILE, "测试导出")
    print(f"  导出结果: {'成功' if result else '失败'}")
    if not result:
        print("  ✗ 导出失败！")
        return False

    print("\n[步骤3] 用 openpyxl 打开验证...")
    try:
        wb = load_workbook(TEST_EXPORT_FILE)
        ws = wb.active

        expected_headers = [
            "序号", "借用人", "学号", "班级", "设备名称",
            "设备编号", "借用日期", "预计归还日期", "实际归还日期",
            "状态", "备注"
        ]

        actual_headers = [cell.value for cell in ws[2]]
        print(f"\n  表头验证:")
        print(f"    期望: {expected_headers}")
        print(f"    实际: {actual_headers[:len(expected_headers)]}")

        if actual_headers[:len(expected_headers)] == expected_headers:
            print("  ✓ 表头正确")
        else:
            print("  ✗ 表头不正确")
            all_passed = False

        print(f"\n  数据行验证:")
        for row_idx in range(3, 3 + len(test_records)):
            row = ws[row_idx]
            record_idx = row_idx - 3
            expected_record = test_records[record_idx]

            print(f"\n    第 {record_idx + 1} 条记录:")
            print(f"      序号: {row[0].value} (期望: {record_idx + 1})")
            print(f"      借用人: {row[1].value} (期望: {expected_record.borrower_name})")
            print(f"      设备名称: {row[4].value} (期望: {expected_record.device_name})")

            actual_notes = row[10].value
            expected_notes = expected_record.notes
            print(f"      备注(第11列-K列): '{actual_notes}' (期望: '{expected_notes}')")

            actual_status = row[9].value
            expected_status = expected_record.status
            print(f"      状态(第10列-J列): '{actual_status}' (期望: '{expected_status}')")

            actual_return = row[8].value
            if expected_record.actual_return_date:
                expected_return = expected_record.actual_return_date.strftime("%Y-%m-%d")
            else:
                expected_return = None
            print(f"      实际归还日期(第9列-I列): '{actual_return}' (期望: '{expected_return}')")
            print(f"        (说明: openpyxl 写入空字符串后读取返回 None，这是正常行为)")

            if actual_notes == expected_notes:
                print(f"      ✓ 备注正确")
            else:
                print(f"      ✗ 备注不正确！模型字段是 notes，Excel 导出用的是 record.notes 吗？")
                all_passed = False

            if actual_status == expected_status:
                print(f"      ✓ 状态正确")
            else:
                print(f"      ✗ 状态不正确")
                all_passed = False

            if actual_return == expected_return:
                print(f"      ✓ 实际归还日期正确")
            else:
                print(f"      ✗ 实际归还日期不正确")
                all_passed = False

        wb.close()

    except Exception as e:
        print(f"  ✗ 读取 Excel 出错: {e}")
        import traceback
        traceback.print_exc()
        all_passed = False

    if os.path.exists(TEST_EXPORT_FILE):
        os.remove(TEST_EXPORT_FILE)

    if all_passed:
        print("\n✓ Excel 导出详细验证全部通过！")
    else:
        print("\n✗ Excel 导出详细验证存在问题！")

    return all_passed


def test_data_sync_tests():
    """测试数据同步：新增、编辑、删除后 JSON 是否同步"""
    print("\n" + "=" * 70)
    print("测试: 数据同步验证 (JSON <-> 内存")
    print("=" * 70)

    if os.path.exists(TEST_DATA_FILE):
        os.remove(TEST_DATA_FILE)

    storage = JsonStorage(TEST_DATA_FILE)
    service = BorrowService(storage)

    all_passed = True

    print("\n[测试1] 新增记录后 JSON 同步...")

    record = BorrowRecord(
        borrower_name="同步测试",
        student_id="2026888",
        device_name="同步设备",
        device_id="DEV-SYNC-001",
        notes="同步测试备注"
    )

    result = service.add_record(record)
    print(f"  service.add_record 返回: {result}")

    import json
    with open(TEST_DATA_FILE, 'r', encoding='utf-8') as f:
        json_data = json.load(f)

    print(f"  JSON 文件中的记录数: {len(json_data)}")
    if len(json_data) == 1:
        print(f"  ✓ JSON 已同步")
        json_record = json_data[0]
        print(f"    JSON 中的 borrower_name: {json_record.get('borrower_name')}")
        print(f"    JSON 中的 notes: {json_record.get('notes')}")
    else:
        print(f"  ✗ JSON 同步失败")
        all_passed = False

    print("\n[测试2] 编辑记录后 JSON 同步...")
    record_id = record.id
    existing = service.get_record_by_id(record_id)
    existing.borrower_name = "同步测试_修改后"
    existing.notes = "修改后的备注"
    service.update_record(existing)

    with open(TEST_DATA_FILE, 'r', encoding='utf-8') as f:
        json_data = json.load(f)

    json_record = json_data[0]
    if json_record.get('borrower_name') == "同步测试_修改后":
        print("  ✓ 编辑后 JSON 已同步")
    else:
        print(f"  ✗ 编辑后 JSON 未同步，实际值: {json_record.get('borrower_name')}")
        all_passed = False

    if json_record.get('notes') == "修改后的备注":
        print("  ✓ notes 字段也同步了")
    else:
        print(f"  ✗ notes 未同步，实际值: {json_record.get('notes')}")
        all_passed = False

    print("\n[测试3] 删除记录后 JSON 同步...")
    service.delete_record(record_id)

    with open(TEST_DATA_FILE, 'r', encoding='utf-8') as f:
        json_data = json.load(f)

    if len(json_data) == 0:
        print("  ✓ 删除后 JSON 已同步（记录数为 0）")
    else:
        print(f"  ✗ 删除后 JSON 未同步，仍有 {len(json_data)} 条记录")
        all_passed = False

    if os.path.exists(TEST_DATA_FILE):
        os.remove(TEST_DATA_FILE)

    if all_passed:
        print("\n✓ 数据同步验证全部通过！")
    else:
        print("\n✗ 数据同步验证存在问题！")

    return all_passed


def test_mark_returned_logic():
    """测试标记已归还后的状态、实际归还日期、逾期判断"""
    print("\n" + "=" * 70)
    print("测试: 标记已归还逻辑验证")
    print("=" * 70)

    if os.path.exists(TEST_DATA_FILE):
        os.remove(TEST_DATA_FILE)

    storage = JsonStorage(TEST_DATA_FILE)
    service = BorrowService(storage)

    all_passed = True

    print("\n[测试1] 逾期记录标记归还后状态变化...")

    overdue_record = BorrowRecord(
        borrower_name="逾期学生",
        student_id="2026701",
        device_name="逾期设备",
        device_id="DEV-OVER-001",
        borrow_date=date.today() - timedelta(days=20),
        expected_return_date=date.today() - timedelta(days=10),
        status="逾期未还",
        notes="逾期的备注"
    )

    service.add_record(overdue_record)

    print(f"  标记前状态: {overdue_record.status}")
    print(f"  标记前 is_overdue(): {overdue_record.is_overdue()}")

    result = service.mark_returned(overdue_record.id)
    print(f"  service.mark_returned 返回: {result}")

    updated = service.get_record_by_id(overdue_record.id)
    print(f"  标记后状态: {updated.status}")
    print(f"  标记后实际归还日期: {updated.actual_return_date}")
    print(f"  标记后 is_overdue(): {updated.is_overdue()}")

    if updated.status == "已归还":
        print("  ✓ 状态正确变为已归还")
    else:
        print("  ✗ 状态未正确更新")
        all_passed = False

    if updated.actual_return_date == date.today():
        print("  ✓ 实际归还日期正确设置为今天")
    else:
        print("  ✗ 实际归还日期不正确")
        all_passed = False

    if not updated.is_overdue():
        print("  ✓ 已归还后 is_overdue() 返回 False")
    else:
        print("  ✗ 已归还后 is_overdue() 应该返回 False")
        all_passed = False

    print("\n[测试2] 验证 JSON 中的状态...")
    import json
    with open(TEST_DATA_FILE, 'r', encoding='utf-8') as f:
        json_data = json.load(f)

    json_status = json_data[0].get('status')
    json_actual_return = json_data[0].get('actual_return_date')

    print(f"  JSON 中的 status: '{json_status}'")
    print(f"  JSON 中的 actual_return_date: '{json_actual_return}'")

    if json_status == "已归还":
        print("  ✓ JSON 中状态正确")
    else:
        print("  ✗ JSON 中状态不正确")
        all_passed = False

    if os.path.exists(TEST_DATA_FILE):
        os.remove(TEST_DATA_FILE)

    if all_passed:
        print("\n✓ 标记已归还逻辑验证全部通过！")
    else:
        print("\n✗ 标记已归还逻辑存在问题！")

    return all_passed


def test_search_logic():
    """测试搜索逻辑：设备名、借用人、状态"""
    print("\n" + "=" * 70)
    print("测试: 搜索逻辑验证")
    print("=" * 70)

    if os.path.exists(TEST_DATA_FILE):
        os.remove(TEST_DATA_FILE)

    storage = JsonStorage(TEST_DATA_FILE)
    service = BorrowService(storage)

    all_passed = True

    test_data = [
        BorrowRecord(borrower_name="张三", student_id="S001", device_name="万用表", device_id="D001", status="已归还"),
        BorrowRecord(borrower_name="李四", student_id="S002", device_name="示波器", device_id="D002", status="借用中"),
        BorrowRecord(borrower_name="张三三", student_id="S003", device_name="万用表示波器", device_id="D003", status="逾期未还"),
        BorrowRecord(borrower_name="王五", student_id="S004", device_name="开发板", device_id="D004", status="借用中"),
    ]

    for r in test_data:
        service.add_record(r)

    print("\n[测试1] 按设备名称搜索...")

    results = service.search_records(device_name="万用")
    print(f"  搜索 '万用': 找到 {len(results)} 条 (期望: 2)")
    if len(results) == 2:
        print("  ✓ 正确")
    else:
        print("  ✗ 不正确")
        all_passed = False

    results = service.search_records(device_name="示波器")
    print(f"  搜索 '示波器': 找到 {len(results)} 条 (期望: 2)")
    if len(results) == 2:
        print("  ✓ 正确")
    else:
        print("  ✗ 不正确")
        all_passed = False

    print("\n[测试2] 按借用人搜索...")

    results = service.search_records(borrower_name="张三")
    print(f"  搜索 '张三': 找到 {len(results)} 条 (期望: 2 - 张三和张三三)")
    if len(results) == 2:
        print("  ✓ 正确（包含模糊匹配")
    else:
        print("  ✗ 不正确")
        all_passed = False

    print("\n[测试3] 按状态搜索...")

    results = service.search_records(status="借用中")
    print(f"  搜索 '借用中': 找到 {len(results)} 条 (期望: 2)")
    if len(results) == 2:
        print("  ✓ 正确")
    else:
        print("  ✗ 不正确")
        all_passed = False

    results = service.search_records(status="已归还")
    print(f"  搜索 '已归还': 找到 {len(results)} 条 (期望: 1)")
    if len(results) == 1:
        print("  ✓ 正确")
    else:
        print("  ✗ 不正确")
        all_passed = False

    print("\n[测试4] 空关键词搜索（应返回全部...")

    results = service.search_records()
    print(f"  空关键词: 找到 {len(results)} 条 (期望: 4)")
    if len(results) == 4:
        print("  ✓ 正确")
    else:
        print("  ✗ 不正确")
        all_passed = False

    results = service.search_records(device_name="")
    print(f"  空设备名: 找到 {len(results)} 条 (期望: 4)")
    if len(results) == 4:
        print("  ✓ 正确")
    else:
        print("  ✗ 不正确")
        all_passed = False

    print("\n[测试5] 组合搜索...")

    results = service.search_records(device_name="万用", status="已归还")
    print(f"  组合搜索 '万用' + '已归还': 找到 {len(results)} 条 (期望: 1)")
    if len(results) == 1:
        print("  ✓ 正确")
    else:
        print("  ✗ 不正确")
        all_passed = False

    if os.path.exists(TEST_DATA_FILE):
        os.remove(TEST_DATA_FILE)

    if all_passed:
        print("\n✓ 搜索逻辑验证全部通过！")
    else:
        print("\n✗ 搜索逻辑存在问题！")

    return all_passed


def main():
    print("\n" + "=" * 70)
    print("实验室设备借用登记系统 - 完整测试报告")
    print("=" * 70)
    print(f"测试日期: {date.today()}")

    results = {}

    results["Excel导出"] = test_excel_export_details()
    results["数据同步"] = test_data_sync_tests()
    results["标记归还"] = test_mark_returned_logic()
    results["搜索逻辑"] = test_search_logic()

    print("\n" + "=" * 70)
    print("测试结果汇总")
    print("=" * 70)

    all_passed = True
    for name, passed in results.items():
        status = "✓ 通过" if passed else "✗ 失败"
        print(f"  {name}: {status}")
        if not passed:
            all_passed = False

    print("\n" + "=" * 70)
    if all_passed:
        print("所有测试通过！")
    else:
        print("部分测试失败，请检查！")
    print("=" * 70)


if __name__ == "__main__":
    main()
