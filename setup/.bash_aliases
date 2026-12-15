export EDITOR=nvim
# Taking notes
alias vi="nvim"
alias viz='nvim "$(fzf)"' # Single quotes prevent the shell from expanding $(fzf) when the alias is defined.
alias blogp="cd ~/rp/paulrougieux.github.io && nvim python.Rmd"
alias blogr="cd ~/rp/paulrougieux.github.io && nvim R.Rmd"
alias bookmark="vim -c 'syn off' ~/rp/bookmarkdown/bookmark.md"
alias consulting="cd ~/rp/bookmarkdown/work/freelance && nvim consulting_company.md"
alias matrix="cd ~/rp/bookmarkdown/work && nvim matrix.Rmd"
alias overflow="nvim ~/rp/bookmarkdown/work/overflow.md"
alias partners="cd ~/rp/bookmarkdown/work/freelance && nvim partners.md"
alias readings="cd ~/rp/bioeconomy_papers/notes/ && nvim -c 'syn off' readings.md"
alias pom="$HOME/rp/paulrougieux.github.io/setup/pomodoro.sh 25"
alias pomc="$HOME/rp/paulrougieux.github.io/setup/pomodoro.sh -c"

# Opening files
alias open="xdg-open"
alias openallpdf="find -iname '*.pdf' -print0 | xargs -0 -n 1 xdg-open"
f() {
  selected="$(fzf)" && xdg-open "$selected"
}
# cd into the folder of a file picked with fzf. Arguments pre-fill the search,
# e.g. "fcd historical". It is a function because an alias cannot cd with arguments.
# --walker without "hidden" skips dot folders such as .git and .venv (fzf >= 0.48);
# dot files still show up. Add e.g. --walker-skip=node_modules,__pycache__ to skip more.
fcd() {
  local file
  file="$(fzf +m --walker=file,follow --query="$*")" && cd "$(dirname "$file")"
}

# Music
alias youtubevorbis="youtube-dl --extract-audio --audio-format vorbis"
alias youtubemp3="youtube-dl --extract-audio --audio-format mp3"
# Based on https://askubuntu.com/questions/564567/how-to-download-playlist-to-mp3-format-with-youtube-dl/668028#668028
# Add the txt file name at the end a file containing a list of urls
alias youtubebatchfile="youtube-dl --extract-audio --audio-format vorbis --sleep-interval 30 -i --batch-file" 
# A playlist url generally ends with an index number in the form "index=1"
alias youtubeplaylist="youtube-dl --extract-audio --audio-format vorbis --sleep-interval 30 -i --yes-playlist"

# Pictures
alias mogri1000="mkdir -p small && mogrify -resize 1000 -path ./small/ *.JPG"
alias mogri2000="mkdir -p small && mogrify -resize 2000 -path ./small/ *.JPG"

# Pomodoro
alias poiu="pkill -f pomodoro_buzzer.py"

# Tools
alias ll='ls -lah'
alias tree2='tree -L 2'
# A symlink work -> /home/paul/repos/paulrougieux.github.io/setup/work.tmux
# -A attaches to the "work" session if it exists, creates it from work.tmux otherwise
alias tmuxw='tmux new-session -A -s work -c ~/rp "tmux source-file ~/.tmux/work.tmux"'
# Copy pipe output to the standard clipboard
alias clip="xclip -selection clipboard"
# disk usage sorted
alias dus='du -hd1|sort -hr'
# Disable Ctrl-S ctrl-Q in terminals
stty -ixon
# Paths for git run
export PATH=~/.npm-global/bin:$PATH
# VPN
alias vpn=expressvpn
alias vpnc="expressvpn connect"
alias vpnd="expressvpn disconnect"
alias vpns="expressvpn status"

# Python
# Activate the default environment
alias penv="source ~/rp/penv/bin/activate"
alias jlab="source ~/rp/penv/bin/activate &&jupyter lab"
alias treep='tree -P "*.py"  -I "__pycache__"'
# Activate a virtual env
alias sv="source .venv/bin/activate"
# Function to start ipython in a virtual env, unless an env is already started
p() {
      local python_bin

      # Prefer local .venv in current directory
      if [ -x ".venv/bin/python" ]; then
          echo "Using local venv '$(pwd)/.venv'"
          python_bin=".venv/bin/python"
      # Fall back to active venv, but validate it exists
      elif [ -n "$VIRTUAL_ENV" ] && [ -x "$VIRTUAL_ENV/bin/python" ]; then
          echo "venv environment '$VIRTUAL_ENV' is already active"
          python_bin="$VIRTUAL_ENV/bin/python"
      elif [ -n "$CONDA_DEFAULT_ENV" ]; then
          echo "Conda environment '$CONDA_DEFAULT_ENV' is already active"
          python_bin="python"
      elif command -v pyenv >/dev/null 2>&1 && [ "$(pyenv version-name)" != "system" ]; then
          echo "pyenv environment '$(pyenv version-name)' is already active"
          python_bin="python"
      else
          source ~/rp/penv/bin/activate
          python_bin="python"
      fi

      "$python_bin" -m IPython
  }
# Environment variables
eval "$(direnv hook bash)"
# Paths for python data
export BIOTRADE_DATA="$HOME/repos/forobs/biotrade_data/"
export DEFORESTFOOT_DATA="$HOME/repos/forobs/deforestfoot_data/"
# export BIOTRADE_DATABASE_URL="postgresql://rdb@localhost:5433/biotrade"
export COBWOOD_DATA="$HOME/repos/cobwood_data/"
export EU_CBM_AIDB="$HOME/repos/eu_cbm/eu_cbm_aidb/"
export EU_CBM_DATA="$HOME/repos/eu_cbm/eu_cbm_data/"
export FOREST_PULLER_CACHE="$HOME/rp/puller_cache/"
export OBS3DF_METHODS="$HOME/repos/forobs/obs3df_methods"
export TIMBA_DATA_DIR="$HOME/eu_cbm/TiMBA_Data"

