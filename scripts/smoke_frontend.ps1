param(
    [string]$BaseUrl = "http://127.0.0.1:5005",
    [int]$TimeoutSec = 20
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"
$script:SmokeSession = New-Object Microsoft.PowerShell.Commands.WebRequestSession

function Write-Step {
    param([string]$Message)
    Write-Host "`n=== $Message ===" -ForegroundColor Cyan
}

function Test-FrontendEndpoint {
    param(
        [string]$Path,
        [string]$Name,
        [string[]]$ExpectedContent = @(),
        [int[]]$ExpectedStatusCodes = @(200),
        [string]$ExpectedLocationPrefix = ""
    )

    $url = "$BaseUrl$Path"
    $statusCode = 0
    $content = ""
    $location = ""
    $finalPathAndQuery = ""

    try {
        $response = Invoke-WebRequest -Method "GET" -Uri $url -TimeoutSec $TimeoutSec -UseBasicParsing -MaximumRedirection 0 -WebSession $script:SmokeSession -ErrorAction Stop
        $statusCode = [int]$response.StatusCode
        $location = [string]$response.Headers["Location"]
        if ($response.BaseResponse -and $response.BaseResponse.ResponseUri) {
            $finalPathAndQuery = "$($response.BaseResponse.ResponseUri.AbsolutePath)$($response.BaseResponse.ResponseUri.Query)"
        }
        if ($null -ne $response.Content) {
            $content = [string]$response.Content
        }
    }
    catch {
        if ($_.Exception.Response) {
            $rawResponse = $_.Exception.Response
            if ($rawResponse.StatusCode) {
                $statusCode = [int]$rawResponse.StatusCode
            }
            if ($rawResponse.Headers) {
                $location = [string]$rawResponse.Headers["Location"]
            }
            if ($rawResponse.ResponseUri) {
                $finalPathAndQuery = "$($rawResponse.ResponseUri.AbsolutePath)$($rawResponse.ResponseUri.Query)"
            }
        }

        if ($statusCode -eq 0) {
            Write-Host "Error en validación frontend: $Name ($url)" -ForegroundColor Red
            throw
        }
    }

    $redirectWasFollowed = $false
    if (
        $statusCode -eq 200 -and
        ($ExpectedStatusCodes -contains 302) -and
        (-not [string]::IsNullOrWhiteSpace($ExpectedLocationPrefix)) -and
        (-not [string]::IsNullOrWhiteSpace($finalPathAndQuery)) -and
        $finalPathAndQuery.StartsWith($ExpectedLocationPrefix)
    ) {
        $redirectWasFollowed = $true
    }

    if (($ExpectedStatusCodes -notcontains $statusCode) -and (-not $redirectWasFollowed)) {
        $allowed = ($ExpectedStatusCodes -join ', ')
        throw "Estado HTTP inesperado: $statusCode. Esperado: $allowed"
    }

    if (-not [string]::IsNullOrWhiteSpace($ExpectedLocationPrefix) -and -not $redirectWasFollowed) {
        if ([string]::IsNullOrWhiteSpace($location) -or -not $location.StartsWith($ExpectedLocationPrefix)) {
            throw "Redireccion inesperada. Location actual: '$location'. Esperado prefijo: '$ExpectedLocationPrefix'"
        }
    }

    foreach ($fragment in $ExpectedContent) {
        if (-not $content.Contains($fragment)) {
            throw "No se encontro el contenido esperado '$fragment' en $Path"
        }
    }

    Write-Host "$Name OK ($statusCode)"
}

Write-Step "Smoke Frontend"

Test-FrontendEndpoint -Path "/frontend" -Name "Frontend Home" -ExpectedContent @("Vista multirrol")
Test-FrontendEndpoint -Path "/frontend/admin" -Name "Frontend Admin (protegido)" -ExpectedStatusCodes @(200, 302)
Test-FrontendEndpoint -Path "/frontend/coach" -Name "Frontend Coach (protegido)" -ExpectedStatusCodes @(200, 302)
Test-FrontendEndpoint -Path "/frontend/athlete" -Name "Frontend Athlete (protegido)" -ExpectedStatusCodes @(200, 302)
Test-FrontendEndpoint -Path "/static/css/main.css" -Name "CSS principal" -ExpectedContent @(":root")
Test-FrontendEndpoint -Path "/static/js/main.js" -Name "JS principal" -ExpectedContent @("DOMContentLoaded")

$dashboard = Invoke-RestMethod -Method "GET" -Uri "$BaseUrl/frontend/dashboard-data" -TimeoutSec $TimeoutSec -WebSession $script:SmokeSession
if ($null -eq $dashboard.stats -or $null -eq $dashboard.modules) {
    throw "El endpoint /frontend/dashboard-data no devolvió stats/modules"
}

Write-Host "Dashboard data OK. Athletes: $($dashboard.stats.athletes), Modules: $($dashboard.modules.Count)"
Write-Host "`nSmoke test frontend finalizado correctamente." -ForegroundColor Green
