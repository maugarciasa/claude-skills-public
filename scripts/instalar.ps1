# Liga as skills deste repo em ~/.claude/skills (o Claude Code só lê essa pasta).
#   .\scripts\instalar.ps1                      todas, como junction
#   .\scripts\instalar.ps1 -Categoria frontend  só uma categoria
#   .\scripts\instalar.ps1 -Skill shadcn,video  só estas
#   .\scripts\instalar.ps1 -Copiar              copia em vez de junction (o repo pode sair do disco)
# Entrada que já existe em ~/.claude/skills é preservada e listada como "ja existe".
param(
    [string[]]$Skill,
    [string[]]$Categoria,
    [switch]$Copiar,
    [string]$Destino = (Join-Path $HOME '.claude\skills')
)
$ErrorActionPreference = 'Stop'
$raiz = Join-Path (Split-Path $PSScriptRoot -Parent) 'skills'
New-Item -ItemType Directory -Path $Destino -Force | Out-Null

$feitas = 0; $puladas = @()
foreach ($cat in Get-ChildItem $raiz -Directory) {
    if ($Categoria -and $cat.Name -notin $Categoria) { continue }
    foreach ($sk in Get-ChildItem $cat.FullName -Directory) {
        if ($Skill -and $sk.Name -notin $Skill) { continue }
        if ($sk.Name -like 'ponytail*') { continue }  # vem do plugin ponytail@ponytail; junction carregaria uma segunda cópia
        if ($sk.Name -eq 'browser-harness') { continue }  # CLI abandonado (SETUP.md); fica no repo só como espelho
        $alvo = Join-Path $Destino $sk.Name
        if (Test-Path $alvo) { $puladas += $sk.Name; continue }
        if ($Copiar) { Copy-Item $sk.FullName $alvo -Recurse }
        else { New-Item -ItemType Junction -Path $alvo -Target $sk.FullName | Out-Null }
        $feitas++
    }
}
"instaladas: $feitas ($(if ($Copiar) { 'copia' } else { 'junction' })) em $Destino"
if ($puladas) { "ja existe (preservadas): " + ($puladas -join ', ') }
