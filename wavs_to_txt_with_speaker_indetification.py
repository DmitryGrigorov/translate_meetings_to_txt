"""Transcribe recordings to TXT + SRT with automatic speaker identification.

Same pipeline as wavs_translate_to_text.py, plus voice embeddings
(Resemblyzer) clustered with DBSCAN so each phrase gets a speaker label.

Usage:
    python wavs_to_txt_with_speaker_indetification.py
    python wavs_to_txt_with_speaker_indetification.py --model large-v3 --language auto
    python wavs_to_txt_with_speaker_indetification.py --force
"""

import argparse
import os
import time
import traceback
from datetime import timedelta
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.progress import (BarColumn, MofNCompleteColumn, Progress,
                           SpinnerColumn, TextColumn, TimeElapsedColumn)
from rich.table import Table

SUPPORTED_EXTENSIONS = (
    ".wav", ".mp3", ".m4a", ".flac", ".ogg", ".mp4", ".avi",
    ".mov", ".mkv",
)
SAMPLE_RATE = 16000  # resemblyzer's internal sampling rate

console = Console()


def parse_args():
    load_dotenv()
    parser = argparse.ArgumentParser(
        description="Transcribe recordings to TXT + SRT with speaker labels."
    )
    parser.add_argument("--model",
                        default=os.getenv("WHISPER_MODEL", "auto"),
                        help="Whisper model: auto, tiny, base, small, medium, "
                             "large-v3 (default: auto — medium on GPU, "
                             "small on CPU)")
    parser.add_argument("--language",
                        default=os.getenv("LANGUAGE", "ru"),
                        help="language code, e.g. ru, en, de — or 'auto' to "
                             "detect (default: ru)")
    parser.add_argument("-i", "--input", default="./wavs",
                        help="folder with recordings (default: ./wavs)")
    parser.add_argument("--force", action="store_true",
                        help="re-transcribe files that already have results")
    return parser.parse_args()


def format_timestamp_srt(seconds):
    td = timedelta(seconds=seconds)
    total_seconds = int(td.total_seconds())
    millis = int((seconds - total_seconds) * 1000)
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    secs = total_seconds % 60
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"


