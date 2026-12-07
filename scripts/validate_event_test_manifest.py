"""Validate the independent H02 temporal event test manifest.

This gate checks provenance, source groups, full-video review drafts and
temporal ground-truth coverage. It does not infer violations from model output.
"""
import argparse
import csv
import hashlib
import json
import math
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from traffic_violation.pipeline import video_info


def _norm_group(value):
    return " ".join(str(value).split()).casefold()


REQUIRED_VIDEO_FIELDS = {
    "video_id", "file_path", "source_url", "license", "source_group",
    "camera_group", "sha256", "fps", "reported_frames",
    "daylight", "fixed_camera", "continuous_motion",
    "red_light_suitability", "wrong_way_suitability",
    "normal_suitability", "review_status", "ground_truth_path",
}


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _discover_adjudications(manifest_path, root, candidates):
    """Load explicit and directory-level adjudication sidecars keyed by video_id."""
    sidecars = {}
    candidate_ids = {str(v.get("video_id", "")).strip() for v in candidates if isinstance(v, dict)}
    search_files = sorted(manifest_path.parent.glob("*adjudication*.json"))
    for video in candidates:
        if not isinstance(video, dict):
            continue
        rel = str(video.get("adjudication_path", "")).strip()
        if rel:
            p = (manifest_path.parent / rel).resolve()
            if not p.is_file():
                p = (root / rel).resolve()
            if p.is_file() and p not in search_files:
                search_files.append(p)
    for sc_path in search_files:
        try:
            payload = json.loads(sc_path.read_text(encoding="utf-8-sig"))
        except (OSError, json.JSONDecodeError):
            continue
        if not isinstance(payload, dict):
            continue
        vid = str(payload.get("video_id", "")).strip()
        if not vid or (candidate_ids and vid not in candidate_ids):
            continue
        status = str(payload.get("status", "")).strip()
        try:
            rel_sc = sc_path.resolve().relative_to(root).as_posix()
        except ValueError:
            rel_sc = sc_path.name
        sidecars[vid] = {
            "video_id": vid,
            "status": status,
            "sidecar": rel_sc,
            "affected_claims": str(payload.get("affected_claims", "")).strip(),
        }
    return sidecars


