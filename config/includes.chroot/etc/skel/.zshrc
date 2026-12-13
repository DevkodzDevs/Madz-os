# Madz OS zsh
HISTFILE=~/.zsh_history; HISTSIZE=20000; SAVEHIST=20000
setopt share_history hist_ignore_dups autocd interactive_comments
autoload -Uz compinit && compinit
[ -f /usr/share/doc/fzf/examples/key-bindings.zsh ] && source /usr/share/doc/fzf/examples/key-bindings.zsh
[ -f /usr/share/zsh-autosuggestions/zsh-autosuggestions.zsh ] && source /usr/share/zsh-autosuggestions/zsh-autosuggestions.zsh
[ -f /usr/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh ] && source /usr/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh
source /etc/profile.d/madz.sh

# Neon two-line prompt:  ╭─ user@host  ~/path  (git-branch)
#                        ╰─❯
autoload -Uz vcs_info; precmd() { vcs_info }
zstyle ':vcs_info:git:*' formats ' %F{201}%b%f'
setopt prompt_subst
PROMPT=$'%F{51}╭─%f %F{51}%B%n%b%f%F{240}@%m%f  %F{123}%~%f${vcs_info_msg_0_}\n%F{51}╰─%(?.%F{48}.%F{203})❯%f '

# Ctrl+Space: turn what you typed into a real command with AI
__madz_widget() {
  local q="$BUFFER"; [ -z "$q" ] && return
  BUFFER=$(madz cmd "$q" 2>/dev/null)
  CURSOR=${#BUFFER}; zle redisplay
}
zle -N __madz_widget; bindkey '^ ' __madz_widget

echo $'\e[38;5;51m  Madz AI ready.\e[0m Type \e[1mmadz\e[0m to code by chatting, or just write a sentence. Ctrl+Space = words to command.'
