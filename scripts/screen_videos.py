"""Build a local review packet; technical diagnostics never approve event data."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

import cv2
import numpy as np


def inspect_video(path, sheet_path):
    """Decode every frame, record decoder timing and low-resolution motion hints."""
    cap = cv2.VideoCapture(str(path))
    frames = 0
    previous = None
    previous_pts = None
    pts_available = repeated_pts = backwards_pts = timing_deviations = 0
    near_static = longest_static = static_run = 0
    thumbnails = []
    try:
        fps = cap.get(cv2.CAP_PROP_FPS)
        reported = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        valid_fps = math.isfinite(fps) and fps > 0
        targets = {int(max(0, reported - 1) * fraction) for fraction in (0, .2, .4, .6, .8, 1)}
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            small = cv2.resize(frame, (160, 90))
            gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
            if previous is not None:
                delta = float(np.mean(cv2.absdiff(previous, gray)))
                # Diagnostic only: stopped traffic can also be nearly static.
                static_run = static_run + 1 if delta < .5 else 0
                near_static += delta < .5
                longest_static = max(longest_static, static_run)
            previous = gray
            pts = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000
            if math.isfinite(pts) and pts > 0:
                pts_available += 1
                if previous_pts is not None:
                    repeated_pts += pts == previous_pts
                    backwards_pts += pts < previous_pts
                previous_pts = pts
                if valid_fps and abs(pts - frames / fps) > max(.1, 1.5 / fps):
                    timing_deviations += 1
            if frames in targets:
                thumb = cv2.resize(frame, (480, 270))
                label = f'frame {frames}' + (f' | nominal {frames / fps:.2f}s' if valid_fps else '')
                cv2.putText(thumb, label, (8, 22), cv2.FONT_HERSHEY_SIMPLEX, .5, (255, 255, 255), 1)
                thumbnails.append(thumb)
            frames += 1
    finally:
        cap.release()
    if thumbnails:
        tiles = thumbnails + [np.zeros((270, 480, 3), dtype=np.uint8)] * (6 - len(thumbnails))
        sheet = np.vstack([np.hstack(tiles[:3]), np.hstack(tiles[3:6])])
        ok, encoded = cv2.imencode('.jpg', sheet)
        if not ok:
            raise ValueError('Cannot encode contact sheet')
        sheet_path.write_bytes(encoded.tobytes())
    return {
        'decoded_frames': frames, 'reported_frames': reported,
        'decode_count_matches': frames > 0 and frames == reported,
        'fps_metadata': fps if valid_fps else None,
        'nominal_seconds': frames / fps if valid_fps else None,
        'positive_decoder_timestamps': pts_available,
        'repeated_positive_timestamps': repeated_pts, 'backwards_timestamps': backwards_pts,
        'cfr_reference_deviations': timing_deviations,
        'near_static_pair_fraction': near_static / (frames - 1) if frames > 1 else None,
        'longest_near_static_run_seconds': longest_static / fps if valid_fps else None,
        'contact_sheet': sheet_path.name if thumbnails else None,
        'timing_status': 'needs_review' if timing_deviations or backwards_pts or repeated_pts else 'not_proven_cfr',
    }


def build_packet(inventory, root, output, representatives=False):
    root = Path(root).resolve()
    with Path(inventory).open(encoding='utf-8-sig', newline='') as file:
        rows = list(csv.DictReader(file))
    required = {'file_path', 'source_group', 'sha256', 'source_url', 'license'}
    if not rows or not required.issubset(rows[0]):
        raise ValueError('Inventory missing required source fields')
    if representatives:
        chosen = {}
        for row in rows:
            if row.get('scope_screening', '').startswith('EXCLUDED'):
                continue
            chosen.setdefault(row['source_group'], row)
        rows = list(chosen.values())
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    reports = []
    review_rows = []
    for index, row in enumerate(rows, 1):
        path = (root / row['file_path']).resolve()
        if not path.is_relative_to(root):
            raise ValueError('Source must be inside workspace')
        report = dict(row)
        try:
            digest = hashlib.sha256()
            with path.open('rb') as file:
                for block in iter(lambda: file.read(1024 * 1024), b''):
                    digest.update(block)
            report['actual_sha256'] = digest.hexdigest()
            if digest.hexdigest() != row['sha256']:
                raise ValueError('Source hash differs from inventory')
            report.update(inspect_video(path, output / f'{index:03d}.jpg'))
            report['technical_status'] = 'decoded' if report['decode_count_matches'] else 'needs_review'
        except (OSError, ValueError, cv2.error) as exc:
            report.update(technical_status='failed', error=str(exc))
        reports.append(report)
        review_rows.append({
            'file_path': row['file_path'], 'sha256': row['sha256'],
            'source_group': row['source_group'], 'source_url': row['source_url'],
            'declared_license': row['license'], 'contact_sheet': report.get('contact_sheet', ''),
            **{field: '' for field in ('reviewer', 'reviewed_at', 'watched_full_clip',
                'rights_evidence', 'camera_session_verified', 'daylight_fixed_camera',
                'continuous_motion', 'vehicles_clear', 'correct_signal_and_stopline',
                'legal_direction_evidence', 'red_light_suitability', 'wrong_way_suitability',
                'normal_traffic_available', 'overlap_notes', 'decision', 'notes')},
        })
    summary = {
        'videos_inspected': len(reports), 'source_groups': len({r['source_group'] for r in rows}),
        'decoded_count_matches': sum(r.get('decode_count_matches', False) for r in reports),
        'technical_failures': sum(r['technical_status'] == 'failed' for r in reports),
        'event_approved_videos': 0, 'ready_for_training': False,
        'limitations': [
            'Full decode/count match does not prove CFR or uninterrupted source cadence.',
            'Near-static frames can be stopped traffic; moving overlays can mask snapshot sources.',
            'Contact sheets do not establish temporal event ground truth, rights or signal-lane mapping.',
            'Source groups are inherited declarations; camera/session and content overlap need review.',
            'Review CSV is a blank worksheet, not annotations or an automatic acceptance gate.',
        ],
    }
    (output / 'technical-report.json').write_text(json.dumps({'summary': summary, 'videos': reports}, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')
    with (output / 'review.csv').open('w', encoding='utf-8-sig', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=list(review_rows[0]))
        writer.writeheader()
        writer.writerows(review_rows)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inventory', required=True)
    parser.add_argument('--root', default=str(Path(__file__).resolve().parent.parent))
    parser.add_argument('--output', required=True, help='New folder; existing packets are never overwritten')
    parser.add_argument('--representatives', action='store_true', help='First non-excluded clip per declared group, for initial triage only')
    args = parser.parse_args()
    print(json.dumps(build_packet(args.inventory, args.root, args.output, args.representatives), ensure_ascii=True, indent=2))


if __name__ == '__main__':
    main()