def validate(manifest_path, *, strict_adjudication=False):
    manifest_path = Path(manifest_path)
    parents = manifest_path.resolve().parents
    root = parents[2] if len(parents) > 2 else parents[-1]
    data = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    errors = []
    warnings = []
    if not isinstance(data, dict):
        return {"valid": False, "locked": False, "errors": ["Manifest phải là object JSON"]}

    locked = data.get("locked") is True
    candidates = data.get("videos")
    if not isinstance(candidates, list):
        return {"valid": False, "locked": locked, "errors": ["Thiếu danh sách videos"]}

    sidecars = _discover_adjudications(manifest_path, root, candidates)
    accepted = []
    seen_video_ids = set()
    seen_paths = {}
    seen_sha256 = {}
    seen_gt_paths = {}
    source_groups = set()
    camera_groups = set()
    class_counts = {"red_light": 0, "wrong_way": 0}
    effective_class_counts = {"red_light": 0, "wrong_way": 0}
    disputed_videos = []
    pending_adjudication_videos = []
    normal_count = 0
    pilot_sha256 = set()
    pilots_manifest = root / "data" / "real-pilots" / "manifest.json"
    if pilots_manifest.is_file():
        try:
            for item in json.loads(pilots_manifest.read_text(encoding="utf-8-sig")):
                if isinstance(item, dict) and item.get("prepared_sha256"):
                    pilot_sha256.add(str(item["prepared_sha256"]).strip().lower())
        except (OSError, json.JSONDecodeError):
            pass

    for index, video in enumerate(candidates):
        prefix = f"video {index}"
        if not isinstance(video, dict):
            errors.append(f"{prefix}: không phải object")
            continue
        missing = sorted(REQUIRED_VIDEO_FIELDS - set(video))
        if missing:
            errors.append(f"{prefix}: thiếu trường {', '.join(missing)}")
            continue

        video_id = str(video["video_id"]).strip()
        if not video_id:
            errors.append(f"{prefix}: video_id rỗng")
            continue
        if video_id in seen_video_ids:
            errors.append(f"{video_id}: trùng video_id trong manifest")
            continue
        seen_video_ids.add(video_id)

        if video["review_status"] not in ("candidate", "accepted", "rejected"):
            errors.append(f"{video_id}: review_status không hợp lệ")

        rel_path = str(video["file_path"]).replace("\\", "/")
        path = (manifest_path.parent / rel_path).resolve()
        if not path.is_file():
            path = (root / rel_path).resolve()
        actual = None
        declared_sha = str(video["sha256"]).strip().lower()
        if not path.is_file():
            errors.append(f"{video_id}: không tìm thấy file {rel_path}")
        else:
            actual = sha256(path).lower()
            if actual != declared_sha:
                errors.append(f"{video_id}: SHA-256 không khớp")

        if video["review_status"] != "rejected":
            if declared_sha:
                if declared_sha in seen_sha256:
                    errors.append(f"{video_id}: trùng SHA-256 với {seen_sha256[declared_sha]}")
                else:
                    seen_sha256[declared_sha] = video_id
                if declared_sha in pilot_sha256:
                    errors.append(f"{video_id}: SHA-256 trùng với video pilot phát triển")
            if actual and actual != declared_sha and actual in seen_sha256 and seen_sha256[actual] != video_id:
                errors.append(f"{video_id}: nội dung trùng SHA-256 với {seen_sha256[actual]}")
            if path.is_file():
                if path in seen_paths:
                    errors.append(f"{video_id}: trùng đường dẫn tệp với {seen_paths[path]}")
                else:
                    seen_paths[path] = video_id

        for field in ("license", "source_url", "source_group", "camera_group"):
            if not str(video[field]).strip():
                errors.append(f"{video_id}: thiếu {field}")

        fps_val = video["fps"]
        frames_val = video["reported_frames"]
        fps_ok = type(fps_val) in (int, float) and math.isfinite(fps_val) and fps_val > 0
        frames_ok = type(frames_val) is int and frames_val > 0
        if not fps_ok:
            errors.append(f"{video_id}: fps không hợp lệ")
        if not frames_ok:
            errors.append(f"{video_id}: reported_frames không hợp lệ")

        if video["review_status"] == "rejected":
            continue

        condition_fields = ("daylight", "fixed_camera", "continuous_motion")
        if any(video[field] not in ("candidate", "accepted", "rejected", "uncertain") for field in condition_fields):
            errors.append(f"{video_id}: giá trị điều kiện camera không hợp lệ")
        if video["review_status"] == "accepted" and any(video[field] != "accepted" for field in condition_fields):
            errors.append(f"{video_id}: video accepted phải đạt cả daylight, fixed_camera và continuous_motion")

        suitability = (
            video["red_light_suitability"],
            video["wrong_way_suitability"],
            video["normal_suitability"],
        )
        if any(value not in ("candidate", "accepted", "rejected", "uncertain") for value in suitability):
            errors.append(f"{video_id}: giá trị suitability không hợp lệ")
        if video["review_status"] == "accepted" and "accepted" not in suitability:
            errors.append(f"{video_id}: video accepted phải đạt ít nhất một loại kiểm thử (red_light/wrong_way/normal)")

        if video["review_status"] == "accepted":
            accepted.append(video)
            source_groups.add(_norm_group(video["source_group"]))
            camera_groups.add(_norm_group(video["camera_group"]))
            expected_duration = (frames_val / fps_val) if (fps_ok and frames_ok) else None
            if path.is_file():
                try:
                    decoded = video_info(path)
                except ValueError as exc:
                    errors.append(f"{video_id}: không đọc được metadata video thực: {exc}")
                else:
                    if frames_ok and decoded["frames"] != frames_val:
                        errors.append(
                            f"{video_id}: số khung giải mã ({decoded['frames']}) khác reported_frames ({frames_val})"
                        )
                    if fps_ok and abs(decoded["fps"] - fps_val) > max(0.05, 0.002 * fps_val):
                        errors.append(
                            f"{video_id}: FPS giải mã ({decoded['fps']:.3f}) khác fps khai báo ({fps_val})"
                        )
            gt_rel = str(video["ground_truth_path"]).strip()
            gt_path = (manifest_path.parent / gt_rel).resolve() if gt_rel else None
            if gt_path is not None and not gt_path.is_file():
                gt_path = (root / gt_rel).resolve()
            if gt_path is None or not gt_path.is_file():
                errors.append(f"{video_id}: thiếu ground_truth_path đã duyệt")
                continue
            if gt_path in seen_gt_paths:
                errors.append(f"{video_id}: trùng ground_truth_path với {seen_gt_paths[gt_path]}")
                continue
            seen_gt_paths[gt_path] = video_id
            try:
                review = json.loads(gt_path.read_text(encoding="utf-8-sig"))
            except (json.JSONDecodeError, OSError) as exc:
                errors.append(f"{video_id}: không đọc được bản nhãn: {exc}")
                continue
            if (not isinstance(review, dict)
                    or review.get("video_id") != video_id
                    or review.get("reviewed_full_video") is not True
                    or review.get("position_convention") != "normalized_bottom_center"
                    or not isinstance(review.get("annotator"), str)
                    or not review["annotator"].strip()):
                errors.append(f"{video_id}: hồ sơ review chưa hoàn tất hoặc video_id không khớp")
                continue
            src = review.get("source")
            if isinstance(src, dict):
                src_vid = src.get("video_id")
                if isinstance(src_vid, str) and src_vid.strip() and src_vid.strip() != video_id:
                    errors.append(f"{video_id}: source.video_id trong bản review không khớp")
                src_hash = src.get("prepared_sha256") or src.get("sha256")
                if isinstance(src_hash, str) and src_hash.strip() and actual and src_hash.strip().lower() != actual:
                    errors.append(f"{video_id}: source.sha256 trong bản review không khớp video thực")
                elif src.get("size") is not None and path.is_file() and src.get("size") != path.stat().st_size:
                    errors.append(f"{video_id}: source.size trong bản review không khớp kích thước video thực")
            events = review.get("events")
            duration = review.get("duration_seconds")
            if not isinstance(events, list) or type(duration) not in (int, float) or not math.isfinite(duration) or duration <= 0:
                errors.append(f"{video_id}: thiếu duration hoặc danh sách events")
                continue
            if expected_duration is not None and abs(duration - expected_duration) > max(0.25, 2.0 / fps_val):
                errors.append(
                    f"{video_id}: duration_seconds ({duration}) không khớp thời lượng video ({expected_duration:.3f}s)"
                )
            sc_info = sidecars.get(video_id)
            is_disputed = bool(sc_info and sc_info["status"].lower().startswith("disputed"))
            if is_disputed:
                disputed_videos.append(sc_info)
            if (data.get("human_adjudication") == "pending"
                    or review.get("human_adjudication") == "pending"):
                pending_adjudication_videos.append(video_id)
            max_ts = min(duration, expected_duration + 0.5 / fps_val) if expected_duration is not None else duration
            for event in events:
                if not isinstance(event, dict):
                    errors.append(f"{video_id}: event không phải object")
                    continue
                pos = event.get("position")
                ts = event.get("timestamp")
                if event.get("video_id") != video_id:
                    errors.append(f"{video_id}: event video_id không khớp")
                elif event.get("kind") not in ("red_light", "wrong_way"):
                    errors.append(f"{video_id}: event kind không hợp lệ")
                elif type(ts) not in (int, float) or not math.isfinite(ts) or not 0 <= ts <= max_ts:
                    errors.append(f"{video_id}: event timestamp không hợp lệ")
                elif (not isinstance(pos, (list, tuple)) or len(pos) != 2
                      or any(type(v) not in (int, float) or not math.isfinite(v) or not 0 <= v <= 1 for v in pos)):
                    errors.append(f"{video_id}: event position không hợp lệ")
                elif event.get("certainty") != "verified" or not str(event.get("note", "")).strip():
                    errors.append(f"{video_id}: tồn tại event chưa verified")
                else:
                    class_counts[event["kind"]] += 1
                    if not is_disputed:
                        effective_class_counts[event["kind"]] += 1
            if video["normal_suitability"] == "accepted" and not events:
                normal_count += 1

    if disputed_videos:
        names = ", ".join(item["video_id"] for item in disputed_videos)
        warnings.append(
            f"Cảnh báo phân xử: tồn tại video đang disputed ({names}); "
            "không dùng các chỉ số TP/Recall/F1 phụ thuộc ca này làm kết quả xác nhận."
        )
    if pending_adjudication_videos or data.get("human_adjudication") == "pending":
        warnings.append("Cảnh báo phân xử: còn nhãn ở trạng thái human_adjudication=pending.")

    adjudicated_clean = (
        not disputed_videos
        and not pending_adjudication_videos
        and data.get("human_adjudication") != "pending"
    )

    if locked:
        if not accepted:
            errors.append("locked=true nhưng chưa có video accepted")
        if class_counts["red_light"] < 1:
            errors.append("Tập locked thiếu ground truth vượt đèn đỏ")
        if class_counts["wrong_way"] < 1:
            errors.append("Tập locked thiếu ground truth đi ngược chiều")
        if normal_count < 1:
            errors.append("Tập locked thiếu ít nhất một video bình thường đã duyệt")
        if len(source_groups) < 2:
            errors.append("Tập locked cần ít nhất hai source_group độc lập")
        if strict_adjudication:
            if disputed_videos:
                names = ", ".join(item["video_id"] for item in disputed_videos)
                errors.append(f"Strict adjudication: tồn tại video disputed ({names})")
            if pending_adjudication_videos or data.get("human_adjudication") == "pending":
                errors.append("Strict adjudication: còn nhãn chưa được người độc lập phân xử (pending)")
            if effective_class_counts["red_light"] < 1:
                errors.append("Strict adjudication: thiếu ground truth vượt đèn đỏ không tranh luận")
            if effective_class_counts["wrong_way"] < 1:
                errors.append("Strict adjudication: thiếu ground truth đi ngược chiều không tranh luận")
    else:
        if accepted:
            errors.append("Còn video accepted nhưng manifest chưa được khóa")

    result = {
        "valid": not errors,
        "locked": locked,
        "candidate_count": len(candidates),
        "accepted_count": len(accepted),
        "source_groups": sorted(source_groups),
        "camera_groups": sorted(camera_groups),
        "event_ground_truth": class_counts,
        "effective_event_ground_truth": effective_class_counts,
        "normal_video_count": normal_count,
        "adjudicated_clean": adjudicated_clean,
        "disputed_videos": disputed_videos,
        "pending_adjudication_videos": sorted(set(pending_adjudication_videos)),
        "warnings": warnings,
        "errors": errors,
        "limitations": [
            "Không tự xác minh quyền media, đèn–làn, hướng hợp lệ hoặc full-video review.",
            "Một manifest khóa phải được GVHD và người review độc lập xác nhận ngoài công cụ.",
        ],
    }
    return result


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest")
    parser.add_argument("--csv-output")
    parser.add_argument("--strict-adjudication", action="store_true",
                        help="Từ chối manifest nếu có sidecar disputed hoặc human_adjudication=pending")
    args = parser.parse_args()
    result = validate(args.manifest, strict_adjudication=args.strict_adjudication)
    if args.csv_output:
        out = Path(args.csv_output)
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=["item", "value"])
            writer.writeheader()
            writer.writerow({"item": "valid", "value": result["valid"]})
            writer.writerow({"item": "locked", "value": result["locked"]})
            writer.writerow({"item": "accepted_count", "value": result["accepted_count"]})
            for error in result["errors"]:
                writer.writerow({"item": "error", "value": error})
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
