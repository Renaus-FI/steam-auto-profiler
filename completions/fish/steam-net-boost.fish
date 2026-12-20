# Fish completion for steam-net-boost

complete -c steam-net-boost -f
complete -c steam-net-boost -n '__fish_use_subcommand' -a 'on' -d 'Enable low-latency gaming network profile'
complete -c steam-net-boost -n '__fish_use_subcommand' -a 'off' -d 'Restore network interface settings'
complete -c steam-net-boost -n '__fish_use_subcommand' -a 'status' -d 'Show current network boost status'
complete -c steam-net-boost -s h -l help -d 'Show usage message'
complete -c steam-net-boost -l iface -x -a '(ls /sys/class/net 2>/dev/null)' -d 'Network interface to configure'
complete -c steam-net-boost -l pid -x -d 'Owner process ID for session ref-counting'
