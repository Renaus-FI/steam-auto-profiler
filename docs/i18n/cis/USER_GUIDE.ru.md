# Руководство пользователя Steam Auto-Profiler v3.1 (Blood)

> Оригинальная документация (EN): [English User Guide](../../USER_GUIDE.md) · Индекс: [i18n Index](../README.md) · Архитектура: [ARCHITECTURE.md](../../ARCHITECTURE.md)

**Steam Auto-Profiler v3.1** — это сверхбыстрый нативный оркестратор запуска игр, самообновляющаяся база знаний о ПК на базе SQLite (`machine.db`) и интерактивный центр управления (только **EN + RU**), написанные на языке **Blood** и собранные в единый нативный бинарник `sap`. Все привычные команды (`steam-auto-run`, `vr-run`, `steam-auto-detect`, `steam-auto-bench`, `steam-auto-clean-shaders`, `steam-auto-sync`, `steam-auto-proton-update`) работают через символические ссылки `argv[0]` без изменения параметров запуска в Steam.

---

## Требования

- Linux (KDE Plasma 6 / Wayland, GNOME, wlroots или X11) и Steam.
- **Для сборки из исходников:** Blood `0.0.24+` (`~/.blood/bin/blood`) и Clang 16+. **Без зависимости от `libsqlite3`** — встроенный чистый `pkg/bsqlite` (линковка только с `libc` и `libm`).
- **Опциональный GUI:** `PyQt6` или `PySide6` (при отсутствии автоматически запускается нативный терминальный интерфейс `sap tui` без зависимостей от Python).
- **Опциональные утилиты хоста:** `curl` / `gh` и `sha512sum` (для `steam-auto-proton-update`), `mangohud` (`BENCH=1`), `tc` / `ip` / `ethtool` (`steam-net-boost`).

---

