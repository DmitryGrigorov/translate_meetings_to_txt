<div align="center">

# 🎙️ Meetings → Text

### Turn hours of meeting recordings into readable transcripts — locally, for free.

Batch-convert video/audio recordings into **TXT transcripts** and **SRT subtitles**
using OpenAI Whisper, with optional **speaker identification** and automatic
**GPU (CUDA) acceleration**.

![Python](https://img.shields.io/badge/Python-3.10%E2%80%933.12-3776AB?logo=python&logoColor=white)
![Whisper](https://img.shields.io/badge/OpenAI-Whisper-412991?logo=openai&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-CUDA%20ready-EE4C2C?logo=pytorch&logoColor=white)
![Platforms](https://img.shields.io/badge/Windows%20%7C%20Ubuntu%20%7C%20Debian%20%7C%20macOS-supported-2ea44f)
![Privacy](https://img.shields.io/badge/100%25-offline%20%26%20private-blueviolet)

**Everything runs on your machine.** No cloud, no API keys, no per-minute fees —
your recordings never leave your computer.

[Quick start](#-quick-start) •
[Installation from a clean OS](#-installation-from-a-clean-os) •
[Usage](#-usage) •
[Many recordings?](#-processing-a-large-batch-of-recordings) •
[Troubleshooting](#-troubleshooting) •
[🇷🇺 Русская версия](#-русская-версия)

</div>

---

## ✨ What it does

```mermaid
flowchart LR
    A["🎥 videos_and_records/<br/>.mp4 .mkv .mov .mp3 …"]
    B["🔊 wavs/<br/>16 kHz mono WAV"]
    C["📄 wavs/results/<br/>.txt transcripts<br/>.srt subtitles"]
    A -- "all_videos_to_wav.py" --> B
    B -- "wavs_translate_to_text.py" --> C
```

| Feature | |
|---|---|
| 🎬 **Any format in** | mp4, mkv, avi, mov, webm, mp3, m4a, aac, ogg, flac, wav… |
| 📄 **Two formats out** | timestamped `.txt` transcript + `.srt` subtitles per recording |
| 👥 **Speaker identification** | optional script labels who is speaking (voice clustering) |
| 🚀 **GPU auto-detection** | uses CUDA when available, falls back to CPU automatically |
| 🔁 **Resume-friendly** | already-processed files are skipped — safe to re-run anytime |
| 🌍 **99 languages** | Russian by default, switch with `--language en` or `auto` |
| 📊 **Modern CLI** | progress bars, per-file timing, summary tables, full `log.txt` |

<details>
<summary>🖥️ <b>What it looks like in the terminal</b> (click to expand)</summary>

```
╭─────────────────────────────────────────────╮
│ 🎙️ Step 2 — Transcribe recordings to text   │
│ 🚀 GPU — NVIDIA GeForce RTX 3060            │
│ 🧠 Model:    medium                          │
│ 🌍 Language: ru                              │
│ 📂 Input:    ./wavs                          │
╰─────────────────────────────────────────────╯
📦 Model medium loaded.

  ✅ standup_2026-07-07.wav — 🌍 ru, 🕒 4m 12s
  ✅ retro_2026-07-08.wav — 🌍 ru, 🕒 6m 03s
⠹ 🎙️ planning_2026-07-09.wav ━━━━━━━╸━━━ 2/5 0:10:15

           📋 Transcription summary
  ✅ Transcribed              5
  ⏭️  Skipped (already done)  2
  ❌ Failed                   0
  🕒 Total time               26m 40s

🏁 Done! TXT and SRT files are in wavs/results
```

</details>

---

## ⚡ Quick start

Already have Python, ffmpeg and (optionally) an NVIDIA driver installed?
Four commands and you're transcribing:

```bash
git clone https://github.com/DmitryGrigorov/translate_meetings_to_txt.git && cd translate_meetings_to_txt
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt                       # GPU users: see note below ⬇️
python check_cuda.py                                  # verify GPU is picked up
```

> 🚀 **NVIDIA GPU owners** — install the CUDA build of PyTorch **before**
> `requirements.txt` to get 5–10× faster transcription:
> ```bash
> pip install torch==2.2.0 torchaudio==2.2.0 --index-url https://download.pytorch.org/whl/cu118
> pip install -r requirements.txt
> ```

Then drop your recordings into `videos_and_records/` and run:

```bash
python all_videos_to_wav.py          # 1️⃣ recordings  → WAV
python wavs_translate_to_text.py     # 2️⃣ WAV        → TXT + SRT in wavs/results/
```

Starting from a **completely clean machine**? Follow your OS guide below. 👇

---

## 💿 Installation from a clean OS

Each guide starts from a **freshly installed system** — nothing pre-installed.

<details>
<summary>🪟 <b>Windows 10 / 11 with NVIDIA GPU (CUDA)</b></summary>

### 1. Install the base tools

Open **PowerShell as Administrator** and run:

```powershell
winget install --id Git.Git -e
winget install --id Python.Python.3.11 -e
winget install --id Gyan.FFmpeg -e
```

Close and reopen PowerShell so `git`, `python` and `ffmpeg` appear in `PATH`.

### 2. Install the NVIDIA driver

Download and install the latest **Game Ready / Studio driver** for your GPU from
[nvidia.com/drivers](https://www.nvidia.com/drivers) and reboot.
Verify it works:

```powershell
nvidia-smi
```

You should see your GPU listed. *(You do **not** need the full CUDA Toolkit —
the PyTorch wheels below bundle the CUDA runtime.)*

### 3. Get the project and set up Python

```powershell
git clone https://github.com/DmitryGrigorov/translate_meetings_to_txt.git
cd translate_meetings_to_txt
python -m venv .venv
.venv\Scripts\activate
```

### 4. Install PyTorch with CUDA, then the rest

```powershell
pip install torch==2.2.0 torchaudio==2.2.0 --index-url https://download.pytorch.org/whl/cu118
pip install -r requirements.txt
```

### 5. Verify

```powershell
python check_cuda.py
```

Expected: `🚀 CUDA — available` with your GPU name. ✅ You're ready.

</details>

<details>
<summary>🪟 <b>Windows 10 / 11 without a GPU (CPU only)</b></summary>

Same as the GPU guide, but skip the NVIDIA driver and CUDA-PyTorch steps:

```powershell
winget install --id Git.Git -e
winget install --id Python.Python.3.11 -e
winget install --id Gyan.FFmpeg -e
```

Reopen PowerShell, then:

```powershell
git clone https://github.com/DmitryGrigorov/translate_meetings_to_txt.git
cd translate_meetings_to_txt
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python check_cuda.py     # will report CPU mode — that's expected
```

💡 On CPU, keep the default `small` model. Expect roughly real-time speed
(a 1-hour meeting ≈ 1 hour of processing).

</details>

<details>
<summary>🐧 <b>Ubuntu 22.04 / 24.04 with NVIDIA GPU (CUDA)</b></summary>

### 1. Install the base tools

```bash
sudo apt update
sudo apt install -y git python3 python3-venv python3-pip ffmpeg
```

### 2. Install the NVIDIA driver

The easiest, officially supported way:

```bash
sudo ubuntu-drivers autoinstall
sudo reboot
```

After the reboot, verify:

```bash
nvidia-smi
```

You should see your GPU and driver version. *(The full CUDA Toolkit is not
required — PyTorch brings its own CUDA runtime.)*

### 3. Get the project and set up Python

```bash
git clone https://github.com/DmitryGrigorov/translate_meetings_to_txt.git
cd translate_meetings_to_txt
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Install PyTorch with CUDA, then the rest

```bash
pip install torch==2.2.0 torchaudio==2.2.0 --index-url https://download.pytorch.org/whl/cu118
pip install -r requirements.txt
```

### 5. Verify

```bash
python check_cuda.py
```

Expected: `🚀 CUDA — available` with your GPU name. ✅ You're ready.

</details>

<details>
<summary>🐧 <b>Debian 12 (CPU, or with NVIDIA GPU)</b></summary>

### 1. Install the base tools

```bash
sudo apt update
sudo apt install -y git python3 python3-venv python3-pip ffmpeg
```

### 2. (GPU only) Install the NVIDIA driver

Debian ships the driver in the `non-free` section:

```bash
sudo apt install -y software-properties-common
sudo apt-add-repository -y contrib non-free non-free-firmware
sudo apt update
sudo apt install -y nvidia-driver firmware-misc-nonfree
sudo reboot
```

Verify after reboot with `nvidia-smi`.

### 3. Project setup

```bash
git clone https://github.com/DmitryGrigorov/translate_meetings_to_txt.git
cd translate_meetings_to_txt
python3 -m venv .venv
source .venv/bin/activate
```

**With NVIDIA GPU:**

```bash
pip install torch==2.2.0 torchaudio==2.2.0 --index-url https://download.pytorch.org/whl/cu118
pip install -r requirements.txt
```

**CPU only:**

```bash
pip install -r requirements.txt
```

### 4. Verify

```bash
python check_cuda.py
```

</details>

<details>
<summary>🍎 <b>macOS (Intel & Apple Silicon)</b></summary>

> ℹ️ Macs have no NVIDIA CUDA support — transcription runs on the **CPU**.
> It works fine; just prefer the `small` model (the default on CPU) for long
> recordings.

### 1. Install Homebrew (if you don't have it)

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### 2. Install the base tools

```bash
brew install git python@3.11 ffmpeg
```

### 3. Project setup

```bash
git clone https://github.com/DmitryGrigorov/translate_meetings_to_txt.git
cd translate_meetings_to_txt
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 4. Verify

```bash
python check_cuda.py   # reports CPU mode on macOS — expected
```

💡 For a long overnight batch, prevent the Mac from sleeping:

```bash
caffeinate -i python wavs_translate_to_text.py
```

</details>

---

## 🚀 Usage

### 🐍 The right way to run: inside the virtual environment

All dependencies live in the project's `.venv` folder (created during
installation), so the scripts must be run with **that** Python — not the
system one. Two equally good ways:

**Option A — activate once per terminal session** (recommended):

```bash
cd translate_meetings_to_txt
source .venv/bin/activate        # Linux / macOS
# .venv\Scripts\activate         # Windows PowerShell / cmd

python all_videos_to_wav.py      # now plain `python` uses the venv
python wavs_translate_to_text.py
```

You'll see `(.venv)` in front of your prompt while it's active — that's how
you know you're in the right environment. Activation lasts until you close
the terminal, so you only do it once per session.

**Option B — no activation, call the venv's Python directly:**

```bash
.venv/bin/python wavs_translate_to_text.py       # Linux / macOS
.venv\Scripts\python wavs_translate_to_text.py   # Windows
```

Handy for scheduled/overnight jobs (cron, Task Scheduler) where nothing gets
"activated".

> ⚠️ If you see `ModuleNotFoundError: No module named 'whisper'` (or `rich`,
> `torch`…), you're running the system Python — activate the venv or use
> Option B.

### The two-step pipeline

```bash
# 1️⃣ Put recordings into ./videos_and_records, then convert them to WAV:
python all_videos_to_wav.py

# 2️⃣ Transcribe everything in ./wavs to TXT + SRT:
python wavs_translate_to_text.py
```

Results land in **`wavs/results/`** — one `.txt` and one `.srt` per recording,
plus a `log.txt` with the full processing report.

**`transcript.txt`** — timestamped text:

```
[00:00:03,120 - 00:00:07,940]: Okay, let's start with the sprint review.
[00:00:08,200 - 00:00:12,450]: Last week we closed twelve tickets...
```

**`transcript.srt`** — drop it next to the video and any player shows subtitles.

### 👥 With speaker identification

Want to know *who* said what? Use the enhanced script instead of step 2:

```bash
python wavs_to_txt_with_speaker_indetification.py
```

```
[00:00:03,120 - 00:00:07,940] Speaker 1: Okay, let's start with the sprint review.
[00:00:08,200 - 00:00:12,450] Speaker 2: Last week we closed twelve tickets...
```

Speakers are detected automatically by clustering voice embeddings
(Resemblyzer + DBSCAN) — no training or samples needed.

### ⚙️ Options

All options work on both transcription scripts:

| Option | Default | Description |
|---|---|---|
| `--model` | `auto` | `tiny` `base` `small` `medium` `large-v3`; `auto` = `medium` on GPU, `small` on CPU |
| `--language` | `ru` | language code (`en`, `de`, `fr`, …) or `auto` to detect per file |
| `-i, --input` | `./wavs` | folder with recordings |
| `--force` | off | re-process files that already have results |

Set your defaults once in a `.env` file (copy [`.env.example`](.env.example)):

```env
WHISPER_MODEL=auto
LANGUAGE=ru
```

### 🧠 Choosing a model

| Model | VRAM needed | Speed | Quality | When to use |
|---|---|---|---|---|
| `tiny` | ~1 GB | ⚡⚡⚡⚡ | ★★☆☆☆ | quick drafts |
| `small` | ~2 GB | ⚡⚡⚡ | ★★★☆☆ | **CPU default** — good balance |
| `medium` | ~5 GB | ⚡⚡ | ★★★★☆ | **GPU default** — great for meetings |
| `large-v3` | ~10 GB | ⚡ | ★★★★★ | maximum accuracy, big GPUs |

---

## 📚 Processing a large batch of recordings

This tool was built for the "I have 40 meeting recordings" situation:

- 🔁 **Safe to interrupt and re-run.** Finished files are skipped automatically,
  so if the run stops at file 23/40, just start the script again — it continues
  from file 24. Use `--force` only when you want to redo everything.
- 🌙 **Run it overnight.** Keep the machine awake:
  macOS — `caffeinate -i python wavs_translate_to_text.py`;
  Windows — set *Power & sleep → Sleep → Never* for the night;
  Linux — `systemd-inhibit python wavs_translate_to_text.py`.
- 🚀 **GPU is a 5–10× difference.** A 1-hour meeting takes ~6–10 minutes on a
  mid-range NVIDIA GPU (`medium`) vs. ~an hour on CPU (`small`). For a big
  archive, CUDA setup pays for itself immediately.
- 📊 **Check `wavs/results/log.txt`** after a long run — it records every file,
  detected language, timing, and any errors with full details.
- 💾 **Disk space:** WAV files are ~110 MB per hour of audio; make sure the
  drive has room before converting a large archive.

---

## 🧰 Project files

| File | Purpose |
|---|---|
| [`all_videos_to_wav.py`](all_videos_to_wav.py) | Step 1 — convert any video/audio to 16 kHz mono WAV |
| [`wavs_translate_to_text.py`](wavs_translate_to_text.py) | Step 2 — transcribe WAVs to TXT + SRT |
| [`wavs_to_txt_with_speaker_indetification.py`](wavs_to_txt_with_speaker_indetification.py) | Step 2 alternative — transcription **with speaker labels** |
| [`check_cuda.py`](check_cuda.py) | Verify GPU/CUDA setup before a long run |
| [`.env.example`](.env.example) | Template for default model & language settings |

---

## 🩺 Troubleshooting

<details>
<summary><b>❌ <code>check_cuda.py</code> says CUDA is not available, but I have an NVIDIA GPU</b></summary>

1. Verify the driver: run `nvidia-smi`. If it fails, (re)install the NVIDIA
   driver for your OS (see the clean-OS guides above) and reboot.
2. You probably have the **CPU build** of PyTorch. Reinstall the CUDA build:

   ```bash
   pip uninstall torch torchaudio -y
   pip install torch==2.2.0 torchaudio==2.2.0 --index-url https://download.pytorch.org/whl/cu118
   ```
3. Run `python check_cuda.py` again.

</details>

<details>
<summary><b>❌ "ffmpeg was not found"</b></summary>

- **Windows:** `winget install --id Gyan.FFmpeg -e`, then **reopen** the terminal.
- **Ubuntu/Debian:** `sudo apt install -y ffmpeg`
- **macOS:** `brew install ffmpeg`

</details>

<details>
<summary><b>❌ CUDA out of memory during transcription</b></summary>

Your GPU doesn't have enough VRAM for the current model. Use a smaller one:

```bash
python wavs_translate_to_text.py --model small
```

See the [model table](#-choosing-a-model) for VRAM requirements.

</details>

<details>
<summary><b>🐌 Transcription is very slow</b></summary>

- On **CPU** this is expected — roughly real-time with the `small` model.
  If you have an NVIDIA GPU, set up CUDA (guides above) for a 5–10× speedup.
- The **first run** downloads the model (up to ~3 GB for `large-v3`) — that's
  a one-time cost.

</details>

<details>
<summary><b>🌍 Transcript is in the wrong language / gibberish</b></summary>

The default language is Russian (`ru`). For other languages:

```bash
python wavs_translate_to_text.py --language en     # or de, fr, es, ...
python wavs_translate_to_text.py --language auto   # detect per file
```

Or set `LANGUAGE=...` in `.env` permanently.

</details>

---

<a name="-русская-версия"></a>

## 🇷🇺 Русская версия

<details>
<summary><b>Развернуть описание на русском</b></summary>

### 🎙️ Meetings → Text — записи встреч в текст, локально и бесплатно

Пакетное преобразование видео- и аудиозаписей встреч в **текстовые
расшифровки (TXT)** и **субтитры (SRT)** с помощью OpenAI Whisper.
Опционально — **определение спикеров**. Всё работает **локально**: без
облака, API-ключей и оплаты за минуты.

### ⚡ Быстрый старт

```bash
git clone https://github.com/DmitryGrigorov/translate_meetings_to_txt.git && cd translate_meetings_to_txt
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python check_cuda.py
```

> 🚀 **Владельцам NVIDIA GPU** — сначала установите CUDA-сборку PyTorch
> (транскрибация будет в 5–10 раз быстрее):
> ```bash
> pip install torch==2.2.0 torchaudio==2.2.0 --index-url https://download.pytorch.org/whl/cu118
> pip install -r requirements.txt
> ```

Затем положите записи в `videos_and_records/` и запустите:

```bash
python all_videos_to_wav.py          # 1️⃣ записи → WAV
python wavs_translate_to_text.py     # 2️⃣ WAV   → TXT + SRT в wavs/results/
```

Нужны имена спикеров? Вместо второго шага:

```bash
python wavs_to_txt_with_speaker_indetification.py
```

### 🐍 Как правильно запускать

Все зависимости живут в виртуальном окружении `.venv`, поэтому скрипты нужно
запускать именно его Python'ом. В каждой новой сессии терминала активируйте
окружение один раз:

```bash
source .venv/bin/activate        # Linux / macOS
# .venv\Scripts\activate         # Windows
```

Признак успеха — префикс `(.venv)` в приглашении терминала. Либо без
активации вызывайте venv-Python напрямую (удобно для ночных/плановых
запусков):

```bash
.venv/bin/python wavs_translate_to_text.py       # Linux / macOS
.venv\Scripts\python wavs_translate_to_text.py   # Windows
```

> ⚠️ Ошибка `ModuleNotFoundError: No module named 'whisper'` означает, что
> запущен системный Python — активируйте окружение.

### 💿 Установка с чистой ОС

**Windows 10/11 (PowerShell от администратора):**

```powershell
winget install --id Git.Git -e
winget install --id Python.Python.3.11 -e
winget install --id Gyan.FFmpeg -e
```

Для GPU: установите свежий драйвер NVIDIA с
[nvidia.com/drivers](https://www.nvidia.com/drivers), перезагрузитесь,
проверьте командой `nvidia-smi`. Полный CUDA Toolkit **не нужен** —
PyTorch несёт CUDA-рантайм с собой.

**Ubuntu 22.04/24.04:**

```bash
sudo apt update
sudo apt install -y git python3 python3-venv python3-pip ffmpeg
# для GPU:
sudo ubuntu-drivers autoinstall && sudo reboot
```

**Debian 12 (GPU-драйвер из non-free):**

```bash
sudo apt install -y git python3 python3-venv python3-pip ffmpeg
sudo apt-add-repository -y contrib non-free non-free-firmware
sudo apt update && sudo apt install -y nvidia-driver firmware-misc-nonfree
sudo reboot
```

**macOS (CUDA нет, работает на CPU):**

```bash
brew install git python@3.11 ffmpeg
```

### ⚙️ Настройки

| Опция | По умолчанию | Описание |
|---|---|---|
| `--model` | `auto` | `tiny` `base` `small` `medium` `large-v3`; `auto` = `medium` на GPU, `small` на CPU |
| `--language` | `ru` | код языка (`en`, `de`, …) или `auto` — автоопределение |
| `-i, --input` | `./wavs` | папка с записями |
| `--force` | выкл. | переобработать файлы, у которых уже есть результат |

Значения по умолчанию можно задать в `.env` (см. `.env.example`).

### 📚 Обработка большого количества записей

- 🔁 **Можно прерывать и перезапускать** — готовые файлы пропускаются
  автоматически, обработка продолжится с места остановки.
- 🌙 **Запускайте на ночь**, отключив сон компьютера
  (macOS: `caffeinate -i python wavs_translate_to_text.py`).
- 🚀 **GPU ускоряет в 5–10 раз**: час записи ≈ 6–10 минут на средней
  видеокарте NVIDIA против ~часа на CPU.
- 📊 Полный отчёт по каждому файлу — в `wavs/results/log.txt`.

### 🩺 Если CUDA не определяется

```bash
pip uninstall torch torchaudio -y
pip install torch==2.2.0 torchaudio==2.2.0 --index-url https://download.pytorch.org/whl/cu118
python check_cuda.py
```

Также убедитесь, что установлен драйвер NVIDIA (`nvidia-smi`).

</details>

---

<div align="center">

Made with 🎙️ + 🤖 — [OpenAI Whisper](https://github.com/openai/whisper) ·
[Resemblyzer](https://github.com/resemble-ai/Resemblyzer) ·
[Rich](https://github.com/Textualize/rich)

</div>
