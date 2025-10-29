#!/bin/bash

# Скрипт для исправления Python 3.10.18 с поддержкой bz2

set -e  # Остановка при ошибке

echo "🔧 Исправление Python 3.10.18 с поддержкой bz2"
echo "=============================================="
echo ""

# Шаг 1: Установка системных библиотек
echo "📦 Шаг 1: Установка системных библиотек..."
sudo apt-get update
sudo apt-get install -y \
    libbz2-dev \
    libreadline-dev \
    libsqlite3-dev \
    libssl-dev \
    libffi-dev \
    liblzma-dev \
    zlib1g-dev \
    libncurses5-dev \
    libgdbm-dev \
    libnss3-dev

echo ""
echo "✅ Системные библиотеки установлены"
echo ""

# Шаг 2: Переустановка Python 3.10.18
echo "🐍 Шаг 2: Переустановка Python 3.10.18 через pyenv..."
echo "Удаляем старую версию..."
pyenv uninstall -f 3.10.18

echo "Устанавливаем новую версию с поддержкой всех модулей..."
pyenv install 3.10.18

echo ""
echo "✅ Python 3.10.18 переустановлен"
echo ""

# Шаг 3: Проверка bz2
echo "🧪 Шаг 3: Проверка поддержки bz2..."
python -c "import bz2; print('✅ BZ2 работает!')"

echo ""

# Шаг 4: Пересоздание виртуального окружения
echo "🔄 Шаг 4: Пересоздание виртуального окружения..."
cd /home/userroot/works/translate_meetings_to_txt

# Сохраняем список установленных пакетов
if [ -d "venv" ]; then
    echo "Сохраняем список установленных пакетов..."
    source venv/bin/activate
    pip freeze > installed_packages_backup.txt
    deactivate

    echo "Удаляем старое виртуальное окружение..."
    rm -rf venv
fi

echo "Создаем новое виртуальное окружение..."
python -m venv venv

echo "Активируем окружение..."
source venv/bin/activate

echo "Обновляем pip..."
pip install --upgrade pip

echo ""

# Шаг 5: Установка пакетов
echo "📚 Шаг 5: Установка пакетов..."
echo ""

# Сначала устанавливаем PyTorch с CUDA
echo "Устанавливаем PyTorch nightly с CUDA 12.8..."
pip install --pre torch torchvision torchaudio --index-url https://download.pytorch.org/whl/nightly/cu128

echo ""
echo "Устанавливаем остальные пакеты из requirements.txt..."
pip install -r requirements.txt

echo ""
echo "✅ Все пакеты установлены"
echo ""

# Финальная проверка
echo "🎉 ПРОВЕРКА ЗАВЕРШЕНА"
echo "===================="
echo ""
python -c "import bz2; import librosa; import torch; import torchaudio; print('✅ Все основные модули работают!')"
echo ""
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
echo ""
echo "✅ Установка завершена успешно!"
echo ""
echo "Теперь вы можете запустить скрипт:"
echo "  source venv/bin/activate"
echo "  python wavs_to_txt_with_speaker_indetification.py"
