# Fish completion for steam-auto-run

complete -c steam-auto-run -f
complete -c steam-auto-run -s h -l help -d 'Show help message'
complete -c steam-auto-run -s i -l inspect -d 'Run the heuristic scanner'
complete -c steam-auto-run -l configure -x -d 'Force-open the optional configuration GUI for APPID'
complete -c steam-auto-run -l dry-run -d 'Resolve and print launch environment without launching'
complete -c steam-auto-run -l json -d 'Output dry-run result as JSON'
complete -c steam-auto-run -l export-diag -d 'Export a sanitized diagnostic report'
complete -c steam-auto-run -s o -l output -r -F -d 'Output path for --export-diag'
complete -c steam-auto-run -l vr -d 'Include VR diagnostics in --export-diag'
complete -c steam-auto-run -l reset -x -d 'Remove a saved profile for APPID'
complete -c steam-auto-run -l list-profiles -d 'List saved profiles'
complete -c steam-auto-run -l last-log -d 'Show the bounded last-launch log'
complete -c steam-auto-run -l doctor -d 'Run read-only CachyOS system readiness audit'
complete -c steam-auto-run -l check-system -d 'Alias for --doctor'
complete -c steam-auto-run -l clean-stale -d 'Clean stale user-space files with --doctor'
complete -c steam-auto-run -l reapply-input -x -a '0' -d 'Re-apply Steam Input layout via steam://forceinputappid'
complete -c steam-auto-run -l ui -d 'Launch the unified Qt6 GUI / curses TUI control center'
