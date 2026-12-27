# Fish completion for steam-auto-ui (alias for sap ui)

complete -c steam-auto-ui -f
complete -c steam-auto-ui -s h -l help -d 'Show help message'
complete -c steam-auto-ui -l gui -d 'Launch native Vulkan GUI (sap-gui)'
complete -c steam-auto-ui -l tui -d 'Force native Blood terminal UI (sap tui)'
complete -c steam-auto-ui -l check -d 'Emit headless JSON health report and exit'
complete -c steam-auto-ui -l lang -x -a 'en ru' -d 'Initial UI language'
complete -c steam-auto-ui -l demo -d 'Run with synthetic zero-PII demo data'
complete -c steam-auto-ui -l headless-render -r -d 'Render native Vulkan frames offscreen to PNG'
complete -c steam-auto-ui -l frames -x -d 'Frame count for --headless-render'
