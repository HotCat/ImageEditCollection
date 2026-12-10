#!/usr/bin/env python3
"""Split a motion reference into consecutive CFR, silent clips for H3 tasks."""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path


def probe(path: Path, *, count_frames: bool = False) -> dict:
    command = ["ffprobe", "-v", "error"]
    if count_frames:
        command += ["-count_frames"]
    command += [
        "-show_entries",
        "format=duration:stream=codec_type,width,height,avg_frame_rate,r_frame_rate,nb_frames,nb_read_frames",
        "-of",
        "json",
        str(path),
    ]
    return json.loads(subprocess.check_output(command, text=True))


def fps_text(fps: float) -> str:
    return f"{fps:.8f}".rstrip("0").rstrip(".")


def run(args: argparse.Namespace) -> dict:
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("ffmpeg and ffprobe must be installed and on PATH")
    source = args.input.expanduser().resolve()
    output_dir = args.output_dir.expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    if args.duration <= 0 or args.segment_seconds <= 0 or args.fps <= 0 or args.start < 0:
        raise ValueError("duration, segment-seconds and fps must be positive; start must be non-negative")
    source_probe = probe(source)
    streams = source_probe.get("streams", [])
    video = next((stream for stream in streams if stream.get("codec_type") == "video"), None)
    if video is None:
        raise ValueError("Input has no video stream")
    source_duration = float(source_probe.get("format", {}).get("duration", 0))
    if args.start + args.duration > source_duration + 1 / args.fps:
        raise ValueError(
            f"Requested interval ends at {args.start + args.duration:.3f}s, "
            f"past source duration {source_duration:.3f}s"
        )
    segment_count = math.ceil(args.duration / args.segment_seconds)
    if output_dir.exists() and any(output_dir.iterdir()) and not args.overwrite:
        raise FileExistsError(f"Output folder is not empty: {output_dir}; pass --overwrite to replace files")
    output_dir.mkdir(parents=True, exist_ok=True)
    entries = []
    rate = fps_text(args.fps)
    for index in range(segment_count):
        relative_start = index * args.segment_seconds
        duration = min(args.segment_seconds, args.duration - relative_start)
        frames = round(duration * args.fps)
        if frames < 1:
            raise ValueError("A requested segment is shorter than one output frame")
        start = args.start + relative_start
        end = start + duration
        target = output_dir / f"motion_{index + 1:02d}.mp4"
        command = [
            "ffmpeg", "-hide_banner", "-loglevel", "error",
            "-y" if args.overwrite else "-n",
            "-ss", f"{start:.9f}", "-i", str(source), "-t", f"{duration:.9f}",
            "-vf", f"fps={rate},trim=end_frame={frames},setpts=PTS-STARTPTS",
            "-an", "-frames:v", str(frames), "-r", rate,
            "-c:v", "libx264", "-preset", args.preset, "-crf", str(args.crf),
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(target),
        ]
        subprocess.run(command, check=True)
        result = probe(target, count_frames=True)
        result_stream = next(s for s in result["streams"] if s.get("codec_type") == "video")
        actual_frames = int(result_stream.get("nb_read_frames", result_stream.get("nb_frames", -1)))
        if actual_frames != frames:
            raise RuntimeError(f"{target.name}: expected {frames} frames, found {actual_frames}")
        if result_stream.get("width") != video.get("width") or result_stream.get("height") != video.get("height"):
            raise RuntimeError(f"{target.name}: frame dimensions differ from source")
        entries.append({
            "index": index + 1,
            "source_start_seconds": start,
            "source_end_seconds": end,
            "duration_seconds": duration,
            "timeline_start_frame": round(relative_start * args.fps),
            "timeline_end_frame": round((relative_start + duration) * args.fps),
            "fps": args.fps,
            "frame_count": frames,
            "file": target.name,
        })
    manifest = {
        "source": str(source),
        "source_duration_seconds": source_duration,
        "source_dimensions": [video.get("width"), video.get("height")],
        "source_frame_rate": video.get("avg_frame_rate") or video.get("r_frame_rate"),
        "source_has_audio": any(s.get("codec_type") == "audio" for s in streams),
        "selected_start_seconds": args.start,
        "selected_duration_seconds": args.duration,
        "output_fps": args.fps,
        "segment_seconds": args.segment_seconds,
        "segments": entries,
    }
    manifest_path = output_dir / "motion_segments.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="Source clay-motion video")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--duration", type=float, required=True, help="Selected source/output duration in seconds")
    parser.add_argument("--segment-seconds", type=float, default=10)
    parser.add_argument("--start", type=float, default=0, help="Source trim start in seconds")
    parser.add_argument("--fps", type=float, default=24, help="CFR output/timeline frame rate")
    parser.add_argument("--preset", default="veryfast")
    parser.add_argument("--crf", type=int, default=18)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(run(args), indent=2))
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
