# Fish completion for steam-auto-bench

complete -c steam-auto-bench -s h -l help -d 'Show help message'
complete -c steam-auto-bench -l json -d 'Output structured JSON'
complete -c steam-auto-bench -l markdown -d 'Output a GFM Markdown table'
complete -c steam-auto-bench -l baseline-label -x -d 'Display label for baseline run'
complete -c steam-auto-bench -l candidate-label -x -d 'Display label for candidate run'
complete -c steam-auto-bench -l stutter-factor -x -d 'Spike threshold multiple of median ms'
complete -c steam-auto-bench -l save -d 'Persist run metrics into machine.db bench_runs'
complete -c steam-auto-bench -l appid -x -d 'Stamp AppID and persist run into machine.db'
complete -c steam-auto-bench -l label -x -d 'Label run and persist into machine.db'
complete -c steam-auto-bench -l env-flags -x -d 'Record active env flags in bench_runs'
complete -c steam-auto-bench -l limit -x -d 'Limit history rows'
complete -c steam-auto-bench -n '__fish_use_subcommand' -a 'history' -d 'Show saved benchmark history'
