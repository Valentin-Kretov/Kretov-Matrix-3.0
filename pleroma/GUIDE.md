# PLEROMA-27 Ω v13.0 · Руководство

Развитие v12 с переносимыми ядрами, локальным классификатором, файловым индексом и веб-клиентом. Рабочий каталог во всех примерах — корень распакованного архива. Проверьте SHA256SUMS до запуска. Тестовые журналы затем перезаписываются. Веса и демонстрационная база уже собраны.

## Linux x86-64

Проверенная среда использует GCC 14.2, C++20, libjson-c.so.5, Python 3.12 и libseccomp.so.2. Для основных функций JIT без HTTP не требуются json-c, PyTorch или Python. Понадобится компилятор, поддерживающий C++20. Для сервера на Debian установите libjson-c-dev, libseccomp2, libssl-dev и binutils. В macOS и Termux интерактивный режим solve отключён, так как он требует Linux seccomp. Не устанавливайте сервер в публичную сеть.

```bash
sha256sum -c SHA256SUMS
bash run.sh serve 8080
```

В браузере того же устройства откройте http://127.0.0.1:8080/. Для установки используйте меню браузера, если доступна установка PWA. Сервер привязан к loopback. Установка клиента не устанавливает исполняемую часть. После перезапуска устройства запустите сервер повторно. Для вычислений не требуется интернет.

Для сборки и запуска из терминала без веб-сервера

```bash
source flags.sh
"$CXX" $CXXFLAGS pocket.cpp -o pocket
printf 'кинетическая энергия масса скорость x=2 y=3\n' | ./pocket
printf 'a=1; a->b; b+c=0\n' | ./pocket sat
printf 'a=1; a->b; b=-1\n' | ./pocket sat
```

По умолчанию flags.sh использует -march=native. Для явного выбора задайте BACKEND=avx2, avx512, scalar, neon или emu перед командой bash run.sh. Профиль avx512 для эталонного замера включает VBMI, VPOPCNTDQ, VNNI, BW и AVX2. При сборке native на машине с AVX-512F и VPOPCNTDQ без VNNI используется альтернативное целочисленное ядро. Нельзя переносить бинарник с -march=native на процессор без этих инструкций. Профиль emu реализует семантику нескольких NEON-интринсиков обычным C++.

## Полная проверка

```bash
python -m pip install -r requirements.txt
bash run.sh
CLIENT_TEST=1 SUITE=1 bash run.sh
bash abi.sh
```

Основная среда тестов — Linux x86-64 с Python 3.12. Команда bash run.sh использует готовые данные, проверяет корректность, запускает стресс-тест, проверяет доступные SIMD-профили и выполняет ASan/UBSan. Многократная компиляция занимает несколько минут. Для теста клиента нужен Node.js 18+, для BROWSER_TEST=1 дополнительно Playwright и Chromium. Освободите порты 8080, 18073, 18078, 18079. В режиме SUITE=0 пропускаются длительные проверки. Если обе конфигурации x86 недоступны, report.py использует оставленные журналы производительности. Парная серия всегда читается с диска. Файл REPORT.md фиксирует исходное измерение, новые таблицы записываются в results/tables.md.

- bash paired.sh /путь/к/распакованной/v12 использует оригинальную v12 и меняет только длину замера с 32 до 256. Запускайте на процессоре с профилем avx512. Затем выполните python report.py.
- bash inspect.sh проверяет объектный код LUT на x86. Отдельно LSAN=1 bash san_ring.sh включает LeakSanitizer на совместимом Linux.
- bash run.sh train пересоздаёт промежуточные веса и упаковывает модель v13, демонстрационный TSV, затем индекс. При изменении TSV вручную не запускайте train.
- bash cross.sh сравнивает бинарные потоки каждого доступного профиля с эталоном на байтовое равенство. На macOS для sha256sum нужен GNU coreutils.
- bash multi.sh пересобирает два профиля x86 и повторяет замеры. bash capacity.sh проверяет mmap. bash client.sh тестирует сервер и клиентский JS с подставным Canvas. bash san.sh работает на Linux.
- bash build.sh собирает инструменты без запуска тестов. При работе на новом процессоре сначала выполните ./pocket build. Это исключает различия в вычислении проекций при смене стандартной библиотеки.
- Python-тренеры и контрольные модели используют зависимости requirements.txt. Поставленный PyTorch-корпус из трёх раздельных групп файлов сопровождается PYTORCH-LICENSE и results/manifest.txt.

