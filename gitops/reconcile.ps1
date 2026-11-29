param(
    [switch]$Watch
)

$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)

function Reconcile {
    Write-Host "========================================"
    Write-Host "GITOPS - RECONCILIACION DEL ESTADO"
    Write-Host (Get-Date -Format o)

    git fetch origin main
    if ($LASTEXITCODE -ne 0) {
        throw "Error consultando GitHub"
    }

    $local = git rev-parse HEAD
    $remote = git rev-parse origin/main

    if (git status --porcelain) {
        throw "Existen cambios locales sin confirmar"
    }

    if ($local -ne $remote) {
        git merge --ff-only origin/main
        if ($LASTEXITCODE -ne 0) {
            throw "No se pudo actualizar el repositorio"
        }
    }

    Write-Host "Revision deseada: $remote"

    docker compose -f compose.monitoring.yaml up -d --build --wait --wait-timeout 120

    if ($LASTEXITCODE -ne 0) {
        throw "Error durante la reconciliacion"
    }

    $health = Invoke-RestMethod http://localhost:8000/api/health

    if ($health.estado -ne "ok") {
        throw "Health check no satisfactorio"
    }

    docker compose -f compose.monitoring.yaml ps

    Write-Host "ESTADO DESEADO: APLICADO"
    Write-Host "HEALTH CHECK: OK"
    Write-Host "RECONCILIACION GITOPS: EXITOSA"
}

do {
    Reconcile

    if ($Watch) {
        Start-Sleep -Seconds 60
    }
} while ($Watch)