def format_duration(seconds):
    minutes, secs = divmod(int(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours}h {minutes}m {secs}s" if hours else f"{minutes}m {secs}s"


def identify_speakers(encoder, file_path):
    """Return (labels, frame_times): a speaker label per voice frame and the
    time (in seconds) at the center of each frame."""
    from resemblyzer import preprocess_wav
    from sklearn.cluster import DBSCAN

    wav = preprocess_wav(file_path)
    _, partial_embeds, wav_splits = encoder.embed_utterance(
        wav, return_partials=True
    )

    labels = DBSCAN(eps=0.5, min_samples=5, metric="euclidean") \
        .fit(np.array(partial_embeds)).labels_
    if len(labels) > 0 and set(labels) == {-1}:
        # Too little voice data for clustering (e.g. a short clip) —
        # assume a single speaker instead of marking everything unknown.
        labels = np.zeros(len(labels), dtype=int)
    frame_times = np.array(
        [(s.start + s.stop) / 2 / SAMPLE_RATE for s in wav_splits]
    )
    return labels, frame_times


def speaker_for_segment(segment, labels, frame_times):
    """Pick the speaker whose voice frame is closest to the segment center."""
    if len(labels) == 0:
        return "Unknown speaker"
    midpoint = (segment["start"] + segment["end"]) / 2
    label = labels[int(np.argmin(np.abs(frame_times - midpoint)))]
    return f"Speaker {label + 1}" if label != -1 else "Unknown speaker"


def main():
    args = parse_args()

    import torch
    import whisper
    from resemblyzer import VoiceEncoder

    device = "cuda" if torch.cuda.is_available() else "cpu"
    if args.model == "auto":
        model_name = "medium" if device == "cuda" else "small"
    else:
        model_name = args.model

    device_label = (f"🚀 GPU — {torch.cuda.get_device_name(0)}"
                    if device == "cuda" else "🖥️ CPU (no CUDA detected)")
    language = None if args.language == "auto" else args.language

    console.print()
    console.print(Panel.fit(
        f"[bold]🎙️ Step 2 — Transcribe with speaker identification[/bold]\n"
        f"{device_label}\n"
        f"🧠 Model:    [cyan]{model_name}[/cyan]\n"
        f"🌍 Language: [cyan]{args.language}[/cyan]\n"
        f"📂 Input:    [cyan]{args.input}[/cyan]",
        border_style="magenta",
    ))

    folder_path = Path(args.input)
    results_folder = folder_path / "results"
    results_folder.mkdir(parents=True, exist_ok=True)

    media_files = sorted(
        f for f in folder_path.iterdir()
        if f.suffix.lower() in SUPPORTED_EXTENSIONS
    )
    if not media_files:
        console.print(
            f"\n[yellow]🤷 No recordings found in "
            f"[bold]{folder_path}[/bold].[/yellow]\n"
            "Run [bold]python all_videos_to_wav.py[/bold] first, or put "
            "audio files there directly.\n"
        )
        raise SystemExit(0)

    with console.status(f"📦 Loading Whisper model “{model_name}” and the "
                        "voice encoder (first run downloads them)…"):
        model = whisper.load_model(model_name).to(device)
        encoder = VoiceEncoder()
    console.print(f"📦 Model [cyan]{model_name}[/cyan] and voice encoder "
                  "loaded.\n")

    log_path = results_folder / "log.txt"
    log_file = open(log_path, "w", encoding="utf-8")

    def log(message):
        log_file.write(message + "\n")
        log_file.flush()

    start_time = time.time()
    successfully_processed, skipped, failed_files = [], [], []

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        MofNCompleteColumn(),
        TimeElapsedColumn(),
        console=console,
    ) as progress:
        task = progress.add_task("Transcribing…", total=len(media_files))

        for media_file in media_files:
            output_txt = results_folder / (media_file.stem + ".txt")
            output_srt = results_folder / (media_file.stem + ".srt")
            progress.update(task, description=f"🎙️ {media_file.name}")

            if output_txt.exists() and not args.force:
                skipped.append(media_file.name)
                log(f"SKIPPED (already transcribed): {media_file.name}")
                progress.advance(task)
                continue

            try:
                file_start = time.time()
                log(f"PROCESSING: {media_file.name}")

                result = model.transcribe(
                    str(media_file),
                    word_timestamps=True,
                    language=language,
                    fp16=(device == "cuda"),
                )
                detected = result.get("language", "unknown")
                log(f"  detected language: {detected}")

                labels, frame_times = identify_speakers(
                    encoder, str(media_file)
                )
                n_speakers = len(set(labels)) - (1 if -1 in labels else 0)
                log(f"  speakers found (DBSCAN): {n_speakers}")

                lines, srt_blocks = [], []
                for n, segment in enumerate(result["segments"], start=1):
                    start_srt = format_timestamp_srt(segment["start"])
                    end_srt = format_timestamp_srt(segment["end"])
                    text = segment["text"].strip()
                    speaker = speaker_for_segment(segment, labels,
                                                  frame_times)
                    lines.append(
                        f"[{start_srt} - {end_srt}] {speaker}: {text}"
                    )
                    srt_blocks.append(
                        f"{n}\n{start_srt} --> {end_srt}\n"
                        f"{speaker}: {text}\n"
                    )

                output_txt.write_text("\n".join(lines) + "\n",
                                      encoding="utf-8")
                output_srt.write_text("\n".join(srt_blocks) + "\n",
                                      encoding="utf-8")

                elapsed = format_duration(time.time() - file_start)
                log(f"  saved: {output_txt.name}, {output_srt.name} "
                    f"({elapsed})")
                progress.console.print(
                    f"  [green]✅ {media_file.name}[/green] — 🌍 {detected}, "
                    f"👥 {n_speakers} speaker(s), 🕒 {elapsed}"
                )
                successfully_processed.append(media_file.name)

            except Exception as e:
                log(f"  ERROR: {e}\n{traceback.format_exc()}")
                progress.console.print(
                    f"  [red]❌ {media_file.name} — {e}[/red]"
                )
                failed_files.append((media_file.name, str(e)))

            progress.advance(task)

    total_time = format_duration(time.time() - start_time)
    log(f"\nDone in {total_time}. "
        f"OK: {len(successfully_processed)}, skipped: {len(skipped)}, "
        f"failed: {len(failed_files)}")
    log_file.close()

    summary = Table(title="📋 Transcription summary", show_header=False,
                    box=None, padding=(0, 2))
    summary.add_row("✅ Transcribed", f"[green]{len(successfully_processed)}"
                                     f"[/green]")
    summary.add_row("⏭️  Skipped (already done)", f"{len(skipped)}")
    summary.add_row("❌ Failed", f"[red]{len(failed_files)}[/red]"
                    if failed_files else "0")
    summary.add_row("🕒 Total time", total_time)
    console.print()
    console.print(summary)

    if failed_files:
        console.print("\n[red]Files that failed:[/red]")
        for name, err in failed_files:
            console.print(f"  • {name}: {err}")

    console.print(
        f"\n[bold green]🏁 Done![/bold green] TXT and SRT files with speaker "
        f"labels are in [cyan]{results_folder}[/cyan]\n"
        f"📄 Full log: [cyan]{log_path}[/cyan]\n"
    )


if __name__ == "__main__":
    main()
