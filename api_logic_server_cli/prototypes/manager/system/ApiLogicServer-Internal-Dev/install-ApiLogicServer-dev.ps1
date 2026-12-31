
param(
    [Parameter()]
    [String]$IDE
)

# $SRA="venv/lib/python3.12/site-packages/api_logic_server_cli/create_from_model/safrs-react-admin-npm-build"

$venvPath = "venv\Lib\site-packages"
$SRA = Join-Path $venvPath "api_logic_server_cli\create_from_model\safrs-react-admin-npm-build"

if (Test-Path -Path $SRA) {
    Write-Output " "
    Write-Output "(SRA location verified)"
    Write-Output " "
} else {
    Write-Output " "
    Write-Output "Safrs React Admin (SRA) not found - please fix line above for $SRA"
    Write-Output " "
    Exit 1
}

$clonedocs = $true
Write-Output "IDE specified as: $IDE"

if($IDE -eq "") {
    Write-Output " "
    Write-Output "Installs dev version of ApiLogicServer and safrs-react-admin (version 7.0.15)"
    Write-Output "   .. vscode option creates venv, and starts vscode on workspace "
    Write-Output "   .. See: https://apilogicserver.github.io/Docs/Architecture-Internals"
    Write-Output " "
    Write-Output " IMPORTANT - create a folder, then install:"
    Write-Output "   > mkdir ApiLogicServer"
    Write-Output "   > pip install ApiLogicServer"
    Write-Output " "
    Write-Output "   > .\system\ApiLogicServer-Internal-Dev\install-ApiLogicServer-dev.ps1 vscode"
    Write-Output " "
    Write-Output "Heads up:"
    Write-Output "  * With vscode, this opens one VS Code window when it finishes: org_git/org_git.code-workspace"
    Write-Output "      (needs the VS Code 'code' command; with pycharm or x, open the workspace yourself)"
    Write-Output "  * Its genai-logic folder (the BLT Manager) shows as missing until you run your first BLT"
    Write-Output " "
    Exit
}
ls
Write-Output " "
Write-Output "Heads up:"
Write-Output "  * With vscode, this opens one VS Code window when it finishes: org_git/org_git.code-workspace"
Write-Output "      (needs the VS Code 'code' command; with pycharm or x, open the workspace yourself)"
Write-Output "  * Its genai-logic folder (the BLT Manager) shows as missing until you run your first BLT"
Write-Output " "
$Ready= Read-Host -Prompt "Verify $((Get-Location).Path)\ApiLogicServer-dev does not exist, and [Enter] install *dev* version of ApiLogicServer for $IDE> "
Set-PSDebug -Trace 0

if (Test-Path -Path "ApiLogicServer-dev") {
    Write-Output " "
    Write-Output "Really, ApiLogicServer-dev must not exist"
    Write-Output " "
    Exit 1
}

$mgrRoot = (Get-Location).Path   # Manager root: holds system/ApiLogicServer-Internal-Dev/container-volumes-template
mkdir ApiLogicServer-dev
cd ApiLogicServer-dev
mkdir servers    # good place to create ApiLogicProjects
mkdir build_and_test
mkdir org_git  # git clones from org ApiLogicServer here

# persistent home for any docker/podman bind-mount volumes (Kafka data, etc.) that
# must survive Manager workspace rebuilds - nothing under build_and_test/ is safe for
# this, since a clean Manager rebuild (or a fresh BLT-created workspace) wipes it.
# copy the template (gold: system/ApiLogicServer-Internal-Dev/container-volumes-template)
mkdir container-volumes
$volumesTemplate = Join-Path $mgrRoot "system/ApiLogicServer-Internal-Dev/container-volumes-template"
if (Test-Path -Path $volumesTemplate) {
    Copy-Item -Path (Join-Path $volumesTemplate "*") -Destination container-volumes -Recurse -Force
} else {
    Write-Output "(container-volumes-template not found under $mgrRoot - container-volumes/ left empty)"
}

# provenance: readme for the dev env, dated now (gold: system/ApiLogicServer-Internal-Dev/readme-ApiLogicServer-dev.md)
$readmeTemplate = Join-Path $mgrRoot "system/ApiLogicServer-Internal-Dev/readme-ApiLogicServer-dev.md"
if (Test-Path -Path $readmeTemplate) {
    (Get-Content -Raw $readmeTemplate).Replace("{{CREATED_DATE}}", (Get-Date -Format "MM/dd/yyyy")).Replace("{{INSTALL_SCRIPT}}", (Join-Path $mgrRoot "system/ApiLogicServer-Internal-Dev/install-ApiLogicServer-dev.ps1")) | Set-Content -NoNewline readme-dev.md
}

cd org_git

if ($clonedocs -eq $true) {
    Write-Output "\n Docs setup (slow) "
    git clone -c core.longpaths=true https://github.com/ApiLogicServer/Docs.git
    cd Docs
    python -m venv venv
    venv\Scripts\activate
    pip -m install -r requirements.txt
    cd ..
} else {
    Write-Output "\n Docs setup DECLINED "
}


