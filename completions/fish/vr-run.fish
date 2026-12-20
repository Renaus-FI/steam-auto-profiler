# Fish completion for vr-run

complete -c vr-run -f
complete -c vr-run -s h -l help -d 'Show help message'
complete -c vr-run -l dry-run -d 'Resolve and print VR launch environment without launching'
complete -c vr-run -n '__fish_is_first_token' -a '(__fish_complete_command)'
