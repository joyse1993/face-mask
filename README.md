# Face Mask

Реалистичные маски поверх лица в реальном времени. Полностью скрывает голову — лицо, волосы, уши.

Работает с **Telegram**, **Discord**, **Zoom** через виртуальную камеру.

## Маски

| # | Маска | Описание |
|---|-------|----------|
| 1 | Anonymous | Маска Guy Fawkes |
| 2 | Smiley | Жёлтый смайл с улыбкой |
| 3 | Skull | Череп |
| 4 | Robot | Киберпанк робот |
| 5 | Demon | Демон с рогами и клыками |

## Установка

```bash
# Клонируй репозиторий
git clone https://github.com/joyse1993/face-mask.git
cd face-mask

# Нужен Python 3.12
brew install python@3.12

# Создай виртуальное окружение и установи зависимости
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Запуск

```bash
bash run.sh
```

## Управление

- **Клик мышкой** по окну — следующая маска
- **1-5** в терминале — выбрать маску
- **n** / **Enter** — следующая
- **q** — выход

## Виртуальная камера (Telegram / Discord)

Для работы через виртуальную камеру нужен [OBS Studio](https://obsproject.com/):

```bash
brew install --cask obs
```

1. Открой OBS → нажми "Start Virtual Camera"
2. Разреши System Extension в настройках macOS
3. Перезагрузи Mac
4. Запусти `bash run.sh` — виртуальная камера подключится автоматически
5. В Telegram/Discord выбери камеру "OBS Virtual Camera"

## Технологии

- OpenCV — захват камеры и обработка видео
- MediaPipe — детекция лица в реальном времени
- pyvirtualcam — вывод в виртуальную камеру
