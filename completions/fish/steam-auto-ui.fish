# Fish completion for steam-auto-ui

complete -c steam-auto-ui -f
complete -c steam-auto-ui -s h -l help -d 'Show help message'
complete -c steam-auto-ui -l gui -d 'Launch native Qt6 GUI (PySide6/PyQt6)'
complete -c steam-auto-ui -l tui -d 'Launch native Blood terminal UI (sap tui)'
complete -c steam-auto-ui -l check -d 'Run headless CI self-check and exit'
complete -c steam-auto-ui -l lang -x -a 'en fi ru uk be kk uz hy az ky tg pl cs sk bg sr hr sl de fr es pt it ja ko zh-CN tr' -d 'UI language code'
