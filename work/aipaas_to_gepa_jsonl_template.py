import argparse
import csv
import json
import re
import zipfile
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree as ET


DIMENSIONS = [
    "requirement_alignment",
    "evidence_quality",
    "risk_classification",
    "test_coverage_check",
    "security_reliability_check",
    "actionability",
    "no_hallucination",
]


def read_csv(path):
    with Path(path).open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def column_ref_to_index(cell_ref):
    letters = "".join(ch for ch in cell_ref if ch.isalpha())
    index = 0
    for letter in letters:
        index = index * 26 + ord(letter.upper()) - 64
    return index - 1


def read_xlsx_first_sheet(path):
    """Read Feishu-exported xlsx without openpyxl.

    Some Feishu exports contain data-validation XML that openpyxl rejects.
    This lightweight reader only extracts cell values from the first sheet.
    """
    ns = {"a": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    path = Path(path)

    with zipfile.ZipFile(path) as archive:
        shared_strings = []
        if "xl/sharedStrings.xml" in archive.namelist():
            root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
            for item in root.findall(".//a:si", ns):
                texts = [node.text or "" for node in item.findall(".//a:t", ns)]
                shared_strings.append("".join(texts))

        sheet_names = [
            name
            for name in archive.namelist()
            if name.startswith("xl/worksheets/sheet") and name.endswith(".xml")
        ]
        if not sheet_names:
            return []
        sheet_xml = archive.read(sorted(sheet_names)[0])

    root = ET.fromstring(sheet_xml)
    rows = []
    for row in root.findall(".//a:sheetData/a:row", ns):
        cells = {}
        for cell in row.findall("a:c", ns):
            cell_ref = cell.attrib.get("r", "")
            if not cell_ref:
                continue
            idx = column_ref_to_index(cell_ref)
            value = ""

            inline_text = cell.find("a:is/a:t", ns)
            raw_value = cell.find("a:v", ns)
            cell_type = cell.attrib.get("t", "")

            if inline_text is not None:
                value = inline_text.text or ""
            elif raw_value is not None and cell_type == "s":
                shared_idx = int(raw_value.text or 0)
                value = shared_strings[shared_idx] if shared_idx < len(shared_strings) else ""
            elif raw_value is not None:
                value = raw_value.text or ""

            cells[idx] = value

        if cells:
            rows.append([cells.get(i, "") for i in range(max(cells) + 1)])

    if not rows:
        return []

    header = [str(value).strip() for value in rows[0]]
    records = []
    for row in rows[1:]:
        records.append({
            header[i]: row[i] if i < len(row) else ""
            for i in range(len(header))
            if header[i]
        })
    return records


def parse_json_object(value):
    if isinstance(value, dict):
        return value
    if not value or not str(value).strip():
        return {}
    try:
        parsed = json.loads(str(value))
    except json.JSONDecodeError:
        return {}
    return parsed if isinstance(parsed, dict) else {}


def first_nonempty(*values):
    for value in values:
        if value is None:
            continue
        if isinstance(value, str) and not value.strip():
            continue
        if value == {} or value == []:
            continue
        return value
    return ""


def split_list(value):
    if not value:
        return []
    if value.strip().startswith("["):
        try:
            parsed = json.loads(value)
            return parsed if isinstance(parsed, list) else [parsed]
        except json.JSONDecodeError:
            pass
    return [
        item.strip()
        for item in re.split(r"[\n,，;；]+", str(value))
        if item.strip()
    ]


def to_float(value):
    if value in (None, ""):
        return None
    try:
        score = float(value)
    except ValueError:
        return None
    if score > 1:
        score = score / 100
    return max(0.0, min(1.0, score))


def latest_by(rows, key, time_field=None):
    grouped = defaultdict(list)
    for row in rows:
        grouped[row.get(key, "")].append(row)

    result = {}
    for group_key, group_rows in grouped.items():
        if not group_key:
            continue
        if time_field and any(r.get(time_field) for r in group_rows):
            group_rows.sort(key=lambda r: r.get(time_field, ""))
        result[group_key] = group_rows[-1]
    return result


def build_sample(case, run=None, review=None, exported_at=None):
    run = run or {}
    review = review or {}

    case_id = case.get("case_id") or case.get("id")
    run_id = run.get("run_id") or review.get("run_id") or ""

    scores = {
        dim: to_float(review.get(dim) or case.get(dim))
        for dim in DIMENSIONS
        if to_float(review.get(dim) or case.get(dim)) is not None
    }

    return {
        "sample_id": case_id,
        "split": case.get("split") or "",
        "input": {
            "artifact_type": case.get("artifact_type", ""),
            "artifact_content": case.get("artifact_content", ""),
            "context": case.get("context", ""),
            "difficulty": case.get("difficulty", ""),
            "risk_focus": split_list(case.get("risk_focus", "")),
            "defect_type": split_list(case.get("defect_type", "")),
        },
        "label": {
            "expected_findings": split_list(case.get("expected_findings", "")),
            "corrected_output": review.get("corrected_output", ""),
            "review_comment": review.get("review_comment", ""),
        },
        "baseline_output": {
            "prompt_version": run.get("prompt_version", ""),
            "agent_output": run.get("agent_output", ""),
        },
        "scores": scores,
        "metadata": {
            "source": "feishu_aipaas",
            "case_id": case_id,
            "run_id": run_id,
            "exported_at": exported_at,
        },
    }


def normalize_library_split(row):
    status = row.get("样本状态", "").strip()
    split = row.get("数据划分", "").strip()
    if status == "已入训练集":
        return "train"
    if status == "已入验证集":
        return "validation"
    return split or "unset"


def build_sample_from_library_row(row, exported_at=None, source_file=None):
    sample_json = parse_json_object(row.get("样本JSON", ""))
    raw_input_snapshot = first_nonempty(row.get("输入快照"), sample_json.get("input_snapshot"))
    raw_ai_output = first_nonempty(row.get("AI原始输出"), sample_json.get("ai_raw_output"))
    raw_human_label = first_nonempty(row.get("人工标注快照"), sample_json.get("human_label_snapshot"))
    raw_reflection = first_nonempty(row.get("反思快照"), sample_json.get("reflection_snapshot"))

    input_snapshot = parse_json_object(raw_input_snapshot)
    ai_raw_output = parse_json_object(raw_ai_output)
    human_label = parse_json_object(raw_human_label)
    reflection_snapshot = parse_json_object(raw_reflection)

    sample_id = row.get("样本ID") or row.get("ID") or row.get("展示名称")
    project_name = first_nonempty(
        sample_json.get("项目名称"),
        sample_json.get("project_name"),
        row.get("来源项目ID", ""),
    )
    ai_conclusion = first_nonempty(
        sample_json.get("AI检查结论"),
        sample_json.get("ai_conclusion"),
    )
    ai_description = first_nonempty(
        sample_json.get("AI检查描述"),
        raw_ai_output,
        sample_json.get("ai_conclusion"),
    )
    human_confirmation = first_nonempty(
        sample_json.get("人工确认结果"),
        sample_json.get("human_conclusion"),
        raw_human_label,
    )
    reflection_content = (
        reflection_snapshot.get("反思内容")
        or sample_json.get("反思内容", "")
        or sample_json.get("reflection_summary", "")
        or str(raw_reflection or "")
    )
    suggested_action = sample_json.get("建议动作", "")

    return {
        "sample_id": sample_id,
        "split": normalize_library_split(row),
        "input": {
            "project_name": project_name,
            "artifact_name": row.get("来源成果物ID", ""),
            "artifact_type": sample_json.get("成果物类型", ""),
            "artifact_content": (
                sample_json.get("成果物内容")
                or str(raw_input_snapshot or "")
            ),
            "acceptance_criteria": sample_json.get("验收标准", ""),
            "context": input_snapshot or {
                "project_name": project_name,
                "source_batch_id": row.get("来源批次ID", ""),
                "input_snapshot": str(raw_input_snapshot or ""),
            },
            "difficulty": row.get("难度", ""),
            "risk_focus": split_list(row.get("风险关注点", "")),
            "defect_type": split_list(row.get("缺陷类型", "")),
            "sample_type": split_list(row.get("样本类型", "")),
        },
        "label": {
            "confirmation_type": human_label.get("确认结论", ""),
            "true_conclusion": human_label.get("真实结论", ""),
            "corrected_output": (
                human_label.get("修正内容")
                or human_label.get("corrected_output")
                or human_confirmation
            ),
            "expected_findings": split_list(sample_json.get("期望问题", "")),
            "expected_evidence": split_list(sample_json.get("确认依据", "")),
            "review_comment": human_confirmation,
            "suggested_action": suggested_action,
        },
        "baseline_output": {
            "prompt_version": row.get("来源Prompt版本", ""),
            "ai_conclusion": ai_conclusion,
            "ai_description": ai_description,
            "agent_output": raw_ai_output or ai_description or ai_conclusion,
            "raw_output": ai_raw_output or sample_json,
        },
        "reflection": {
            "content": reflection_content,
            "action_checklist": split_list(
                reflection_snapshot.get("动作清单", "") or suggested_action
            ),
            "boundary_conditions": split_list(reflection_snapshot.get("边界条件", "")),
            "root_cause": reflection_snapshot.get("根因分析", ""),
        },
        "scores": {},
        "metadata": {
            "source": "feishu_aipaas_sample_library",
            "source_file": str(source_file) if source_file else "",
            "sample_status": row.get("样本状态", ""),
            "source_batch_id": row.get("来源批次ID", ""),
            "source_check_result_id": row.get("关联AI检查结果表", ""),
            "source_confirmation_id": row.get("关联确认记录表", ""),
            "source_deliverable_id": row.get("来源成果物ID", ""),
            "source_reflection_candidate_id": row.get("来源反思候选ID", ""),
            "source_project_id": row.get("来源项目ID", ""),
            "exported_at": exported_at,
        },
        "raw_sample_json": sample_json,
    }


def is_valid(sample):
    if not sample["sample_id"]:
        return False
    if not sample["input"]["artifact_content"].strip():
        return False
    if not sample["input"]["artifact_type"].strip():
        return False
    if not sample["input"]["difficulty"].strip():
        return False
    has_label = sample["label"]["expected_findings"] or sample["label"]["corrected_output"].strip()
    return bool(has_label)


def is_valid_library_sample(sample):
    if not sample["sample_id"]:
        return False
    has_baseline = bool(
        sample["baseline_output"].get("agent_output")
        or sample["baseline_output"].get("ai_conclusion")
    )
    has_label = bool(
        sample["label"].get("corrected_output")
        or sample["label"].get("review_comment")
    )
    return has_baseline and has_label


def write_jsonl(samples, out_path):
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        for sample in samples:
            f.write(json.dumps(sample, ensure_ascii=False) + "\n")


def run_sample_library_export(args, exported_at):
    rows = read_xlsx_first_sheet(args.sample_library_xlsx)
    include_statuses = set(split_list(args.include_status))

    samples = []
    skipped_by_status = 0
    invalid = 0
    seen_sample_ids = defaultdict(int)
    for row in rows:
        status = row.get("样本状态", "")
        if not args.include_all_status and status not in include_statuses:
            skipped_by_status += 1
            continue

        sample = build_sample_from_library_row(
            row,
            exported_at=exported_at,
            source_file=args.sample_library_xlsx,
        )
        if args.test_as_validation and sample["split"] == "test":
            sample["split"] = "validation"

        original_sample_id = sample["sample_id"]
        seen_sample_ids[original_sample_id] += 1
        if seen_sample_ids[original_sample_id] > 1:
            unique_suffix = row.get("ID") or f"dup{seen_sample_ids[original_sample_id]}"
            sample["sample_id"] = f"{original_sample_id}__{unique_suffix}"
            sample["metadata"]["original_sample_id"] = original_sample_id

        if is_valid_library_sample(sample):
            samples.append(sample)
        else:
            invalid += 1

    write_jsonl(samples, args.out)
    print(json.dumps({
        "mode": "sample_library_xlsx",
        "rows": len(rows),
        "exported_samples": len(samples),
        "skipped_by_status": skipped_by_status,
        "invalid": invalid,
        "include_status": sorted(include_statuses),
        "out": str(Path(args.out)),
    }, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample-library-xlsx", help="飞书导出的离线评测样本库 xlsx")
    parser.add_argument(
        "--include-status",
        default="可用,已入训练集,已入验证集",
        help="样本库模式下要导出的样本状态，逗号分隔",
    )
    parser.add_argument(
        "--include-all-status",
        action="store_true",
        help="样本库模式下不过滤样本状态",
    )
    parser.add_argument(
        "--test-as-validation",
        action="store_true",
        help="样本库模式下把 split=test 改写成 validation",
    )
    parser.add_argument("--cases", help="测试用例主表 CSV")
    parser.add_argument("--runs", help="Agent 运行结果表 CSV")
    parser.add_argument("--reviews", help="人工评审表 CSV")
    parser.add_argument("--out", required=True, help="输出 JSONL")
    args = parser.parse_args()

    exported_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if args.sample_library_xlsx:
        run_sample_library_export(args, exported_at)
        return

    if not args.cases:
        parser.error("必须提供 --sample-library-xlsx，或提供 --cases 使用三表 CSV 模式")

    cases = read_csv(args.cases)
    runs = read_csv(args.runs) if args.runs else []
    reviews = read_csv(args.reviews) if args.reviews else []

    latest_run_by_case = latest_by(runs, "case_id", "created_at")
    latest_review_by_run = latest_by(reviews, "run_id", "created_at")
    latest_review_by_case = latest_by(reviews, "case_id", "created_at")

    samples = []

    for case in cases:
        case_id = case.get("case_id") or case.get("id")
        run = latest_run_by_case.get(case_id, {})
        review = latest_review_by_run.get(run.get("run_id", "")) or latest_review_by_case.get(case_id, {})
        sample = build_sample(case, run, review, exported_at)
        if is_valid(sample):
            samples.append(sample)

    write_jsonl(samples, args.out)

    print(json.dumps({
        "mode": "joined_csv",
        "cases": len(cases),
        "runs": len(runs),
        "reviews": len(reviews),
        "exported_samples": len(samples),
        "out": str(Path(args.out)),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
