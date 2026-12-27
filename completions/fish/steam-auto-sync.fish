# Fish completion for steam-auto-sync

complete -c steam-auto-sync -f
complete -c steam-auto-sync -s h -l help -d 'Show help message'
complete -c steam-auto-sync -s n -l dry-run -d 'Preview changes without writing localconfig.vdf'
complete -c steam-auto-sync -l remove -d 'Remove managed launch options from localconfig.vdf'
complete -c steam-auto-sync -l report -d 'Report current sync status'
complete -c steam-auto-sync -l status -d 'Alias for --report'
complete -c steam-auto-sync -l wrapper -x -a '(__fish_complete_command)' -d 'Override wrapper command'
complete -c steam-auto-sync -l sanitize -d 'Sanitize stale or conflicting launch options'
complete -c steam-auto-sync -l clean -d 'Alias for --sanitize'
complete -c steam-auto-sync -l migrate-cachy-run -d 'Migrate legacy cachy-run wrappers to steam-auto-run'
complete -c steam-auto-sync -l migrate-to-sap -d 'Migrate steam-auto-run/vr-run wrappers to sap run/sap vr'
complete -c steam-auto-sync -l install-systemd -d 'Install systemd user auto-sync watcher units'
complete -c steam-auto-sync -l keep-backups -x -a '0 5 10 20' -d 'Number of localconfig backups to keep (0 keeps all)'
complete -c steam-auto-sync -l print-library-paths -d 'Print discovered Steam library paths and exit'
complete -c steam-auto-sync -l wait-for-steam-exit -d 'Wait for Steam to exit before modifying localconfig.vdf'
complete -c steam-auto-sync -l steam-exit-timeout -x -a '60 120 300 600' -d 'Maximum seconds to wait for Steam to exit'
