# Fish completion for steam-auto-clean-shaders

complete -c steam-auto-clean-shaders -f
complete -c steam-auto-clean-shaders -s h -l help -d 'Show help message'
complete -c steam-auto-clean-shaders -s n -l dry-run -d 'Preview shader caches without deleting'
complete -c steam-auto-clean-shaders -s u -l user -x -a '(__fish_complete_users)' -d 'Clean shader caches for a specific Linux user'
complete -c steam-auto-clean-shaders -l hook -d 'Run in automated pacman post-transaction hook mode'
complete -c steam-auto-clean-shaders -l user-only -d 'Internal mode: clean only current user caches'
