#!/bin/bash

contains()
  # echo contains check $1 in $2
  case "$1" in
    (*"$2"*) true;;
    (*) false;;
  esac

sra="venv/lib/python3.13/site-packages/api_logic_server_cli/create_from_model/safrs-react-admin-npm-build"
if [ -d $src ] 
then
    echo "\n(SRA location verified)\n" 
else
    echo "\n(SRA location not found)\n" 
    echo "Please fix variable above"
    exit 1
fi

sra_curl="0.2.9/$sra"

ostype=$(uname -a)
if contains "Ubuntu" $ostype; then
  ostype="ubuntu"
fi
# if contains "ubuntu" $ostype; then
#   echo $ostype contains ubuntu
# fi

# normally true, use false for skipping long clone during testing 
clonedocs=true

if [ $# -eq 0 ]
  then
    echo " "
    # echo "shell: $SHELL"
    echo "Installs ApiLogicServer Dev Src and safrs-react-admin on $ostype (version 7.0.15)\n"
    echo "  .. vscode option creates venv, and starts vscode on workspace"
    echo "  .. See: https://apilogicserver.github.io/Docs/Architecture-Internals"
    echo "  .. Installer Version 14.05.04 - copies sra from mgr venv -> dev src"
    echo " "
    echo "   > cd manager # you are probably already there"
    echo "   > sh system/ApiLogicServer-Internal-Dev/install-ApiLogicServer-dev.sh [ vscode | charm | x ]"
    echo " "
    echo "Heads up:"
    echo "  * With vscode, this opens one VS Code window when it finishes: org_git/org_git.code-workspace"
    echo "      (needs the VS Code 'code' command; with charm or x, open the workspace yourself)"
    echo "  * Its genai-logic folder (the BLT Manager) shows as missing until you run your first BLT"
    echo " "
    exit 0
  else
    ls
    echo " "
    echo "Heads up:"
    echo "  * With vscode, this opens one VS Code window when it finishes: org_git/org_git.code-workspace"
    echo "      (needs the VS Code 'code' command; with charm or x, open the workspace yourself)"
    echo "  * Its genai-logic folder (the BLT Manager) shows as missing until you run your first BLT"
    echo " "
    read -p "Verify $(pwd)/ApiLogicServer-dev does not exist, and [Enter] install *dev* version of ApiLogicServer for $1> "
    if [ -d "ApiLogicServer-dev" ] 
    then
        echo "\nReally, ApiLogicServer-dev must not exist\n" 
        exit 1
    fi
    mgr_root=$(pwd)   # Manager root: holds system/ApiLogicServer-Internal-Dev/container-volumes-template
    set -x
    mkdir ApiLogicServer-dev
    cd ApiLogicServer-dev
    mkdir servers    # good place to create test ApiLogicProjects
    mkdir build_and_test
    mkdir org_git  # git clones from org ApiLogicServer here

    # persistent home for any docker/podman bind-mount volumes (Kafka data, etc.) that
    # must survive Manager workspace rebuilds - nothing under build_and_test/ is safe for
    # this, since a clean Manager rebuild (or a fresh BLT-created workspace) wipes it.
    # copy the template (gold: system/ApiLogicServer-Internal-Dev/container-volumes-template)
    mkdir container-volumes
    if [ -d "$mgr_root/system/ApiLogicServer-Internal-Dev/container-volumes-template" ]
    then
        cp -R "$mgr_root/system/ApiLogicServer-Internal-Dev/container-volumes-template/." container-volumes/
    else
        echo "(container-volumes-template not found under $mgr_root - container-volumes/ left empty)"
    fi

    # provenance: readme for the dev env, dated now (gold: system/ApiLogicServer-Internal-Dev/readme-ApiLogicServer-dev.md)
    if [ -f "$mgr_root/system/ApiLogicServer-Internal-Dev/readme-ApiLogicServer-dev.md" ]
    then
        sed -e "s|{{CREATED_DATE}}|$(date +%m/%d/%Y)|" -e "s|{{INSTALL_SCRIPT}}|$mgr_root/system/ApiLogicServer-Internal-Dev/install-ApiLogicServer-dev.sh|" "$mgr_root/system/ApiLogicServer-Internal-Dev/readme-ApiLogicServer-dev.md" > readme-dev.md
    fi

    cd org_git

    if [ "$clonedocs" = true ]
      then
        git clone https://github.com/ApiLogicServer/Docs
        cd Docs
        python3 -m venv venv       # may require python -m venv venv
        if contains "ubuntu" $ostype; then
          echo $ostype contains ubuntu
          . venv/bin/activate
        else
          echo $ostype does not contain ubuntu
          source venv/bin/activate   # windows venv\Scripts\activate
        fi
        pip install -r requirements.txt
        cd ..
    fi
    
    git clone https://github.com/ApiLogicServer/ApiLogicServer-src.git
    git clone https://github.com/valhuber/LogicBank
    git clone https://github.com/ApiLogicServer/genai-logic-admin
    git clone --branch dev https://github.com/ApiLogicServer/codespaces_mgr   # Codespaces trial repo: work is on dev, main is the released one

    # GLA (trial Admin App): its build/ is gitignored, so build it here.  Optional: needs node; a failure does not stop the install
    # to use it: APILOGICPROJECT_SRA=<path to org_git/genai-logic-admin/build>
    if command -v npm >/dev/null 2>&1
    then
        (cd genai-logic-admin && npm ci && npm run build) || echo "(genai-logic-admin build failed - later: npm ci && npm run build)"
    else
        echo "(npm not found: genai-logic-admin cloned, not built - later: npm ci && npm run build)"
    fi

    # VSCode workspace: the BLT Manager and all the repos in one window (gold: system/ApiLogicServer-Internal-Dev/org_git.code-workspace)
    if [ -f "$mgr_root/system/ApiLogicServer-Internal-Dev/org_git.code-workspace" ]
    then
        cp "$mgr_root/system/ApiLogicServer-Internal-Dev/org_git.code-workspace" org_git.code-workspace
    else
        echo "(org_git.code-workspace not found under $mgr_root - workspace not created)"
    fi

    # provenance: record what this dev env was built from (fills {{CLONE_SHAS}} in ../readme-dev.md)
    if [ -f ../readme-dev.md ]
    then
        mgr_ver=$(ls "$mgr_root/venv/lib/python3.13/site-packages" 2>/dev/null | grep -i '^apilogicserver-.*dist-info' | sed -e 's/^[Aa]pi[Ll]ogic[Ss]erver-//' -e 's/\.dist-info$//')
        {
          echo "- Manager ApiLogicServer: ${mgr_ver:-unknown}"
          for r in Docs ApiLogicServer-src LogicBank genai-logic-admin codespaces_mgr
          do
            [ -d "$r" ] && echo "- $r: $(git -C $r rev-parse --short HEAD) ($(git -C $r branch --show-current))"
          done
        } > ../clone_shas.tmp
        awk '/\{\{CLONE_SHAS\}\}/ { while ((getline line < "../clone_shas.tmp") > 0) print line; next } { print }' ../readme-dev.md > ../readme-dev.md.new
        mv ../readme-dev.md.new ../readme-dev.md
        rm ../clone_shas.tmp
    fi
    
    cd ApiLogicServer-src
    echo "\ncopying $sra --> ApiLogicServer"
    cp -r ../../../$sra api_logic_server_cli/create_from_model/safrs-react-admin-npm-build
    
    #
    #
    # read -p "Installed - ready to launch IDE..."
    if [ "$1" = "vscode" ]
      then
        python3 -m venv venv       # may require python -m venv venv
        # pwd
        # ls
        . venv/bin/activate
        # read -p "venv created; do optional pre-installs now $1> "
        python3 -m pip install -r requirements.txt    # you may need to use pip3, or restart your terminal session
        if [ -f ../org_git.code-workspace ]
        then
            code ../org_git.code-workspace
        else
            code .vscode/ApiLogicServerDev.code-workspace   # just this repo
        fi
        set +x
        echo ""
        echo "Workspace opened. Its genai-logic folder (the BLT Manager) does not exist yet. To create it:"
        echo "  * Run and Debug > Build Load & Test (ApiLogicServer-src)"
        echo "  * then Cmd/Ctrl+Shift+P > Developer: Reload Window"
    elif [ "$1" = "charm" ]
    then
        charm .
        set +x
        echo "  * Python Interpreter > Add New Environment (default, to create venv)"
        echo "     IMPORTANT - NOT DOCKER"
        echo "  * then open requirements.txt - PyCharm should **Install Requirements**"
        echo "     If this fails, use a terminal to run pip install -r requirements.txt"
    else
      set +x
    fi
    echo ""
    echo "IDEs are preconfigured with run/launch commands to create and run the sample"
    echo ""
    echo "ApiLogicServer/react-admin contains shell burn-and-rebuild-react-admin"
    echo ""
    echo "The BLT Manager and all the repos, in one VSCode window: open ApiLogicServer-dev/org_git/org_git.code-workspace"
    echo ""
    echo "If a sample uses docker/podman (Kafka, Keycloak), see container-volumes/readme.md - it's a"
    echo "rebuild-safe place for volumes that must survive a Manager/BLT rebuild"
    echo ""
    exit 0
fi
