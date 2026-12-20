# Fish completion for steam-auto-bench

complete -c steam-auto-bench -s h -l help -d 'Show help message'
complete -c steam-auto-bench -l json -d 'Output structured JSON'
complete -c steam-auto-bench -l markdown -d 'Output a GFM Markdown table'
complete -c steam-auto-bench -l baseline-label -x -d 'Display label for baseline run'
complete -c steam-auto-bench -l candidate-label -x -d 'Display label for candidate run'
complete -c steam-auto-bench -l stutter-factor -x -d 'Spike threshold multiple of median ms'
