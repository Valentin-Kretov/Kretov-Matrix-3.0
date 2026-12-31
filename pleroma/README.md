![PLEROMA-27 Ω](assets/banner.svg)

**31.12.2026 · [Последний научный аудит](https://valentin-kretov.github.io/Kretov-Matrix-3.0/audit-ru.html) · [Latest research audit](https://valentin-kretov.github.io/Kretov-Matrix-3.0/audit-en.html)**

# PLEROMA-27 Ω · CPU inference engine v13.1

![AGPL-3.0](https://img.shields.io/badge/license-AGPL--3.0-604bff) ![C++20](https://img.shields.io/badge/C%2B%2B-20-14728c) ![Zero-Multiplication Base-243 LUT](https://img.shields.io/badge/Base--243-LUT_dot_0_MUL-117668) ![135847 tok/s CPU](https://img.shields.io/badge/v13.1-135847_tok%2Fs_CPU-09666d) ![10M+ Context](https://img.shields.io/badge/context-10M%2B-3452a3) ![24.5 MB RAM](https://img.shields.io/badge/BPE_ID-24.5_MB_RAM-6341a8)

**[↓ Выбрать сборку](#быстрый-запуск) · [Live Demo](https://valentin-kretov.github.io/Kretov-Matrix-3.0/pleroma/docs/) · [GitHub Releases](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/releases/tag/v13.1.0) · [Архив Matrix 3.0](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/tree/legacy-v1)**

Локальный CPU-движок Валентина Кретова. Пакетное декодирование, числовой поиск по длинному контексту, символьная проверка и PWA. Языковые веса занимают 1 467 934 байта. Для индекса, Python и тестов нужны дополнительные файлы.

## Быстрый запуск

Распакуйте архив целиком. Откроется http://127.0.0.1:8080/. Первичная установка зависимостей может запросить интернет и права администратора. Остановите сервер клавишами Ctrl+C.

|Система|Действие|
|---|---|
|[Windows 11 x64](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/releases/download/v13.1.0/PLEROMA-windows-wsl2.zip)|START_WINDOWS.bat в WSL2 с Ubuntu. Если WSL отсутствует, выполните wsl --install -d Ubuntu и завершите настройку Ubuntu.|
|[macOS · Apple Silicon](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/releases/download/v13.1.0/PLEROMA-macos-arm64.zip)|START_MAC.command. Требуются Command Line Tools и Homebrew для json-c.|
|[Linux ARM64](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/releases/download/v13.1.0/PLEROMA-linux-arm64.zip)|`bash START_LINUX_MAC.sh` на aarch64.|
|[Linux x64](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/releases/download/v13.1.0/PLEROMA-linux-x64.zip)|bash START_LINUX_MAC.sh в Ubuntu или Debian, CPU x86-64-v3.|
|[Android](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/releases/download/v13.1.0/PLEROMA-27-Omega-v13.1-Release.zip)|В домашнем каталоге Termux выполните bash START_ANDROID_TERMUX.sh.|
|[iOS](https://valentin-kretov.github.io/Kretov-Matrix-3.0/pleroma/docs/)|В Safari выберите «Поделиться» → «На экран Домой». Браузерная демонстрация без нативного C++.|

[Полный комплект исходников и тестов](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/releases/download/v13.1.0/PLEROMA-27-Omega-v13.1-Release.zip) · [SHA-256](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/releases/download/v13.1.0/SHA256SUMS.txt)

Для Intel Mac и x64 без x86-64-v3 выберите исходники. На macOS для сборки нужны Xcode Command Line Tools и Homebrew. На Linux проверьте архитектуру командой `uname -m`. Для проверки ZIP сравните вывод `sha256sum PLEROMA-*.zip` (macOS — `shasum -a 256 PLEROMA-*.zip`) с SHA-256 релиза.

## Архитектура и ограничения

Base-243 хранит пять тритов в байте. В LUT dot маски SIMD заменяют умножения. Остальные этапы используют арифметику FP32. 720° Dirac Ring State отмечает накопление, инверсию и очистку голосов. E₈ + INT8 + MaxSim последовательно сужают числовой поиск. JIT Micro-Brain решает Ridge на 64 фрагментах и квантует адаптер методом GPTQ. На EPYC 9V74 историческая медиана v13.0 равна 192 525 ток/с на 256 жадных шагах. В контрольной серии v13.1 получено 135 847 ток/с. RSS измерен для готовых ID без токенизации и браузера.

| Модель | Контекст | Выдача |
|---|---|---|
| Transformer | Внимание по истории | По одному шагу с KV-кэшем |
| Llama | Авторегрессионный Transformer | Возможны GQA и спекулятивная выдача |
| RWKV | Рекуррентное состояние | Последовательные обновления |
| PLEROMA-27 | Префиксы, рекуррентный блок и индекс | До 16 ID в пакете, точная проверка по шагам |

Сравнение описывает типичные реализации. Независимого теста на одинаковом оборудовании и при равном качестве для всех четырёх архитектур здесь нет.

## Десять направлений применения

1. **Edge AI без GPU.** На ноутбуке разберите запрос локально. На Android запускайте сервер через Termux, на iOS доступна демонстрация PWA.

2. **Личная память.** Потоковый индекс обрабатывает числовые факты и переопределения переменных. Для 10,48 млн входных ID измерен расход памяти. Полное запоминание документа не гарантируется.

3. **Сравнение научных гипотез.** Разделите наблюдения и модели, проверьте числовой баланс и противоречия без этапа RLHF. Высокое согласие голосов не подтверждает истинность.

4. **Аудит монорепозитория.** Передавайте извлечённые параметры и связи в numeric или SAT. Для полного аудита кода потребуются парсер и независимое ревью.

5. **Робототехника и БПЛА.** Сопоставляйте журналы датчиков с ограничениями в симуляторе. Жёсткие сроки и безопасность управления не сертифицированы.

6. **Корпоративный контур.** Локальный сервер слушает loopback. Не отправляйте документы в веб-сборщик. Защита хоста и контроль доступа остаются задачей администратора.

7. **Встраивание через C ABI.** Подключите pocket.h и откройте индекс через pl_open. Интерфейс предоставляет локальный поиск и расчёт, языковой сервер поставляется отдельно.

8. **Обмен E₈.** Перенесите проверенные сигнатуры между доверенными узлами в двух рамках по 64 байта. SHA-256 проверяет целостность. Для P2P нужны транспорт и аутентификация.

9. **FPGA и ASIC.** Используйте lut.hpp как эталон логики масок и сумм. Аппаратный прототип и измерения энергопотребления пока отсутствуют.

10. **Полевой справочник.** Загрузите проверенные инструкции для экспедиции, инженерной или медицинской команды. Контроль специалиста обязателен, клиническая точность не оценивалась.
 
## Воспроизводимость

Сначала выполните python restore.py для восстановления больших двоичных файлов из частей, затем установите зависимости requirements.txt. Полный набор на Linux запускается командой bash run.sh. Профиль AVX-512 требует VBMI и VPOPCNTDQ. Сведения о сборке под ARM, локальном API, голосе и тестах приведены в [руководстве](GUIDE.md).

[Повторный прогон 13.1](QA.md) · [Отчёт 13.0](REPORT.md) · [Журналы](results/) · [Технический архив Matrix](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/tree/legacy-v1)

## Лицензия

Код PLEROMA v13.1 распространяется по [AGPL-3.0-only](LICENSE). Условия сторонних компонентов и материалов PyTorch сохранены в [PYTORCH-LICENSE](PYTORCH-LICENSE). Для старых материалов Matrix действуют их собственные условия. Коммерческое использование разрешено. Раздел 13 регулирует предложение соответствующего исходного кода пользователям модифицированной программы по сети. Лицензия не требует автоматически открыть все продукты компании.
