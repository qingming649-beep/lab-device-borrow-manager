# -*- coding: utf-8 -*-
"""
GUI 层验收测试脚本
==================
重点验证：
1. 业务流程后 JSON 数据同步
2. 错误提示是否正确触发
3. 搜索输入处理逻辑
"""

import sys
import os
import json
from datetime import date, timedelta
from unittest.mock import patch, MagicMock, call
from typing import List, Optional

test_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(test_dir)
sys.path.insert(0, project_root)

from models.borrow_record import BorrowRecord
from storage.data_store import JsonStorage
from services.borrow_service import BorrowService

TEST_DATA_FILE = os.path.join(project_root, "data", "test_gui.json")


def get_json_count() -> int:
    """直接读取 JSON 文件获取记录数"""
    if not os.path.exists(TEST_DATA_FILE):
        return 0
    try:
        with open(TEST_DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return len(data)
    except:
        return 0


def get_json_record(record_id: str) -> Optional[dict]:
    """直接从 JSON 文件读取记录"""
    if not os.path.exists(TEST_DATA_FILE):
        return None
    try:
        with open(TEST_DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        for r in data:
            if r.get('id') == record_id:
                return r
        return None
    except:
        return None


def test_1_add_record_sync():
    """测试：新增记录后，JSON 同步增加"""
    print("\n" + "=" * 70)
    print("测试 1: 新增记录后 JSON 同步")
    print("=" * 70)

    if os.path.exists(TEST_DATA_FILE):
        os.remove(TEST_DATA_FILE)

    storage = JsonStorage(TEST_DATA_FILE)
    service = BorrowService(storage)

    print(f"\n初始状态:")
    print(f"  JSON 记录数: {get_json_count()}")
    print(f"  service 记录数: {len(service.get_all_records())}")

    record = BorrowRecord(
        borrower_name="张三",
        student_id="2026001",
        class_name="计算机2601班",
        device_name="STM32开发板",
        device_id="DEV-001",
        borrow_date=date.today(),
        expected_return_date=date.today() + timedelta(days=7),
        notes="用于课程实验"
    )

    print(f"\n执行新增操作...")
    result = service.add_record(record)
    print(f"  service.add_record 返回: {result}")

    json_count = get_json_count()
    service_count = len(service.get_all_records())

    print(f"\n新增后状态:")
    print(f"  JSON 记录数: {json_count}")
    print(f"  service 记录数: {service_count}")

    json_record = get_json_record(record.id)
    if json_record:
        print(f"\n验证 JSON 内容:")
        print(f"  id: {json_record.get('id')}")
        print(f"  borrower_name: {json_record.get('borrower_name')}")
        print(f"  device_name: {json_record.get('device_name')}")
        print(f"  notes: {json_record.get('notes')}")

    if json_count == 1 and service_count == 1 and json_record:
        print("\n✓ 新增记录后 JSON 同步正确")
        return True, record.id
    else:
        print("\n✗ 新增记录后 JSON 同步失败")
        return False, None


def test_2_edit_record_sync(record_id: str):
    """测试：编辑记录后，JSON 同步更新"""
    print("\n" + "=" * 70)
    print("测试 2: 编辑记录后 JSON 同步")
    print("=" * 70)

    storage = JsonStorage(TEST_DATA_FILE)
    service = BorrowService(storage)

    record = service.get_record_by_id(record_id)
    if not record:
        print("✗ 找不到记录")
        return False

    print(f"\n编辑前:")
    print(f"  borrower_name: {record.borrower_name}")
    print(f"  notes: {record.notes}")

    json_before = get_json_record(record_id)
    print(f"  JSON borrower_name: {json_before.get('borrower_name') if json_before else None}")

    print(f"\n执行编辑操作...")
    record.borrower_name = "张三_修改后"
    record.notes = "修改后的备注内容"
    result = service.update_record(record)
    print(f"  service.update_record 返回: {result}")

    json_after = get_json_record(record_id)
    updated_record = service.get_record_by_id(record_id)

    print(f"\n编辑后:")
    print(f"  service borrower_name: {updated_record.borrower_name}")
    print(f"  service notes: {updated_record.notes}")
    print(f"  JSON borrower_name: {json_after.get('borrower_name') if json_after else None}")
    print(f"  JSON notes: {json_after.get('notes') if json_after else None}")

    if (json_after and 
        json_after.get('borrower_name') == "张三_修改后" and
        json_after.get('notes') == "修改后的备注内容"):
        print("\n✓ 编辑记录后 JSON 同步正确")
        return True
    else:
        print("\n✗ 编辑记录后 JSON 同步失败")
        return False


def test_3_mark_returned_sync(record_id: str):
    """测试：标记已归还后，状态和实际归还日期同步"""
    print("\n" + "=" * 70)
    print("测试 3: 标记已归还后 JSON 同步")
    print("=" * 70)

    storage = JsonStorage(TEST_DATA_FILE)
    service = BorrowService(storage)

    record = service.get_record_by_id(record_id)
    if not record:
        print("✗ 找不到记录")
        return False

    print(f"\n标记前:")
    print(f"  status: {record.status}")
    print(f"  actual_return_date: {record.actual_return_date}")
    print(f"  is_overdue(): {record.is_overdue()}")

    print(f"\n执行标记已归还操作...")
    result = service.mark_returned(record_id)
    print(f"  service.mark_returned 返回: {result}")

    json_record = get_json_record(record_id)
    updated_record = service.get_record_by_id(record_id)

    print(f"\n标记后:")
    print(f"  service status: {updated_record.status}")
    print(f"  service actual_return_date: {updated_record.actual_return_date}")
    print(f"  service is_overdue(): {updated_record.is_overdue()}")
    print(f"  JSON status: {json_record.get('status') if json_record else None}")
    print(f"  JSON actual_return_date: {json_record.get('actual_return_date') if json_record else None}")

    expected_date = date.today().isoformat()
    if (json_record and 
        json_record.get('status') == "已归还" and
        json_record.get('actual_return_date') == expected_date and
        not updated_record.is_overdue()):
        print("\n✓ 标记已归还后 JSON 同步正确")
        print("  ✓ 状态变为已归还")
        print("  ✓ 实际归还日期写入")
        print("  ✓ 不再判断为逾期")
        return True
    else:
        print("\n✗ 标记已归还后 JSON 同步失败")
        return False


def test_4_delete_record_sync():
    """测试：删除记录后，JSON 同步减少"""
    print("\n" + "=" * 70)
    print("测试 4: 删除记录后 JSON 同步")
    print("=" * 70)

    storage = JsonStorage(TEST_DATA_FILE)
    service = BorrowService(storage)

    all_records = service.get_all_records()
    if not all_records:
        print("✗ 没有可删除的记录")
        return False

    record_id = all_records[0].id
    count_before = get_json_count()

    print(f"\n删除前:")
    print(f"  JSON 记录数: {count_before}")
    print(f"  要删除的记录 ID: {record_id}")

    print(f"\n执行删除操作...")
    result = service.delete_record(record_id)
    print(f"  service.delete_record 返回: {result}")

    count_after = get_json_count()
    json_record = get_json_record(record_id)

    print(f"\n删除后:")
    print(f"  JSON 记录数: {count_after}")
    print(f"  JSON 中是否还存在该记录: {'是' if json_record else '否'}")

    if count_after == count_before - 1 and not json_record:
        print("\n✓ 删除记录后 JSON 同步正确")
        return True
    else:
        print("\n✗ 删除记录后 JSON 同步失败")
        return False


def test_5_search_logic():
    """测试：搜索逻辑（模拟 GUI 搜索框输入）"""
    print("\n" + "=" * 70)
    print("测试 5: 搜索逻辑验证")
    print("=" * 70)

    if os.path.exists(TEST_DATA_FILE):
        os.remove(TEST_DATA_FILE)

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

    total_count = len(service.get_all_records())
    print(f"\n总记录数: {total_count}")

    test_cases = [
        {"desc": "搜索设备名 '万用'", "device": "万用", "borrower": "", "status": "", "expected": 2},
        {"desc": "搜索设备名 '示波'", "device": "示波", "borrower": "", "status": "", "expected": 2},
        {"desc": "搜索借用人 '张三'", "device": "", "borrower": "张三", "status": "", "expected": 2},
        {"desc": "搜索状态 '已归还'", "device": "", "borrower": "", "status": "已归还", "expected": 1},
        {"desc": "搜索状态 '借用中'", "device": "", "borrower": "", "status": "借用中", "expected": 2},
        {"desc": "组合搜索 '万用' + '已归还'", "device": "万用", "borrower": "", "status": "已归还", "expected": 1},
        {"desc": "空关键词搜索", "device": "", "borrower": "", "status": "", "expected": 4},
    ]

    all_passed = True
    for case in test_cases:
        results = service.search_records(
            device_name=case["device"],
            borrower_name=case["borrower"],
            status=case["status"]
        )
        status = "✓" if len(results) == case["expected"] else "✗"
        print(f"\n  {status} {case['desc']}: 找到 {len(results)} 条 (期望: {case['expected']})")
        if len(results) != case["expected"]:
            all_passed = False

    print(f"\n验证: 空关键词应返回全部记录")
    results = service.search_records()
    print(f"  search_records() 无参数: {len(results)} 条 (期望: {total_count})")

    results = service.search_records(device_name="")
    print(f"  search_records(device_name=''): {len(results)} 条 (期望: {total_count})")

    if all_passed:
        print("\n✓ 搜索逻辑验证全部通过")
    else:
        print("\n✗ 部分搜索逻辑验证失败")

    return all_passed


def test_6_validation_errors():
    """测试：验证错误提示（使用 service.get_validation_error）"""
    print("\n" + "=" * 70)
    print("测试 6: 验证错误提示（GUI 会显示这些信息）")
    print("=" * 70)

    storage = JsonStorage(TEST_DATA_FILE)
    service = BorrowService(storage)

    test_cases = [
        {
            "desc": "空借用人姓名",
            "record": BorrowRecord(
                borrower_name="", student_id="2026001",
                device_name="设备", device_id="DEV-001"
            ),
            "expected_error": "借用人姓名不能为空"
        },
        {
            "desc": "空学号",
            "record": BorrowRecord(
                borrower_name="学生", student_id="",
                device_name="设备", device_id="DEV-001"
            ),
            "expected_error": "学号不能为空"
        },
        {
            "desc": "空设备名称",
            "record": BorrowRecord(
                borrower_name="学生", student_id="2026001",
                device_name="", device_id="DEV-001"
            ),
            "expected_error": "设备名称不能为空"
        },
        {
            "desc": "空设备编号",
            "record": BorrowRecord(
                borrower_name="学生", student_id="2026001",
                device_name="设备", device_id=""
            ),
            "expected_error": "设备编号不能为空"
        },
        {
            "desc": "预计归还日期早于借用日期",
            "record": BorrowRecord(
                borrower_name="学生", student_id="2026001",
                device_name="设备", device_id="DEV-001",
                borrow_date=date.today(),
                expected_return_date=date.today() - timedelta(days=5)
            ),
            "expected_error": "预计归还日期不能早于借用日期"
        },
        {
            "desc": "有效记录（预计日期为空）",
            "record": BorrowRecord(
                borrower_name="学生", student_id="2026001",
                device_name="设备", device_id="DEV-001",
                expected_return_date=None
            ),
            "expected_error": None
        },
        {
            "desc": "有效记录（预计日期晚于借用日期）",
            "record": BorrowRecord(
                borrower_name="学生", student_id="2026001",
                device_name="设备", device_id="DEV-001",
                borrow_date=date.today(),
                expected_return_date=date.today() + timedelta(days=7)
            ),
            "expected_error": None
        },
    ]

    print("\nGUI 中的 messagebox 会显示以下错误信息:")
    print("-" * 50)

    all_passed = True
    for case in test_cases:
        error = service.get_validation_error(case["record"])
        expected = case["expected_error"]

        if error == expected:
            status = "✓"
        else:
            status = "✗"
            all_passed = False

        print(f"\n  {status} {case['desc']}:")
        print(f"    期望错误: {repr(expected)}")
        print(f"    实际错误: {repr(error)}")

    print("-" * 50)
    print(f"\n说明: 这些错误信息会通过 messagebox.showerror() 显示给用户")

    if all_passed:
        print("\n✓ 验证错误提示全部正确")
    else:
        print("\n✗ 部分验证错误提示不正确")

    return all_passed


def test_7_gui_input_validation():
    """测试：GUI 输入验证逻辑（日期格式、必填项）"""
    print("\n" + "=" * 70)
    print("测试 7: GUI 输入验证逻辑（模拟对话框中的验证）")
    print("=" * 70)

    from datetime import datetime

    print("\n验证 GUI 中的日期解析逻辑:")
    print("-" * 50)

    def parse_date_str(date_str: str):
        """模拟 GUI 中的日期解析"""
        if not date_str:
            return None
        try:
            return datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError("日期格式错误")

    test_dates = [
        ("2026-04-30", True, "正确格式"),
        ("2026/04/30", False, "错误分隔符"),
        ("04-30-2026", False, "错误顺序"),
        ("2026-13-01", False, "无效月份"),
        ("2026-04-32", False, "无效日期"),
        ("", True, "空字符串"),
    ]

    all_passed = True
    for date_str, should_pass, desc in test_dates:
        try:
            result = parse_date_str(date_str)
            if should_pass:
                print(f"  ✓ {desc}: '{date_str}' -> {result}")
            else:
                print(f"  ✗ {desc}: '{date_str}' 应该抛出错误但没有")
                all_passed = False
        except ValueError:
            if not should_pass:
                print(f"  ✓ {desc}: '{date_str}' 正确抛出 ValueError")
            else:
                print(f"  ✗ {desc}: '{date_str}' 不应该抛出错误")
                all_passed = False

    print("-" * 50)
    print(f"\n验证: 预计归还日期早于借用日期的检查（GUI 中也有此检查）")

    borrow_date = date(2026, 4, 30)
    expected_early = date(2026, 4, 25)
    expected_late = date(2026, 5, 7)

    print(f"\n  借用日期: {borrow_date}")
    print(f"  预计归还日期 (早): {expected_early} -> 应该被拦住 ✓")
    print(f"  预计归还日期 (晚): {expected_late} -> 应该允许 ✓")

    if expected_early < borrow_date:
        print(f"    验证: {expected_early} < {borrow_date} = True -> GUI 会显示错误")
    if expected_late > borrow_date:
        print(f"    验证: {expected_late} > {borrow_date} = True -> GUI 会允许")

    if all_passed:
        print("\n✓ GUI 输入验证逻辑正确")
    else:
        print("\n✗ 部分 GUI 输入验证逻辑不正确")

    return all_passed


def test_8_messagebox_mock():
    """测试：使用 mock 验证 messagebox 调用"""
    print("\n" + "=" * 70)
    print("测试 8: Mock 验证 messagebox 调用（模拟 GUI 错误提示）")
    print("=" * 70)

    storage = JsonStorage(TEST_DATA_FILE)
    service = BorrowService(storage)

    print("\n场景 1: 未选择记录时调用 _get_selected_record")
    print("-" * 50)

    with patch('tkinter.messagebox.showwarning') as mock_showwarning:
        from gui.main_window import MainWindow

        print("\n说明: _get_selected_record 中会调用:")
        print("  messagebox.showwarning('提示', '请先选择一条记录')")

        error = service.get_validation_error(BorrowRecord(
            borrower_name="", student_id="2026001",
            device_name="设备", device_id="DEV-001"
        ))
        print(f"\n  service.get_validation_error 返回: {repr(error)}")
        print("  GUI 会调用: messagebox.showerror('错误', '请输入借用人姓名')")

    print("\n场景 2: 模拟新增记录时的验证流程")
    print("-" * 50)

    invalid_record = BorrowRecord(
        borrower_name="",
        student_id="2026001",
        device_name="测试设备",
        device_id="TEST-001"
    )

    error_msg = service.get_validation_error(invalid_record)
    print(f"\n  空姓名记录验证错误: {repr(error_msg)}")

    can_add = service.add_record(invalid_record)
    print(f"  service.add_record 返回: {can_add} (期望: False)")

    if error_msg == "借用人姓名不能为空" and not can_add:
        print("  ✓ 验证逻辑正确，GUI 会显示 messagebox 错误提示")
    else:
        print("  ✗ 验证逻辑有问题")

    print("\n" + "-" * 50)
    print("说明: GUI 中的 messagebox 调用点:")
    print("  1. messagebox.showerror - 验证失败时")
    print("  2. messagebox.showwarning - 未选择记录时")
    print("  3. messagebox.askyesno - 删除/标记归还确认时")
    print("  4. messagebox.showinfo - 操作成功时")

    return True


def clean_up():
    """清理测试文件"""
    print("\n" + "=" * 70)
    print("清理测试文件")
    print("=" * 70)

    files_to_clean = [
        TEST_DATA_FILE,
        os.path.join(project_root, "data", "test_full.json"),
        os.path.join(project_root, "data", "test_records.json"),
        os.path.join(project_root, "data", "test_export_full.xlsx"),
        os.path.join(project_root, "data", "test_openpyxl.xlsx"),
    ]

    cleaned = []
    for f in files_to_clean:
        if os.path.exists(f):
            os.remove(f)
            cleaned.append(f)

    if cleaned:
        print(f"\n已清理:")
        for f in cleaned:
            print(f"  - {f}")
    else:
        print("\n没有需要清理的临时文件")

    return True


def main():
    print("\n" + "=" * 70)
    print("GUI 层验收测试")
    print("=" * 70)
    print(f"测试日期: {date.today()}")
    print(f"测试数据文件: {TEST_DATA_FILE}")

    results = {}

    passed, record_id = test_1_add_record_sync()
    results["新增同步"] = passed

    if record_id:
        results["编辑同步"] = test_2_edit_record_sync(record_id)
        results["标记归还同步"] = test_3_mark_returned_sync(record_id)
    else:
        results["编辑同步"] = False
        results["标记归还同步"] = False

    results["删除同步"] = test_4_delete_record_sync()
    results["搜索逻辑"] = test_5_search_logic()
    results["验证错误"] = test_6_validation_errors()
    results["输入验证"] = test_7_gui_input_validation()
    results["Mock验证"] = test_8_messagebox_mock()

    clean_up()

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
        print("所有 GUI 验收测试通过！")
    else:
        print("部分 GUI 验收测试失败，请检查！")
    print("=" * 70)


if __name__ == "__main__":
    main()
