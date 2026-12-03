#!/bin/bash
# Bash 3.2-compatible checklist, using only macOS's built-in terminal tools.

macsetup_menu_cleanup() {
  stty "$MACSETUP_MENU_TTY" 2>/dev/null || true
  printf '\033[0m\033[?25h\033[?1049l'
  trap - EXIT INT TERM HUP
}

macsetup_select_components() {
  if [[ ! -t 0 || ! -t 1 || ${TERM:-dumb} == dumb ]]; then
    echo 'The checklist needs an interactive terminal. Use ./install --all to install everything, or ./install --all --check to preview.' >&2
    return 2
  fi

  local labels=("All tools (default)" "$@") selected=()
  local total=${#labels[@]} cursor=0 first=0 all=1 selected_count=0
  local index height width visible last dimensions key next marker pointer message=''
  for ((index=0; index<total; index++)); do selected[index]=0; done
  MACSETUP_SELECTED_INDEXES=()
  MACSETUP_MENU_TTY="$(stty -g)"
  trap macsetup_menu_cleanup EXIT
  trap 'macsetup_menu_cleanup; exit 130' INT
  trap 'macsetup_menu_cleanup; exit 143' TERM HUP
  stty -echo -icanon min 1 time 0
  printf '\033[?1049h\033[?25l'

  while true; do
    dimensions="$(stty size 2>/dev/null || true)"
    read -r height width <<< "$dimensions"
    height=${height:-24}
    width=${width:-80}
    (( height > 0 )) || height=24
    (( width > 0 )) || width=80
    visible=$((height - 7))
    (( visible > 0 )) || visible=1
    (( cursor >= first )) || first=$cursor
    (( cursor < first + visible )) || first=$((cursor - visible + 1))
    last=$((first + visible))
    (( last <= total )) || last=$total
    selected_count=0
    for ((index=1; index<total; index++)); do
      selected_count=$((selected_count + selected[index]))
    done

    printf '\033[H\033[2J'
    printf 'MacSetup - choose tools\n'
    printf 'Up/Down: move | Space: toggle\n'
    printf 'Enter: continue | Esc/q: cancel\n\n'
    for ((index=first; index<last; index++)); do
      marker=' '
      if (( (index == 0 && all) || selected[index] )); then marker=x; fi
      pointer=' '
      if (( index == cursor )); then pointer='>'; fi
      printf ' %s [%s] %.*s\n' "$pointer" "$marker" "$((width > 8 ? width - 8 : 1))" "${labels[index]}"
    done
    if [[ -n "$message" ]]; then
      printf '\n%s\n' "$message"
    elif (( all )); then
      printf '\nAll tools selected.\n'
    elif (( selected_count == 1 )); then
      printf '\n1 tool selected.\n'
    else
      printf '\n%s tools selected.\n' "$selected_count"
    fi

    key=''
    if ! IFS= read -rsn1 key; then
      macsetup_menu_cleanup
      echo 'Installation cancelled; no changes made.'
      return 130
    fi
    if [[ "$key" == $'\033' ]]; then
      # macOS Bash 3.2 accepts whole-second read timeouts.
      if IFS= read -rsn1 -t 1 next; then
        if [[ "$next" == '[' || "$next" == O ]]; then
          if IFS= read -rsn1 -t 1 next; then
            case "$next" in A) key=up ;; B) key=down ;; *) continue ;; esac
          else
            continue
          fi
        else
          continue
        fi
      else
        key=q
      fi
    fi
    case "$key" in
      up|k) cursor=$(((cursor + total - 1) % total)) ;;
      down|j) cursor=$(((cursor + 1) % total)) ;;
      ' ')
        message=''
        if (( cursor == 0 )); then
          all=$((1 - all))
          for ((index=1; index<total; index++)); do selected[index]=0; done
        else
          all=0
          selected[cursor]=$((1 - selected[cursor]))
        fi
        ;;
      '')
        if (( ! all && selected_count == 0 )); then
          message='Select at least one tool.'
          continue
        fi
        for ((index=1; index<total; index++)); do
          if (( all || selected[index] )); then
            MACSETUP_SELECTED_INDEXES+=("$((index - 1))")
          fi
        done
        macsetup_menu_cleanup
        return 0
        ;;
      q|Q|$'\004')
        macsetup_menu_cleanup
        echo 'Installation cancelled; no changes made.'
        return 130
        ;;
    esac
  done
}
