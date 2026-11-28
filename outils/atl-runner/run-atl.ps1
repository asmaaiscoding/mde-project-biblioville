# Exécute privacy2backlog.atl hors Eclipse (ATL 4.9, compilateur ATL2006, EMFVM).
# Prérequis : Java 17+, Maven, Python 3. Usage (depuis la racine du projet) :
#   powershell -File outils\atl-runner\run-atl.ps1
$ErrorActionPreference = "Stop"
$runner = $PSScriptRoot
$root = Resolve-Path "$runner\..\.."

# 1. Bundles ATL (absents de Maven Central) depuis le dépôt p2 officiel
$base = "https://download.eclipse.org/mmt/atl/updates/releases/4.9.0/plugins/"
New-Item -ItemType Directory -Force "$runner\lib" | Out-Null
foreach ($n in "common", "core", "core.emf", "engine", "engine.emfvm", "engine.emfvm.launch", "dsls", "emftvm") {
    $f = "org.eclipse.m2m.atl.${n}_4.9.0.v202312070913.jar"
    if (-not (Test-Path "$runner\lib\$f")) { curl.exe -sL -o "$runner\lib\$f" "$base$f" }
}

# 2. Dépendances EMF / Eclipse / ANTLR, signatures retirées (classpath plat)
if (-not (Test-Path "$runner\target\deps")) {
    Push-Location $runner
    mvn -q dependency:copy-dependencies "-DoutputDirectory=target/deps"
    Pop-Location
    python "$runner\unsign_jars.py" "$runner\target\deps"
}

# 3. Compilation du lanceur puis exécution
$cp = ((Get-ChildItem "$runner\lib\*.jar", "$runner\target\deps\*.jar").FullName -join ';')
New-Item -ItemType Directory -Force "$runner\target\classes" | Out-Null
javac -encoding UTF-8 -d "$runner\target\classes" -cp $cp "$runner\src\main\java\RunAtl.java"
java -cp "$runner\target\classes;$cp" RunAtl `
    "$root\atl\privacy2backlog.atl" `
    "$root\privacy\privacy.ecore" `
    "$root\userstories\userstories.ecore" `
    "$root\privacy\biblioville.xmi" `
    "$root\atl\backlog_atl.xmi"
