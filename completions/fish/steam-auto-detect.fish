# Fish completion for steam-auto-detect

complete -c steam-auto-detect -f
complete -c steam-auto-detect -s h -l help -d 'Show help message'
complete -c steam-auto-detect -s i -l inspect -d 'Print a human-readable diagnostic report'
complete -c steam-auto-detect -l json -d 'Print classification report as JSON (with --inspect)'
complete -c steam-auto-detect -l audio-info -d 'Inspect default PipeWire sink and spatial audio routing'
