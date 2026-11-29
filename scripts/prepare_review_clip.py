"""Prepare a local review derivative with an explicit recording-time mapping.

This does not approve rights, camera geometry, events or source cadence.
Times refer to the supplied recording, not the YouTube player or camera clock.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import subprocess

import cv2
import imageio_ffmpeg


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as file:
        for block in iter(lambda: file.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def prepare(source, output, start, end, source_url, source_group):
    source = Path(source).resolve()
    output = Path(output).resolve()
    if not source.is_file():
        raise ValueError('Missing source recording')
    if not all(math.isfinite(t) for t in (start, end)) or start < 0 or end <= start:
        raise ValueError('Require finite 0 <= start < end')
    if not source_url.strip() or not source_group.strip():
        raise ValueError('Source URL and recording group are required')
    cap = cv2.VideoCapture(str(source))
    try:
        fps = cap.get(cv2.CAP_PROP_FPS)
        count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width, height = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    finally:
        cap.release()
    if not math.isfinite(fps) or fps <= 0:
        raise ValueError('Invalid recording FPS')
    first, stop = round(start * fps), round(end * fps)
    if first >= stop or stop > count:
        raise ValueError('Interval outside reported recording frame range')
    source_hash = sha256(source)
    output.mkdir(parents=True, exist_ok=False)
    target = output / 'review.mp4'
    filters = f'trim=start_frame={first}:end_frame={stop},setpts=N/({fps:.12g}*TB),pad=ceil(iw/2)*2:ceil(ih/2)*2'
    command = [imageio_ffmpeg.get_ffmpeg_exe(), '-hide_banner', '-loglevel', 'error', '-n',
               '-i', str(source), '-vf', filters, '-r', f'{fps:.12g}', '-an',
               '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(target)]
    subprocess.run(command, check=True, capture_output=True, timeout=600,
                   creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    cap = cv2.VideoCapture(str(target))
    decoded = 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            if decoded == 0:
                ok, encoded = cv2.imencode('.jpg', frame)
                if not ok:
                    raise ValueError('Preview encoding failed')
                (output / 'preview.jpg').write_bytes(encoded.tobytes())
            decoded += 1
    finally:
        cap.release()
    if decoded != stop - first or sha256(source) != source_hash:
        raise ValueError('Output frame count mismatch or source changed; derivative not verified')
    record = {
        'status': 'prepared_for_review_not_accepted_dataset', 'source_path': str(source),
        'source_url': source_url, 'source_group': source_group, 'source_sha256': source_hash,
        'prepared_sha256': sha256(target), 'prepared_video': target.name,
        'source_size': [width, height], 'recording_fps': fps,
        'source_start_frame': first, 'source_end_frame_exclusive': stop,
        'decoded_output_frames': decoded, 'duration_seconds': decoded / fps,
        'recording_start_seconds': first / fps,
        'time_mapping': 'recording_seconds = review_seconds + recording_start_seconds (nominal frame/FPS time)',
        'position_mapping': 'no crop or resize; right/bottom padding only if dimensions were odd',
        'youtube_player_offset_seconds': None, 'camera_clock_mapping_verified': False,
        'rights_status': 'unconfirmed', 'split': 'unassigned', 'event_ground_truth': 'not_verified',
        'ready_for_training': False,
        'limitations': ['CFR derivative does not restore motion missing from source or screen capture.',
                        'Recording time is not camera time or YouTube player time.',
                        'All derivatives of this recording must remain in the same split.'],
        'ffmpeg_arguments': command[1:],
    }
    (output / 'provenance.json').write_text(json.dumps(record, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--start', type=float, required=True)
    parser.add_argument('--end', type=float, required=True)
    parser.add_argument('--source-url', required=True)
    parser.add_argument('--source-group', required=True)
    args = parser.parse_args()
    print(json.dumps(prepare(**vars(args)), ensure_ascii=True, indent=2))


if __name__ == '__main__':
    main()
