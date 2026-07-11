"""Check whether your system is ready for GPU-accelerated transcription.

Run this before processing a large batch of recordings:

    python check_cuda.py
"""

import platform

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()


def main():
    console.print()
    console.print(Panel.fit(
        "[bold]🔍 Environment check[/bold] — GPU / CUDA readiness",
        border_style="cyan",
    ))

    try:
        import torch
    except ImportError:
        console.print(
            "\n[bold red]❌ PyTorch is not installed.[/bold red]\n\n"
            "Install it first (see README for the command matching "
            "your OS and GPU),\nthen run this script again.\n"
        )
        raise SystemExit(1)

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_row("🐍 Python", platform.python_version())
    table.add_row("🔥 PyTorch", torch.__version__)
    table.add_row("💻 OS", f"{platform.system()} {platform.release()}")

    if torch.cuda.is_available():
        gpu_name = torch.cuda.get_device_name(0)
        vram_gb = torch.cuda.get_device_properties(0).total_memory / 1024**3
        table.add_row("🚀 CUDA", f"[bold green]available[/bold green] "
                                 f"(toolkit {torch.version.cuda})")
        table.add_row("🎮 GPU", gpu_name)
        table.add_row("📊 VRAM", f"{vram_gb:.1f} GB")
        console.print(table)
        console.print(
            "\n[bold green]✅ You are ready for GPU transcription![/bold green]"
            "\nWhisper will automatically use the [bold]medium[/bold] model "
            "on this machine.\n"
        )
    else:
        table.add_row("🚀 CUDA", "[bold red]not available[/bold red]")
        console.print(table)

        if platform.system() == "Darwin":
            console.print(
                "\n[yellow]ℹ️  macOS has no NVIDIA CUDA support — this is "
                "expected.[/yellow]\nTranscription will run on the CPU. "
                "Prefer the [bold]small[/bold] model for long recordings.\n"
            )
        else:
            console.print(Panel(
                "CUDA was not detected. Transcription will fall back to the "
                "CPU (much slower).\n\n"
                "[bold]If you have an NVIDIA GPU[/bold], reinstall PyTorch "
                "with CUDA support:\n\n"
                "  pip uninstall torch torchaudio -y\n"
                "  pip install torch torchaudio "
                "--index-url https://download.pytorch.org/whl/cu118\n\n"
                "Also make sure the NVIDIA driver is installed "
                "(run [bold]nvidia-smi[/bold] to verify).\n"
                "See the README → Troubleshooting section for details.",
                title="⚠️  How to enable GPU acceleration",
                border_style="yellow",
            ))


if __name__ == "__main__":
    main()
