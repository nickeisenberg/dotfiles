source ~/.bashrc

# python path
# PATH="/Library/Frameworks/Python.framework/Versions/3.10/bin:${PATH}"
# export PATH

# add mysql to path
export PATH=${PATH}:/usr/local/mysql/bin/
alias mysqlstart='sudo /usr/local/mysql/support-files/mysql.server start'
alias mysqlstop='sudo /usr/local/mysql/support-files/mysql.server stop' 

# add texlive to path for vscode
export PATH=${PATH}:/usr/local/texlive/2022/bin/universal-darwin/

##
# Your previous /Users/nickeisenberg/.bash_profile file was backed up as /Users/nickeisenberg/.bash_profile.macports-saved_2026-12-19_at_19:55:26
##

# MacPorts Installer addition on 2026-12-19_at_19:55:26: adding an appropriate PATH variable for use with MacPorts.
export PATH="/opt/local/bin:/opt/local/sbin:$PATH"
# Finished adapting your PATH environment variable for use with MacPorts.

