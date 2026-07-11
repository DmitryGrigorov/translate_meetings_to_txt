"""Convert every video/audio recording into 16 kHz mono WAV, ready for Whisper.

Usage:
    python all_videos_to_wav.py                 # ./videos_and_records -> ./wavs
    python all_videos_to_wav.py -i ./my_videos -o ./wavs
    python all_videos_to_wav.py --force         # re-convert existing WAVs
"""

import argparse
import shutil
import subprocess
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.progress import (BarColumn, MofNCompleteColumn, Progress,
                           SpinnerColumn, TextColumn, TimeElapsedColumn)
from rich.table import Table

SUPPORTED_EXTENSIONS = (
    ".mp4", ".avi", ".mov", ".mkv", ".aac", ".mp3",
    ".ogg", ".flv", ".wmv", ".webm", ".m4a",
)

console = Console()


def parse_args():
    parser = argparse.ArgumentParser(
        description="Convert video/audio recordings to 16 kHz mono WAV files."
    )
    parser.add_argument("-i", "--input", default="./videos_and_records",
                        help="folder with source recordings "
                             "(default: ./videos_and_records)")
    parser.add_argument("-o", "--output", default="./wavs",
                        help="folder for the WAV files (default: ./wavs)")
    parser.add_argument("--force", action="store_true",
                        help="re-convert files even if the WAV already exists")
    return parser.parse_args()


def convert(input_path: Path, output_path: Path) -> bool:
    cmd = [
        "ffmpeg", "-y",
        "-i", str(input_path),
        "-ar", "16000",
        "-ac", "1",
        str(output_path),
    ]
    result = subprocess.run(cmd, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL)
    return result.returncode == 0


def main():
    args = parse_args()
    input_folder = Path(args.input)
    output_folder = Path(args.output)

    console.print()
    console.print(Panel.fit(
        f"[bold]🎬 Step 1 — Convert recordings to WAV[/bold]\n"
        f"📂 Input:  [cyan]{input_folder}[/cyan]\n"
        f"📁 Output: [cyan]{output_folder}[/cyan]",
        border_style="cyan",
    ))

    if shutil.which("ffmpeg") is None:
        console.print(
            "\n[bold red]❌ ffmpeg was not found on this system.[/bold red]\n"
            "Install it first — see the README → Installation section "
            "for your OS.\n"
        )
        raise SystemExit(1)

    if not input_folder.is_dir():
        input_folder.mkdir(parents=True, exist_ok=True)
        console.print(
            f"\n[yellow]📂 The folder [bold]{input_folder}[/bold] was just "
            f"created and is empty.[/yellow]\n"
            "Put your meeting recordings there and run this script again.\n"
        )
        raise SystemExit(0)

    output_folder.mkdir(parents=True, exist_ok=True)

    media_files = sorted(
        f for f in input_folder.iterdir()
        if f.suffix.lower() in SUPPORTED_EXTENSIONS
    )

    if not media_files:
        console.print(
            f"\n[yellow]🤷 No supported recordings found in "
            f"[bold]{input_folder}[/bold].[/yellow]\n"
            f"Supported formats: {', '.join(SUPPORTED_EXTENSIONS)}\n"
        )
        raise SystemExit(0)

    converted, skipped, failed = [], [], []

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        MofNCompleteColumn(),
        TimeElapsedColumn(),
        console=console,
    ) as progress:
        task = progress.add_task("Converting…", total=len(media_files))

        for media_file in media_files:
            wav_path = output_folder / (media_file.stem + ".wav")
            progress.update(task, description=f"🎬 {media_file.name}")

            if wav_path.exists() and not args.force:
                skipped.append(media_file.name)
            elif convert(media_file, wav_path):
                converted.append(media_file.name)
            else:
                failed.append(media_file.name)
                progress.console.print(
                    f"  [red]❌ Failed to convert {media_file.name}[/red]"
                )

            progress.advance(task)

    summary = Table(title="📋 Conversion summary", show_header=False,
                    box=None, padding=(0, 2))
    summary.add_row("✅ Converted", f"[green]{len(converted)}[/green]")
    summary.add_row("⏭️  Skipped (already done)", f"{len(skipped)}")
    summary.add_row("❌ Failed", f"[red]{len(failed)}[/red]"
                    if failed else "0")
    console.print()
    console.print(summary)

    if failed:
        console.print("\n[red]Files that failed:[/red]")
        for name in failed:
            console.print(f"  • {name}")

    console.print(
        f"\n[bold green]🏁 Done![/bold green] WAV files are in "
        f"[cyan]{output_folder}[/cyan] — next step:\n"
        "   [bold]python wavs_translate_to_text.py[/bold]\n"
    )


if __name__ == "__main__":
    main()