## macOS и Apple Silicon

Нужны Xcode Command Line Tools, актуальный Apple Clang с libc++ C++20, для HTTP также json-c и Python, доступный по имени python. Сначала соберите CLI без сторонних библиотек.

```bash
clang++ -std=c++20 -O3 -Wall -Wextra -Werror -ffp-contract=off -arch arm64 pocket.cpp -o pocket
./pocket build
printf 'kinetic energy x=2 y=3' | ./pocket
brew install json-c
export LIBRARY_PATH="$(brew --prefix json-c)/lib:${LIBRARY_PATH:-}"
CXX=clang++ BACKEND=neon bash run.sh serve 8080
```

Для библиотеки под iOS используйте CMake и генератор Xcode. Подключите статическую библиотеку и pocket.h к приложению. Добавьте data/crystal.bin в Bundle и передайте реальный путь локального файла в pl_open. Для Simulator нужна отдельная сборка. Проект не содержит подписанного приложения или IPA.

```bash
cmake -S . -B ios -G Xcode -DCMAKE_SYSTEM_NAME=iOS -DCMAKE_OSX_ARCHITECTURES=arm64 -DCMAKE_OSX_SYSROOT=iphoneos -DCMAKE_OSX_DEPLOYMENT_TARGET=16.0
cmake --build ios --config Release --target pleroma_mobile
```

## Android

В Termux на ARM64 распакуйте проект в домашний каталог Termux с разрешением на запуск программ. Не запускайте ELF из общей памяти телефона.

```bash
pkg install clang python json-c openssl
clang++ -std=c++20 -O3 -Wall -Wextra -Werror -ffp-contract=off -march=armv8-a+simd pocket.cpp -o pocket
./pocket build
printf 'electric circuit power x=12 y=3' | ./pocket
CXX=clang++ BACKEND=neon bash run.sh serve 8080
```

Для NDK задайте ANDROID_NDK_HOME и используйте официальный toolchain. Поставьте CMake и Ninja на машине сборки.

```bash
cmake -S . -B android64 -G Ninja -DCMAKE_TOOLCHAIN_FILE="$ANDROID_NDK_HOME/build/cmake/android.toolchain.cmake" -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-28 -DBUILD_SHARED_LIBS=ON -DCMAKE_BUILD_TYPE=Release
cmake --build android64 --target pleroma_mobile pocket
```

Включите libpleroma_mobile.so в приложение через собственную JNI/FFI-обвязку. Скопируйте индекс из assets в файл внутреннего хранилища до вызова pl_open. C ABI не запускает сервер и не загружает языковые веса. Пример ABI в abi_test.py. Получите требуемую длину pl_ask с нулевой ёмкостью, затем повторите вызов с достаточным UTF-8 буфером. Ноль означает ошибку. Закройте отображение через pl_close. CMake собирает также bench для проверки общего ядра. Нативные сборки Apple и Android в поставленной среде не проверены.

## HTTP и данные

```bash
curl -N http://127.0.0.1:8080/v1/chat/completions -H 'Content-Type: application/json' -d '{"model":"pleroma-13","stream":true,"pleroma_mode":"jit","max_tokens":1500,"messages":[{"role":"user","content":"kinetic energy mass speed x=2 y=3\n---\na=1;a->b;b+c=0"}]}'
```

GET /status отдаёт бэкенд и исторический пик RSS процесса. SSE передаёт фазы в choices[0].delta.telemetry. Параметр pleroma_mode поддерживает следующие режимы.