## Установка (в пользовательское пространство, без `sudo`)

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
make build
./install.sh --with-auto-sync --with-proton-updater --with-completions --with-man
```

`./install.sh` устанавливает файлы строго в `~/.local/bin`, `~/.local/share` и `~/.config`:
- `~/.local/bin/sap` и 7 прямых симлинков `argv[0]`.
- `~/.local/bin/steam-auto-ui` (облегчённый EN/RU интерфейс PyQt6/PySide6 поверх `sap` и `machine.db`, автоматически переходящий на `sap tui` при отсутствии Qt6).
- `~/.local/bin/steam-net-boost` (минимальный сетевой помощник с сохранением CAKE / HTB+CAKE).
- `~/.local/share/steam-auto-profiler/rules.json` и пресеты `vkBasalt` (`sharp-taa.conf`, `competitive`, `standard`, `vivid`, `shooter`, `oled-clean`, `VKBASALT_TOGGLE_KEY=Pause`).
- Пользовательские юниты systemd: `sap-db-sync.service`, `sap-db-sync.path` (отслеживает `/var/lib/pacman/local`, `~/.config/pipewire`, `compatibilitytools.d`) и `sap-db-sync.timer`.

Убедитесь, что `~/.local/bin` находится в `PATH` раньше `/usr/local/bin` (если остались старые системные копии v2.x — `steam-auto-run --doctor` явно покажет их).

Удаление пользовательской установки:

```bash
./install.sh --uninstall
```

---

## База знаний о ПК (`machine.db` / `sap db`)

Вместо жёстко заданных констант оборудования и драйверов `sap` поддерживает версионированную SQLite-базу `~/.local/state/steam-auto-profiler/machine.db`:

```bash
sap db sync                          # Параллельное инкрементальное обновление по отпечаткам mtime
sap db sync --force                  # Полное пересканирование всех подсистем
sap db inspect                       # Читаемая сводка по системе
sap db inspect --json                # Полный JSON для UI и скриптов
sap db diff                          # История изменений пакетов, драйверов, Proton и железа
```

В `machine.db` автоматически хранятся:
- Версии и даты сборки игровых и системных пакетов (прямое чтение `/var/lib/pacman/local/*/desc`).
- Живые ELF64 ∩ ELF32 токены `RADV_EXPERIMENTAL`, `RADV_PERFTEST` и `RADV_DEBUG`, извлечённые из `libvulkan_radeon.so` через `std.simd.u8x32`, плюс расширения устройств из `vulkaninfo`.
- Все установленные сборки Proton (SLR/Native/Nightly/LLVM/GE) и поддерживаемые ими флаги `PROTON_*`.
- CPU/EPP, `sched_ext`, дискретный GPU и `MESA_VK_DEVICE_SELECT`, активный дисплей (разрешение, Гц, HDR, VRR), граф PipeWire (включая трассировку виртуальных DSP filter-chain к физическому выходу), USB/HID, VR-стек и планировщики NVMe.
- Игры Steam и сторонние ярлыки (`shortcuts.vdf` строго только для чтения), античит/апскейлер-классификация, переопределения `CompatToolMapping`, телеметрия запусков, состояние самовосстановления и журнал изменений (`changelog`).

---

## Конвейер запуска и режим `Bleeding-Edge Auto`

1. **Fail-open запуск:** При любой ошибке SQLite, PipeWire или `kscreen-doctor` `sap` откатывается к безопасным значениям в памяти и никогда не блокирует запуск игры. На границе `sap.main` все ошибки аккуратно форматируются.
2. **Пятиуровневая классификация:** `competitive-anticheat` > `vr` > `native-fsr4` / `native-fsr` > `legacy-upscaler` > `standard`.
3. **Приоритет:** переменные окружения вызова > `.env`-профиль игры > `$XDG_CONFIG_HOME/environment.d/*.conf` > `share/rules.json` (+ `rules.local.json`) > автоматические значения по умолчанию из `machine.db`.
4. **Основные политики (актуально на конец декабря 2026 года):**
   - **Wayland, PipeWire, NTSync:** `PROTON_ENABLE_WAYLAND=1`, `PROTON_USE_WAYLAND=1`, `SDL_VIDEO_DRIVER=wayland`, `PROTON_USE_PIPEWIRE=1`, `SDL_AUDIO_DRIVER=pipewire`, `ALSOFT_DRIVERS=pipewire`, `PROTON_USE_NTSYNC=1`, `WAYLANDDRV_SHORTCUT_INHIBIT=0` и динамический `PROTON_DISCORD_BRIDGE=1` при запущенном Discord/Vesktop/Equibop.
   - **RADV & VKD3D:** привязка дискретного GPU (`MESA_VK_DEVICE_SELECT`), `AMD_VULKAN_ICD=RADV`, `MESA_SHADER_CACHE_MAX_SIZE=16G+`, только проверенные токены `RADV_EXPERIMENTAL` (`video_decode`) и `RADV_PERFTEST`, нативный `VK_AMD_anti_lag`, `PROTON_NATIVE_AGS=1`, `PROTON_LOCAL_SHADER_CACHE=1`, `PROTON_USE_WOW64=1` (где безопасно) и `VKD3D_CONFIG=descriptor_heap,dxr12` (`no_descriptor_heap,dxr12` для SafeDX12 и Stage 2). Экспериментальные compute-флаги RDNA 4 (`hic,bfloat16,msrtss`) включаются только через `RADV_EXP_COMPUTE=1`.
   - **Приоритет минимальной задержки:** генерация кадров (`USE_MLFG`, `USE_AFMF`) по умолчанию выключена (`DISABLE_AFMF=1`), чтобы сохранять активными `PROTON_DXVK_LOWLATENCY=1` и `PROTON_VKD3D_LOWLATENCY=1` (`VKD3D_LOW_LATENCY_OFFSET=150` / `200`). Явное включение `MLFG=1` или `AFMF=1` автоматически снимает конфликтующие флаги и корректно обрабатывает лимит FPS.
   - **Пространственный звук только для наушников:** `PROTON_SPATIAL_SOUND=1` + `WINE_SPATIAL_SOUND=1` включаются исключительно на выходах класса наушники/гарнитура (и отключаются на колонках и в играх со встроенным бинауральным звуком, например `594650`). `USE_OPENAL_HRTF=auto` использует актуальные ключи OpenAL Soft 1.25 (`stereo-mode` + `stereo-encoding`).
   - **Очистка устаревших переменных:** переменные из `retired_proton_vars` и `debug_only_proton_vars` в `share/rules.json` автоматически удаляются при запуске и в `steam-auto-sync --sanitize`.
   - **Защиты декабря 2026:** `LOW_LATENCY_LAYER=0` на RDNA 4 (`Korthos-Software/low_latency_layer#39`), удаление конфликтующего `wmma_rdna3_workaround` при заданном `PROTON_FSR4_MODEL` (`CachyOS/proton-cachyos#364`), защита XWayland с учётом версии для `2073850` (`CachyOS/proton-cachyos#369`), а также защиты `594650`, `1172620`, `2483190`, `548430` и UE4/5.
   - **Формальная верификация (`pkg/verify` + `std.Tape`):** инварианты изоляции античита, взаимного исключения FG/low-latency, защиты RDNA 4, изоляции нативных игр от `PROTON_*` и наушники-only аудио доказаны проверкой модели в `sap_core`.
5. **Самовосстановление после сбоев (3 этапа):** отслеживает быстрые вылеты (`< 60s`), таймауты `amdgpu` ring в `journalctl -k` и сигнатуры падений; эскалация `SAFE_LAYERS` -> `CONSERVATIVE_XWAYLAND` -> `SAFE_BASELINE` в `machine.db`, автоматический сброс счётчика после чистой сессии (`>= 120s`) и автоматическое истечение после обновления Mesa/Proton (или через 30 дней).

---

## Справочник команд

```bash
# Оркестратор запуска
steam-auto-run --doctor [--fix] [--clean-stale] [--json] # Проверка realpath PATH + Blood + drift-аудит Proton + починка
sap doctor --fix                                      # Безопасное самообслуживание в user-space (без sudo)
sap stats [--json] [--limit N]                        # Статистика запусков, медианный оверхед (мкс), восст. и diff
sap recovery list [--json]                            # Просмотр активных стадий восстановления в machine.db
sap recovery clear <APPID|--all> [--json]             # Сброс одного или всех состояний восстановления
steam-auto-run --dry-run --json 1091500               # Предпросмотр окружения в JSON
steam-auto-run --explain 1091500                      # Подробная трасса решений, правил, конфликтов и тайминги (мкс)
steam-auto-run --export-diag 1091500 --output d.txt   # Диагностический отчёт с редактированием PII
steam-auto-run --reset 1091500                        # Сбросить профиль и состояние восстановления
SAP_NO_CACHE=1 steam-auto-run --dry-run 1091500       # Обновить только изменчивое состояние (экран/аудио/сессия)
SAP_FORCE_DB_REBUILD=1 steam-auto-run --dry-run 1091500 # Полное пересканирование пакетов, ELF и игр

# База знаний о ПК
sap db sync [--force]
sap db inspect [--json]
sap db diff [--limit N]

# VR, детект, бенчмарк, кэш шейдеров, синхронизация VDF и обновление Proton
vr-run --dry-run true
steam-auto-detect --inspect --json 1091500
steam-auto-bench --json baseline.csv candidate.csv
steam-auto-clean-shaders --report --json
steam-auto-sync --report                              # Запись запрещена, пока запущен Steam
steam-auto-proton-update --check                      # Использует системные curl/gh + sha512sum (не pkg/tls)

# Интерфейсы EN / RU
sap tui                                               # Интерактивный терминальный интерфейс Blood (fuzzy `/`, toggle `w/h/u/m/x/a/b`, `r`, `s`, `f`, `e`, `L`, `D`)
steam-auto-ui --gui --lang ru                         # Облегчённый Qt6 GUI поверх sap + machine.db
steam-auto-ui --check                                 # Самодиагностика в JSON
```

---

## Шаблоны параметров запуска в Steam

```text
steam-auto-run %command%                     # Обычные и соревновательные игры
vr-run %command%                             # VR (WiVRn / XRizer / OpenXR)
MLFG=1 steam-auto-run %command%              # Ручное включение MLFG
AFMF=1 steam-auto-run %command%              # Ручное включение afmf-linux
BENCH=1 steam-auto-run %command%             # Скрытый бенчмарк MangoHud CSV
CONSERVATIVE=1 steam-auto-run %command%      # Отключить экспериментальные флаги
GAMEID=umu-2357570 steam-auto-run %command%  # Lutris / Heroic / UMU
```

---

## Безопасность

Предварительные модули Blood `pkg/tls` и `std.crypto` никогда не используются для HTTPS, обращений к GitHub API или проверки контрольных сумм: `steam-auto-proton-update` всегда вызывает системные утилиты `curl`, `gh` и `sha512sum`. Команды `steam-auto-sync` отказываются изменять `localconfig.vdf`, пока работает Steam, а `shortcuts.vdf` читается строго в режиме только для чтения.