# core.longpaths: Windows MAX_PATH is 260; some -src sample paths exceed it in a deep Manager folder, and git
# (unlike the OS's LongPathsEnabled) fails the checkout without it. No effect on mac/linux.
git clone -c core.longpaths=true https://github.com/ApiLogicServer/ApiLogicServer-src.git
git clone -c core.longpaths=true https://github.com/valhuber/LogicBank
git clone -c core.longpaths=true https://github.com/ApiLogicServer/genai-logic-admin
git clone -c core.longpaths=true --branch dev https://github.com/ApiLogicServer/codespaces_mgr   # Codespaces trial repo: work is on dev, main is the released one

# GLA (trial Admin App): its build/ is gitignored, so build it here.  Optional: needs node; a failure does not stop the install
# to use it: APILOGICPROJECT_SRA=<path to org_git\genai-logic-admin\build>
if (Get-Command npm -ErrorAction SilentlyContinue) {
    Push-Location genai-logic-admin
    npm ci
    if ($LASTEXITCODE -eq 0) { npm run build }
    if ($LASTEXITCODE -ne 0) { Write-Output "(genai-logic-admin build failed - later: npm ci, then npm run build)" }
    Pop-Location
} else {
    Write-Output "(npm not found: genai-logic-admin cloned, not built - later: npm ci, then npm run build)"
}

# VSCode workspace: the BLT Manager and all the repos in one window (gold: system/ApiLogicServer-Internal-Dev/org_git.code-workspace)
$workspaceTemplate = Join-Path $mgrRoot "system/ApiLogicServer-Internal-Dev/org_git.code-workspace"
if (Test-Path -Path $workspaceTemplate) {
    Copy-Item $workspaceTemplate org_git.code-workspace
} else {
    Write-Output "(org_git.code-workspace not found under $mgrRoot - workspace not created)"
}

# provenance: record what this dev env was built from (fills {{CLONE_SHAS}} in ..\readme-dev.md)
if (Test-Path -Path ..\readme-dev.md) {
    $dist = Get-ChildItem (Join-Path $mgrRoot "venv\Lib\site-packages") -Directory -Filter "apilogicserver-*.dist-info" -ErrorAction SilentlyContinue | Select-Object -First 1
    $mgrVer = if ($dist) { $dist.Name -replace '^apilogicserver-','' -replace '\.dist-info$','' } else { "unknown" }
    $lines = @("- Manager ApiLogicServer: $mgrVer")
    foreach ($r in "Docs","ApiLogicServer-src","LogicBank","genai-logic-admin","codespaces_mgr") {
        if (Test-Path -Path $r) { $lines += "- ${r}: $(git -C $r rev-parse --short HEAD) ($(git -C $r branch --show-current))" }
    }
    (Get-Content -Raw ..\readme-dev.md).Replace("{{CLONE_SHAS}}", ($lines -join "`n")) | Set-Content -NoNewline ..\readme-dev.md
}

cd ApiLogicServer-src
ls
# $Ready= Read-Host -Prompt "Should be at -src - ready to copy sra build $1> "
cp -r ../../../$SRA api_logic_server_cli/create_from_model/safrs-react-admin-npm-build


if ($IDE -eq "vscode") {
    python -m venv venv
    # pwd
    # ls
    venv\Scripts\activate
    python -m pip install -r requirements.txt
    if (Test-Path -Path ..\org_git.code-workspace) {
        code ..\org_git.code-workspace
    } else {
        code .vscode/ApiLogicServerDev.code-workspace   # just this repo
    }
    Set-PSDebug -Trace 0
    Write-Output ""
    Write-Output "Workspace opened. Its genai-logic folder (the BLT Manager) does not exist yet. To create it:"
    Write-Output "  * Run and Debug > Build Load & Test (ApiLogicServer-src)"
    Write-Output "  * then Ctrl+Shift+P > Developer: Reload Window"
} elseif ($IDE -eq "pycharm") {
    charm .
    Set-PSDebug -Trace 0
    Write-Output "  * Python Interpreter > Add New Environment (default, to create venv)"
    Write-Output "     IMPORTANT - NOT DOCKER"
    Write-Output "  * then open requirements.txt - PyCharm should **Install Requirements**"
    Write-Output "     If this fails, use a terminal to run pip install -r requirements.txt"
} else {
    Write-Output "No IDE started"
}
Write-Output ""
Write-Output "IDEs are preconfigured with run/launch commands to create and run the sample"
Write-Output ""
Write-Output "The BLT Manager and all the repos, in one VSCode window: open ApiLogicServer-dev/org_git/org_git.code-workspace"
Write-Output ""
Write-Output "If a sample uses docker/podman (Kafka, Keycloak), see container-volumes/readme.md - it's a"
Write-Output "rebuild-safe place for volumes that must survive a Manager/BLT rebuild"
Write-Output ""
exit 0
