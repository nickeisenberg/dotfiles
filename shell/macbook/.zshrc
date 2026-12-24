export ZSH="$HOME/.oh-my-zsh"
if [[ ! -d $ZSH ]]; then
    echo "~/.oh-my-zsh is not found. Cloning now."
    git clone https://github.com/ohmyzsh/ohmyzsh.git $ZSH
fi

ZSH_THEME="robbyrussell"

zstyle ':omz:update' mode disabled  # disable automatic updates

# Uncomment the following line if pasting URLs and other text is messed up.
# DISABLE_MAGIC_FUNCTIONS="true"

# Uncomment the following line if you want to disable marking untracked files
# under VCS as dirty. This makes repository status check for large repositories
# much, much faster.
# DISABLE_UNTRACKED_FILES_DIRTY="true"

HIST_STAMPS="yyyy-mm-dd"

# Standard plugins can be found in $ZSH/plugins/
plugins=(git)

source $ZSH/oh-my-zsh.sh

#--------------------------------------------------
# Alias
#--------------------------------------------------
alias ipython='python3 -m IPython'
alias python='python3'
alias ll='ls -alF'
alias la='ls -A'
alias l='ls -CFl '
#--------------------------------------------------

#--------------------------------------------------
# Lazy loading nvm, node and npm as it takes for ever on start.
#--------------------------------------------------
load_nvm() {
    export NVM_DIR="$HOME/.nvm"
    [ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"
    [ -s "$NVM_DIR/bash_completion" ] && \. "$NVM_DIR/bash_completion"
}

LAZY_LOAD_NVM=false
if ! $LAZY_LOAD_NVM; then
    load_nvm
else
    lazy_load_nvm_on_call() {
        local CMD=$1
        shift
        if [[ -z "$NVM_DIR" ]]; then
            load_nvm
        fi
    
        if [[ "$CMD" == "nvm" ]]; then
            eval "$CMD" "$@"
        else
            command "$CMD" "$@"
        fi
    }
    
    nvm() {
        lazy_load_nvm_on_call nvm "$@"
        unset -f nvm 
    }
    
    npm() {
        lazy_load_nvm_on_call npm "$@"
        unset -f npm
    }
    
    node() {
        lazy_load_nvm_on_call node "$@"
        unset -f node 
    }
fi
#--------------------------------------------------

#--------------------------------------------------
# PATHS
#--------------------------------------------------
if [[ -n $SSH_CONNECTION ]]; then
  export EDITOR='vim'
else
  export EDITOR='nvim'
fi

export EDITOR='nvim'
export SUDO_EDITOR="nvim"
export PATH="$HOME/.local/bin:$PATH"
# MacPorts (appended so Homebrew's /usr/local/bin still wins on name clashes)
export PATH="$PATH:/opt/local/bin:/opt/local/sbin"
#--------------------------------------------------

# venvman
export VENVMAN_ROOT_DIR="/Users/nickeisenberg/.venvman" && . "${VENVMAN_ROOT_DIR}/venvman/src/main.sh"
