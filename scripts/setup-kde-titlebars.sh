#!/bin/sh
# Optional KDE integration, limited to windows with the class "kitty".
set -eu
config_dir=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd -P)
for command in kwriteconfig6 kreadconfig6 qdbus6; do
    command -v "$command" >/dev/null 2>&1 || { echo "Missing KDE tool: $command" >&2; exit 1; }
done
config_home=${XDG_CONFIG_HOME:-$HOME/.config}
data_home=${XDG_DATA_HOME:-$HOME/.local/share}
mkdir -p "$config_home" "$data_home/color-schemes"
stamp=$(date +%Y%m%d-%H%M%S)-$$
if [ -f "$config_home/kwinrulesrc" ]; then
    cp -p "$config_home/kwinrulesrc" "$config_home/kwinrulesrc.backup-$stamp"
fi
for palette in KittyBlackTitlebar KittyMidnightGlass; do
    destination="$data_home/color-schemes/$palette.colors"
    if [ -f "$destination" ]; then cp -p "$destination" "$destination.backup-$stamp"; fi
    cp "$config_dir/themes/$palette.colors" "$destination"
done
order=$(kreadconfig6 --file kwinrulesrc --group General --key order --default '')
if [ -z "$order" ]; then order=$(kreadconfig6 --file kwinrulesrc --group General --key Order --default ''); fi
case ",$order," in
    *,KittyBlackTitlebar,*) ;;
    *) order="KittyBlackTitlebar${order:+,$order}" ;;
esac
for key in order Order; do
    kwriteconfig6 --file kwinrulesrc --group General --key "$key" "$order"
done
write_rule() { kwriteconfig6 --file kwinrulesrc --group KittyBlackTitlebar --key "$1" "$2"; }
write_rule Description 'Theme-matched Kitty title bar'
write_rule wmclass kitty
write_rule wmclasscomplete false
write_rule wmclassmatch 1
write_rule decocolorrule 2
scheme=KittyBlackTitlebar
if grep -q '^include themes/midnight-glass.conf$' "$config_dir/active-theme.conf"; then scheme=KittyMidnightGlass; fi
write_rule decocolor "$scheme"
qdbus6 org.kde.KWin /KWin org.kde.KWin.reconfigure
printf '%s\n' 'Kitty title bars now follow the saved theme.'