|Режим|Вход и результат|
|---|---|
|consolidate|Первая строка содержит метку, вторая — голоса через пробел. Только этот режим записывает local.ledger. Используйте на доверенной машине.|
|jit|Последнее сообщение. Тема, необязательные x= и y=, затем необязательная строка --- и ограничения. Ответ состоит из отобранных фрагментов и расчёта, когда есть согласованная формула.|
|sat|До 10 переменных и 64 правил. Имена ASCII, значения −1, 0, 1. Синтаксис a=1; a->b; a+b=0. В арифметике используйте знак минуса ASCII. При a=1 импликация требует b=1. Знак ? указывает на несколько возможных значений.|
|numeric|Предыдущие сообщения содержат числовые факты, последнее содержит вопрос. Для одного банка используйте одинаковую метку [E], [P], [M], [H] или [C] в начале записи и запроса.|
|analyze|Диагностика входных строк v11. [E] x y задаёт пару наблюдений, [M] t w и [H] t w — позицию и вес, [B] a b c — баланс, [V] — восемь координат.|
|solve|Изолированный перебор программ и числовых выражений по примерам. Вход — JSON в content, например {"name":"area","args":["x","y"],"examples":[[2,3,6],[4,5,20]]}. Только Linux с libseccomp.|
|python|Продолжение простого заголовка функции по лексической голове. Нет гарантии корректности.|
|generate|Обычная BPE-генерация. При нулевой температуре применяется точный greedy, при положительной вычисляется весь словарь.|

## Смена корпуса

data/knowledge.tsv содержит четыре поля через табуляцию без заголовка. Введите метку E, P, M, H или C, имя класса до 29 байт, ключевые слова до 119 байт и фрагмент до 167 байт. Максимум 32 класса, минимум 64 строки. Потоки E и H демонстрационные и не устанавливают факты. Для вычисления требуются фрагменты P с подстрокой « = выражение [единица]» и C с окончанием «return выражение». Допускаются положительные x, y, константы, скобки, +, *, / и **0.5. Исполнение строки как Python отключено. Разделитель --- задаёт независимые условия, которые не извлекаются из естественного языка.

После изменения таблицы остановите сервер, выполните ./pocket build и перезапустите. Не меняйте отображённый файл на месте при активных читателях. Формат little-endian v12. Отдельные вопросы data/questions.tsv и статистика тестов относятся к штатному набору классов. Для новой базы создайте собственную проверочную выборку.

## Веб-режим

PWA хранит в кэше страницу, манифест и значки. POST, ответы и телеметрия не кэшируются. Вне доступности локального сервера остаётся интерфейс. Начать диктовку можно кнопкой «Микрофон». Если браузер не предоставляет локальное распознавание русского языка, клиент не переключается на облачную обработку. Озвучивание использует установленный локальный русский голос. Не размещайте сервер без аутентификации на публичном адресе.

## Справка

- [Сборка NDK с CMake](https://developer.android.com/ndk/guides/cmake)
- [Web Speech API и processLocally](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition/processLocally)
- [Service Worker API](https://developer.mozilla.org/en-US/docs/Web/API/Service_Worker_API)

## Обмен и карантин

Сначала соберите утилиту и выполните проверку целостности. Файлы в примере создаются в текущем каталоге.

```bash
bash sync_test.sh
printf 'kinetic energy\n0.85 0.9 -0.02\n' | ./sync add a.ledger
./sync export a.ledger >transfer.frames
./sync import b.ledger <transfer.frames
python harvest.py --fixture
python harvest.py 'ternary inference'
```

Последняя команда отправляет текст запроса в [Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/tips-for-using-the-crossref-rest-api/). Используйте только публичные поисковые термины. Сбор выполняется по явному вызову на Linux, ограничен метаданными одного API. Полученные заголовки не поступают в диалог, веса или ledger. CLI выводит DOI и сигнатуру. Путь импорта предназначен для доверенных файлов. SHA-256 не устанавливает личность автора. Ledger не участвует в предсказании следующего токена.

## Синтез по примерам

Передайте в режиме solve строку с JSON или запустите в терминале

```bash
echo '{"kind":"int","examples":[[[2],2],[[3],6],[[5],120]]}' | python -IS analysis.py solve
python algo_test.py
```

Доступны kind со значениями int, text, sequence, graph. Каждая пара содержит массив аргументов и ожидаемый результат. Поддерживаемые операции перечислены в algorithms.py. Перед использованием результата нужны собственные независимые тесты.
