# Руководство пользователя SAP v4.4.0 — Steam Auto-Profiler (100% Pure Blood)

> Оригинальная документация (EN): [English User Guide](../../USER_GUIDE.md) · Индекс: [i18n Index](../README.md) · Архитектура: [ARCHITECTURE.md](../../ARCHITECTURE.md)

**SAP v4.4.0 (`SAP — Steam Auto-Profiler`)** — полностью написанный на **Blood `0.0.27` (ноль Python и ноль runtime-Bash в `bin/`)** нативный оркестратор запуска игр, нативный привилегированный QoS-помощник `sap-net-boost`, по-игровое управление `scx_loader` (`SCHED_MODE`), самообновляющаяся база знаний SQLite (`machine.db` v2, 22 таблицы с детектором регрессий `sap bench regress`), аудит окружения `sap audit` (включая opt-in готовность `AMD_USERQ` и `VK_EXT_descriptor_heap`), каналы Proton (`sap proton list|channel|update|audit` с автооткатом на `stable-slr`), отдельный нативный **Vulkan GPU GUI (`sap-gui`)** и терминальный интерфейс **`sap tui`** (EN + RU) для CachyOS / Arch Linux.

Канонические параметры запуска в Steam — **`sap run %command%`** и **`sap vr %command%`**. Старые алиасы (`steam-auto-run`, `vr-run`, `steam-auto-ui`, `steam-auto-detect`, `steam-auto-bench`, `steam-auto-clean-shaders`, `steam-auto-sync`, `steam-auto-proton-update`) продолжают работать через симлинки `argv[0]` на `sap`, а команда `sap sync --migrate-to-sap` безопасно переводит существующие записи Steam после закрытия клиента.

---

## Требования

- Linux (KDE Plasma 6 / Wayland, GNOME, wlroots или X11) и Steam.
- **Сборка ядра `sap`:** Blood `0.0.27+` (`~/.blood/bin/blood`) и Clang 16+. **Ноль Python и ноль зависимости от `libsqlite3`** — ядро `sap` линкуется только с `libc` и `libm`.
- **Сборка нативного Vulkan GUI (`sap-gui`):** `wgpu-native v29` в `/usr/local` и dev-библиотеки Wayland/XCB/xkbcommon/FreeType/HarfBuzz/Fontconfig. При отсутствии `sap-gui` команда `sap ui` автоматически открывает `sap tui`.
- **Опциональные утилиты хоста:** `curl` / `gh` и `sha512sum` (для `sap db sync --online` и `steam-auto-proton-update`), `mangohud` (`BENCH=1`), `tc` / `ip` / `ethtool` (`steam-net-boost`).

---

## Установка (в пользовательское пространство, без `sudo`)

```bash
git clone https://github.com/Renaus-FI/steam-auto-profiler.git
cd steam-auto-profiler
make build
./install.sh --with-auto-sync --with-proton-updater --with-online-db-sync --with-completions --with-man
```

`./install.sh` устанавливает файлы строго в `~/.local/bin`, `~/.local/share` и `~/.config`:
- `~/.local/bin/sap` (ядро CLI, только `libc` + `libm`) и `~/.local/bin/sap-gui` (нативный Vulkan GUI на Blood `pkg/ui` + `wgpu-native v29`).
- 8 симлинков совместимости на `sap`: `steam-auto-run`, `vr-run`, `steam-auto-detect`, `steam-auto-bench`, `steam-auto-clean-shaders`, `steam-auto-sync`, `steam-auto-proton-update`, `steam-auto-ui`.
- `~/.local/bin/sap-net-boost` и тонкий shim `~/.local/bin/steam-net-boost` (нативный Pure Blood QoS-помощник, только `libc` + `libm`).
- `~/.local/share/steam-auto-profiler/rules.json` и пресеты `vkBasalt` (`sharp-taa.conf`, `VKBASALT_TOGGLE_KEY=Pause`).
- Пользовательские юниты systemd: `sap-db-sync.{service,path,timer}` и опциональный ежедневный `sap-db-online-sync.{service,timer}`.

Удаление пользовательской установки:

```bash
./install.sh --uninstall
```

---

## База знаний и игрового интеллекта (`machine.db` v2)

`sap` поддерживает 19-табличную базу SQLite в `~/.local/state/steam-auto-profiler/machine.db` (автоматическая миграция с v3.1.0/v4.0 без потери телеметрии и состояний восстановления):