# Paths for python modules in development
export PYTHONPATH="$HOME/repos/autopaths/":$PYTHONPATH
export PYTHONPATH="$HOME/repos/bioeconomy_notes/src/":$PYTHONPATH
export PYTHONPATH="$HOME/repos/cbmcfs3_runner/":$PYTHONPATH
export PYTHONPATH="$HOME/repos/cobwood/":$PYTHONPATH
export PYTHONPATH="$HOME/repos/forobs/deforestfoot/":$PYTHONPATH
export PYTHONPATH="$HOME/repos/env_impact_imports/":$PYTHONPATH
export PYTHONPATH="$HOME/repos/eu_cbm/cbm_defaults/":$PYTHONPATH
export PYTHONPATH="$HOME/repos/eu_cbm/eu_cbm_hat/":$PYTHONPATH
export PYTHONPATH="$HOME/repos/eu_cbm/libcbm_py/":$PYTHONPATH
export PYTHONPATH="$HOME/repos/forest_puller/":$PYTHONPATH
export PYTHONPATH="$HOME/repos/forobs/biotrade/":$PYTHONPATH
export PYTHONPATH="$HOME/repos/plumbing/":$PYTHONPATH

# Make conda available
if [ -f /opt/conda/etc/profile.d/conda.sh ]; then
    source /opt/conda/etc/profile.d/conda.sh
fi

# Create tag files for an R project, from within an R project's R folder
rtags() {
    echo "This function should be called from within an R project's R folder."
    Rscript -e "rtags(ofile = 'et'); nvimcom::etags2ctags('et', 'tags'); unlink('et')"  
    echo $'\n\nTags in ' $PWD && cat tags
}
# Create tag files for the most commonly used R projects
rtagsall() {
    cd ~/rp/eutradeflows/R  && rtags
    cd ~/rp/FAOSTATpackage/FAOSTAT/R/ && rtags
    cd ~/rp/tradeflows/R  && rtags
}
# Enable bracketed paste in vim
# https://vi.stackexchange.com/questions/25311/how-to-activate-bracketed-paste-mode-in-gnome-terminal-for-vim?noredirect=1#comment44475_25311
# It's actually better to enable this in the gnome shell in fact https://superuser.com/a/870547/419414
# export TERM=xterm-256color


# add local bin to the path
export PATH=~/.local/bin:$PATH

# Enable git autocompletion
source /usr/share/bash-completion/completions/git

resize >/dev/null

# Time zone
export TZ='Europe/Rome'

# Hohenheim
export HOH_USERNAME=illel78
alias teamdir='~/rp/uhoh/bioeconomy_projects/tools/projektverzeichnis/mount_cifs.sh team && ls -la ~/cifs_520m | head -30'
alias cds='cd ~/rp/uhoh/bioeconomy_courses/courses/ws26_27/' # Current semester

# pandocpdf and pandochtml compile a markdown file to /tmp and open it. They
# used to be a function plus two aliases here, but aliases do not exist in the
# non-interactive shell that vim's :! uses, so they now live in
# ~/rp/paulrougieux.github.io/scripts/pandoctmp with two symlinks from
# ~/.local/bin (already added to PATH above).
#


# psync: pull <server>:<path> to the same path on this laptop.
# Usage: psync <server>:~/level_1/level_2/level_3[/...] [extra rsync options]
psync() {
    if [[ "$1" != ?*:* ]]; then
        echo "usage: psync <server>:<path> [rsync options]" >&2
        return 1
    fi
    local host="${1%%:*}" path="${1#*:}"
    shift
    path="${path/#\~/$HOME}"   # flower:~/x → /home/paul/x
    path="${path%/}"           # plot/ → plot, so the files don't land one level up
    # Only sync deep in the tree, at least /home/paul/level_1/level_2/level_3
    case "$path" in
        "$HOME"/?*/?*/?*) ;;
        *) echo "psync: '$path' is not at least ~/level_1/level_2/level_3" >&2
           return 1 ;;
    esac
    local parent; parent="$(dirname -- "$path")"
    # Skip the files git tracks on this laptop: code comes through git, not rsync.
    # Only outputs (untracked or git-ignored files) are pulled. PSYNC_ALL=1 pulls all.
    local tracked=""
    if [ -z "$PSYNC_ALL" ]; then
        tracked="$(git -C "$parent" ls-files -z -- "${path##*/}" 2>/dev/null | tr '\0' '\n')"
    fi
    if [ -n "$tracked" ]; then
        echo "psync: skipping $(wc -l <<< "$tracked") files tracked by git on this laptop" >&2
    fi
    rsync -avzu --mkpath --info=skip1 \
        --exclude='.git/' --exclude='.snakemake/' \
        --exclude='.venv/' --exclude='venv/' --exclude='__pycache__/' \
        --exclude-from=<(printf '%s\n' "$tracked" | sed '/^$/d; s/[[*?\\]/\\&/g; s|^|/|') \
        "$@" \
        "$host:$path" "$parent/" || return
    # Go to the synced directory, or to the directory that holds the synced file
    [ -d "$path" ] || path="$(dirname -- "$path")"
    if [ -d "$path" ]; then cd -- "$path"; fi
}

# Shortcuts: fsync <path> = psync flower:<path>, gsync <path> = psync gams1:<path>
fsync() { psync "flower:$1" "${@:2}"; }
gsync() { psync "gams1:$1" "${@:2}"; }
