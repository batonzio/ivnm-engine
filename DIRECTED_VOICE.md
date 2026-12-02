# Режиссёрская озвучка в GitHub Actions

Модель Qwen3-TTS 1.7B VoiceDesign синтезирует речь прямо на CPU GitHub-hosted runner. Скачивание открытых весов, FFmpeg и проверка текста выполняются в задании. Секреты и подписка на TTS не нужны. Для стандартного runner публичного репозитория GitHub не списывает платные минуты. Действуют технические ограничения задания и срока хранения артефактов.

## Вход и запуск

- Сценарий хранится в `production/examples/`. Образец находится в [directed-voice.md](production/examples/directed-voice.md).
- `direction` в блоке задаёт общую подачу, а `direction` у реплики уточняет интонацию и акцентирование. Текст реплики берётся из `text`. Для указаний в образце используется английский.
- Используйте `qwen_uk_female`, `qwen_uk_male`, `qwen_ca_female` и `qwen_ca_male`. Это четыре синтетических кандидата. Акцент, устойчивость тембра и убедительность подачи проверяются на слух. VoiceDesign генерирует голос из описания для каждой реплики.
- Задание запущено push в ветке `directed-voice-actions`. После добавления workflow в основную ветку ручной запуск доступен через **Actions → Directed voice MP3 and HTML bundle → Run workflow**. Параметр `script` принимает имя открытого Markdown-файла из `production/examples/`.

## Архив

Скачайте артефакт **directed-voice** и извлеките `directed-voice.zip`. Откройте `index.html` для локального прослушивания. В `audio/` лежат цельные дорожки и отдельные реплики. `audio-map.preview.json` содержит `lesson`, `slide`, относительные пути и SHA-256. При добавлении дорожек в презентацию используйте эту карту. Пайплайн выдаёт материалы для предпросмотра, а техническая проверка текста и сигнала сохраняется в `qa-report.json`. Для проверки сбоя используйте `directed-voice-diagnostics`.

## Выбор модели

| Модель | Применение |
|---|---|
| Qwen3-TTS 1.7B VoiceDesign | Выбрана для проверки свободной режиссуры и четырёх голосов из описания. |
| VoxCPM2 | Поддерживает текстовую режиссуру, но её звук ранее был отклонён на прослушивании IVNM. |
| CosyVoice 3 | Возможная следующая проба, если потребуется привязка режиссуры к постоянному голосовому референсу. |
| Pocket TTS / Chatterbox Turbo / KittenTTS | Ранее подключённые варианты. Для заданий с режиссурой свободным текстом у текущих адаптеров нет нативного управления. |
| Kokoro / Piper | Лёгкие CPU-варианты для чтения с предустановленным голосом. |
| MOSS-TTS | Семейство, включая отдельные модели для голосов, диалогов и CPU. |

[Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) · [VoxCPM](https://github.com/OpenBMB/VoxCPM) · [CosyVoice](https://github.com/FunAudioLLM/CosyVoice) · [MOSS-TTS](https://github.com/OpenMOSS/MOSS-TTS) · [GitHub-hosted runners](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)