```bash
sap db sync                          # Инкрементальное локальное обновление (оффлайн)
sap db sync --online                 # Синхронизация AWACY, UMU, ProtonDB и Ludusavi с ETag-кэшем
sap db sync --online --force         # Сброс ETag и 7-дневного TTL ProtonDB
sap db inspect [--json]              # Полная инспекция БД
sap db diff                          # История изменений пакетов, драйверов, Proton и железа
```

- **Внешние каталоги (`sap db sync --online`):** никогда не запускаются на горячем пути запуска игры. Используют системный `curl --proto =https` с `If-None-Match` ETag для `AreWeAntiCheatYet` (`external_anticheat`), `umu-database` (`umu_catalog`), `ProtonDB` (только установленные Steam AppID, TTL 7 дней) и `ludusavi-manifest` (`save_coverage`).
- **Ограниченный SIMD PE/ELF-сканер (`game_intel`):** сканирует исполняемые файлы и DLL игр для точного определения движка (`UE5`, `UE4`, `Unity`, `Godot`, `REDengine`, `Source2`, `CryEngine`), API (`DX12`, `DX11`, `Vulkan`, `OpenGL`), DirectStorage и апскейлеров без ложных срабатываний UE на Chromium/CEF `.pak`.
- **История бенчмарков (`bench_runs`):** `sap bench --save --appid <ID> --label <LABEL> <csv>` сохраняет метрики со снимком ядра, Mesa, Proton (`gcc`/`llvm`) и `sched_ext`. Просмотр через `sap bench history [APPID] [--json]`.
- **Только-чтение аудит префиксов (`storage_prefixes`):** `sap clean-prefixes --report [--json]` считает объём `compatdata`/`shadercache` и отмечает «сироты», безусловно защищая `SAP_PROTECTED_PREFIXES`, `protected_prefixes.txt`, `ignored_appids`, Non-Steam ярлыки и ID `>= 2147483648`.

---

## Конвейер запуска и защиты декабря 2026

1. **Оффлайн и Fail-open:** `sap run` никогда не обращается в сеть, читает `machine.db` через единый read-only хендл и никогда не блокирует запуск игры при сбоях проб.
2. **Приоритет классификации:** `competitive-anticheat` (локальные файлы + `AreWeAntiCheatYet`) > `vr` > `native-fsr4` / `native-fsr` > `legacy-upscaler` > `standard`.
3. **Политики и защиты:**
   - Строго Wayland-Only (`PROTON_ENABLE_WAYLAND=1`), разделённый HDR (`HDR_MODE=auto|on|off` с `DXVK_HDR=1` независимо от `AUTO_HDR_SWITCH=0`), PipeWire, `/dev/ntsync`, привязка дискретного GPU, проверенные токены `RADV_EXPERIMENTAL`/`RADV_PERFTEST`, `PROTON_FSR4_UPGRADE=1` / `PROTON_FSR4_MODEL`, `VKD3D_CONFIG=dxr12`, `PROTON_DXVK_LOWLATENCY=1` и Reflex-гейтированный `PROTON_VKD3D_LOWLATENCY=1`, `WAYLANDDRV_PRIMARY_MONITOR` для нескольких мониторов. Экспериментальные флаги вычислений RDNA 4 доступны только через `RADV_EXP_COMPUTE=1`.
   - Пространственный звук только для наушников (`PROTON_SPATIAL_SOUND=1` + OpenAL Soft 1.25 HRTF) никогда не активируется на колонках или играх со встроенным бинауральным звуком (`594650`).
   - Актуальные защиты: `LOW_LATENCY_LAYER=0` на RDNA 4 (`#39`), удаление `wmma_rdna3_workaround` при `PROTON_FSR4_MODEL` (`#364`), одноразовое диагностическое переопределение `PROTON_ENABLE_WAYLAND=0` только из shell (устаревшие `USE_XWAYLAND` в профилях игнорируются и проверяются `sap doctor` / `sap profiles migrate`) и полная изоляция нативных Linux-игр.
4. **3-этапное самовосстановление (Wayland-Only):** `SAFE_LAYERS` -> `CONSERVATIVE_WAYLAND` -> `SAFE_BASELINE` в `machine.db` без отката на XWayland, с авто-истечением после обновления Mesa/Proton или через 30 дней.

---

## Справочник команд

