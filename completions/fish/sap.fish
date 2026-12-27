# Fish completion for sap (SAP — Steam Auto-Profiler v4.0.0)

complete -c sap -f
complete -c sap -s h -l help -d 'Show help message'
complete -c sap -s V -l version -d 'Print version'
complete -c sap -l validate-rules -d 'Validate share/rules.json against schema'

complete -c sap -n '__fish_use_subcommand' -a 'run' -d 'Pre-launch orchestrator'
complete -c sap -n '__fish_use_subcommand' -a 'vr vr-run' -d 'Isolated WiVRn/XRizer VR launcher'
complete -c sap -n '__fish_use_subcommand' -a 'detect' -d 'Game, upscaler, PE/ELF, and anti-cheat classifier'
complete -c sap -n '__fish_use_subcommand' -a 'db' -d 'Self-updating machine.db v2 and ETag catalog sync'
complete -c sap -n '__fish_use_subcommand' -a 'stats' -d 'Launch telemetry and median overhead'
complete -c sap -n '__fish_use_subcommand' -a 'recovery' -d 'Inspect and reset crash-recovery tiers'
complete -c sap -n '__fish_use_subcommand' -a 'doctor' -d 'HDR/LACT/OpenAL/catalog drift audit and repair'
complete -c sap -n '__fish_use_subcommand' -a 'bench' -d 'MangoHud CSV comparator and history'
complete -c sap -n '__fish_use_subcommand' -a 'clean-shaders' -d 'Safe Mesa/RADV shader cache cleaner'
complete -c sap -n '__fish_use_subcommand' -a 'clean-prefixes' -d 'Read-only compatdata/shadercache orphan audit'
complete -c sap -n '__fish_use_subcommand' -a 'sync' -d 'Span-accurate VDF LaunchOptions sync and migration'
complete -c sap -n '__fish_use_subcommand' -a 'proton-update' -d 'Proton-CachyOS tracker'
complete -c sap -n '__fish_use_subcommand' -a 'ui' -d 'Native Vulkan GUI (sap-gui) with TUI fallback'
complete -c sap -n '__fish_use_subcommand' -a 'tui' -d 'Native Blood terminal UI (EN + RU)'
complete -c sap -n '__fish_use_subcommand' -a 'version' -d 'Print version'
complete -c sap -n '__fish_use_subcommand' -a 'help' -d 'Show help message'

complete -c sap -n '__fish_seen_subcommand_from db' -a 'sync inspect diff'
complete -c sap -n '__fish_seen_subcommand_from db' -l online -d 'Sync AWACY, UMU, ProtonDB, and Ludusavi catalogs'
complete -c sap -n '__fish_seen_subcommand_from db' -l force -d 'Bypass ETag and TTL caches'
complete -c sap -n '__fish_seen_subcommand_from db' -l json -d 'Output JSON'

complete -c sap -n '__fish_seen_subcommand_from recovery' -a 'list clear'
complete -c sap -n '__fish_seen_subcommand_from recovery' -l all -d 'Clear all recovery states'
complete -c sap -n '__fish_seen_subcommand_from recovery' -l json -d 'Output JSON'

complete -c sap -n '__fish_seen_subcommand_from doctor' -l fix -d 'Run user-space self-maintenance'
complete -c sap -n '__fish_seen_subcommand_from doctor' -l clean-stale -d 'Alias for --fix'
complete -c sap -n '__fish_seen_subcommand_from doctor' -l json -d 'Output JSON'

complete -c sap -n '__fish_seen_subcommand_from sync' -l migrate-to-sap -d 'Migrate steam-auto-run/vr-run to sap run/sap vr'
complete -c sap -n '__fish_seen_subcommand_from sync' -l dry-run -d 'Preview changes without writing'
complete -c sap -n '__fish_seen_subcommand_from sync' -l report -d 'Report sync status'
complete -c sap -n '__fish_seen_subcommand_from sync' -l sanitize -d 'Sanitize launch options'

complete -c sap -n '__fish_seen_subcommand_from bench' -a 'history' -d 'Show saved benchmark history'
complete -c sap -n '__fish_seen_subcommand_from bench' -l save -d 'Persist benchmark run to machine.db'
complete -c sap -n '__fish_seen_subcommand_from bench' -l appid -x -d 'Stamp AppID and persist run'
complete -c sap -n '__fish_seen_subcommand_from bench' -l label -x -d 'Label run and persist'
complete -c sap -n '__fish_seen_subcommand_from bench' -l json -d 'Output JSON'
complete -c sap -n '__fish_seen_subcommand_from bench' -l markdown -d 'Output Markdown table'

complete -c sap -n '__fish_seen_subcommand_from clean-prefixes' -l report -d 'Read-only prefix disk and orphan audit'
complete -c sap -n '__fish_seen_subcommand_from clean-prefixes' -l json -d 'Output JSON'

complete -c sap -n '__fish_seen_subcommand_from ui' -l gui -d 'Launch native Vulkan GUI (sap-gui)'
complete -c sap -n '__fish_seen_subcommand_from ui' -l tui -d 'Force native terminal UI (sap tui)'
complete -c sap -n '__fish_seen_subcommand_from ui' -l check -d 'Emit headless JSON health report'
complete -c sap -n '__fish_seen_subcommand_from ui' -l lang -x -a 'en ru' -d 'Initial UI language'
complete -c sap -n '__fish_seen_subcommand_from ui' -l demo -d 'Run with synthetic zero-PII demo data'
complete -c sap -n '__fish_seen_subcommand_from ui' -l headless-render -r -d 'Render Vulkan frames offscreen to PNG'
complete -c sap -n '__fish_seen_subcommand_from ui' -l frames -x -d 'Frame count for --headless-render'
