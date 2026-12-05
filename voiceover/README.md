# voiceover — выразительная озвучка сценариев (Fish Audio)

```bash
export FISH_API_KEY=...          # ключ Fish Audio (в репозиторий не кладём)
python3 scripts/voiceover.py script.txt out.mp3 --voice Sawyer            # выразительно (по умолчанию)
python3 scripts/voiceover.py script.txt out.mp3 --mode plain              # обычная озвучка, без режиссуры
python3 scripts/voiceover.py script.txt --dry-run                         # посмотреть, что уйдёт в TTS
python3 -m unittest tests.test_voiceover -v
```

- Теги вручную не нужны. «Режиссёр» (эвристика или LLM при `ANTHROPIC_API_KEY`) возвращает только указания
  по номерам предложений; текст собирается из оригинала и проверяется (`annotate.verify`).
- Заголовки сцен и название ролика не озвучиваются.
- Модель `--model auto`: drama-3 → s3-pro → s3-pro-free (откат при 402 «нет баланса»).
- Голос: имя («Sawyer») ищется через API, либо передайте ID.
- Движки: `engines.register_engine(name, Engine)`; сейчас есть `fish`.