```bash
# Основные параметры запуска Steam
sap run %command%
sap vr %command%

# Диагностика и обслуживание
sap doctor [--fix] [--clean-stale] [--json]           # Проверка HDR headroom, LACT VR, OpenAL, свежести каталогов и ремонт
sap stats [--json] [--limit N]                        # Телеметрия запусков и медианный оверхед (мкс)
sap recovery list [--json]                            # Список состояний восстановления
sap recovery clear <APPID|--all> [--json]             # Сброс восстановления
sap run --dry-run --json 1091500                      # Предпросмотр окружения в JSON
sap run --explain 1091500                             # Трасса решений (движок/API, AWACY, ProtonDB, тайминги)
sap run --export-diag 1091500 --output diag.txt       # Отчёт с редактированием PII
sap run --doctor                                      # Алиас sap doctor
sap profiles migrate [--dry-run] [--apply] [--json]   # Аудит и безопасная очистка устаревших ключей профилей
SAP_NO_CACHE=1 sap run --dry-run 1091500              # Обновить только изменчивое состояние (экран/аудио/сессия)
SAP_FORCE_DB_REBUILD=1 sap run --dry-run 1091500      # Полная пересборка локальной БД

# Нативный Vulkan GUI и TUI (EN + RU)
sap ui                                                # sap-gui (Vulkan) или автоматический откат на sap tui
sap ui --gui --lang ru                                # Явный запуск Vulkan GUI на русском
sap ui --tui                                          # Терминальный интерфейс Blood ([o] — онлайн-каталоги)
sap ui --check                                        # Самодиагностика в JSON

# Бенчмарки, миграция, префиксы, кэш шейдеров и Proton
sap bench --save --appid 1091500 --label test a.csv   # Сохранить замер в bench_runs
sap bench arm 1091500 --label-a base --env-a "USE_FSR4=0" --label-b cand --env-b "USE_FSR4=1"
sap bench run 1091500 --label-a base --env-a "USE_FSR4=0" --label-b cand --env-b "USE_FSR4=1" -- ./cmd
sap bench history [APPID] [--json] [--limit N]        # История замеров и критерий Уэлча
sap rules update [--check] [--json]                   # Обновление правил (ETag + строгая схема)
sap sync --migrate-to-sap --dry-run                   # Предпросмотр миграции steam-auto-run/vr-run -> sap run/sap vr
sap sync --migrate-to-sap                             # Миграция (запрещена, пока запущен Steam)
sap clean-prefixes --report [--json]                  # Аудит compatdata/shadercache строго только для чтения
steam-auto-clean-shaders --report --json              # Безопасный аудит кэша шейдеров Mesa/RADV
steam-auto-proton-update --check                      # Проверка релизов через curl/gh + sha512sum
sap --validate-rules share/rules.json schemas/rules.schema.json
```

---

## SAP Net Engine (автопрофилирование сети, Bufferbloat и cgroupv2 DSCP QoS)

```bash
sap net probe [--quick|--full] [--skip-if-gaming] [--json]  # Замер DL/UL Мбит/с, RTT без/под нагрузкой, оценки A+..F и DNS
sap net status [--json]                                       # Статус NIC, тинов HTB+CAKE, обхода LAN/WiVRn, sysctl и helper
sap net apply [--auto|--dry-run] [--no-ifb] [--json]          # Применение откалиброванного HTB+CAKE (+ опц. IFB ingress)
sap net calibrate [--quick|--full] [--apply|--dry-run]        # Профилирование + расчёт/применение параметров CAKE
sap net explain <APPID> [--json]                              # Объяснение NET_PROFILE, DSCP и тина CAKE diffserv4
```

- Использует нативную таблицу `nftables` (`inet sap_net_qos`, `socket cgroupv2`) через `systemd-run --user --scope` без `LD_PRELOAD`, без вмешательства в `ufw` и с полной совместимостью с античитами.
- **Корректная карта тинов CAKE `diffserv4`:** в ядре Linux `CS4`/`CS5` попадают в **Voice (25%)**, а не в Video. Поэтому SAP назначает `AF41` (**Video, 50%**) для `mmo-coop-extraction` и каналов с низким/неоткалиброванным исходящим потоком, оставляет `EF` (**Voice, 25%**) для `competitive-fps` при исходящей скорости `>= 12 Мбит/с`, и переводит фоновые загрузки в `CS1` (**Bulk, 6.25%**).
- Переопределение для игры: `NET_PROFILE=auto|competitive-fps|mmo-coop-extraction|vr-lan-stream|singleplayer-offline|off` (либо переключатель в `sap tui` / `sap-gui`).

## Миграция с v3.1.0 (последний релиз с Python)

Состояние v3.1.0 навсегда сохранено в ветке `archive/v3.1-last-python` (тег `v3.1-last-python`). Существующие параметры `steam-auto-run %command%` и `vr-run %command%` продолжают работать через симлинки. Чтобы перейти на `sap run %command%` и `sap vr %command%`, закройте Steam и выполните:

```bash
sap sync --migrate-to-sap --dry-run
sap sync --migrate-to-sap
```
