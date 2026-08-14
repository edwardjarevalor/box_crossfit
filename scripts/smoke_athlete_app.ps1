param(
    [string]$BaseUrl = "http://127.0.0.1:5005",
    [string]$Username = "",
    [string]$Password = "",
    [string]$Date = "",
    [double]$PaymentAmount = 1.0,
    [string]$ReceiptUrl = "https://example.com/receipt-test.png",
    [switch]$SkipPayment,
    [switch]$SkipProfileUpdate,
    [switch]$FrontendOnly
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Write-Step {
    param([string]$Message)
    Write-Host "`n=== $Message ===" -ForegroundColor Cyan
}

function Invoke-Api {
    param(
        [string]$Method,
        [string]$Url,
        [hashtable]$Headers,
        $Body = $null
    )

    $jsonBody = $null
    if ($null -ne $Body) {
        $jsonBody = $Body | ConvertTo-Json -Depth 10
    }

    try {
        if ($null -ne $jsonBody) {
            return Invoke-RestMethod -Method $Method -Uri $Url -Headers $Headers -ContentType "application/json" -Body $jsonBody
        }
        return Invoke-RestMethod -Method $Method -Uri $Url -Headers $Headers
    }
    catch {
        Write-Host "Error en $Method $Url" -ForegroundColor Red
        if ($_.Exception.Response -and $_.Exception.Response.GetResponseStream()) {
            $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
            $reader.BaseStream.Position = 0
            $reader.DiscardBufferedData()
            $raw = $reader.ReadToEnd()
            if ($raw) {
                Write-Host "Respuesta de error:" -ForegroundColor Yellow
                Write-Host $raw
            }
        }
        throw
    }
}

function Test-FrontendEndpoint {
    param(
        [string]$Url,
        [string]$Name
    )

    try {
        $response = Invoke-WebRequest -Method "GET" -Uri $Url -UseBasicParsing
        if ($response.StatusCode -lt 200 -or $response.StatusCode -ge 300) {
            throw "Estado HTTP inesperado: $($response.StatusCode)"
        }
        Write-Host "$Name OK ($($response.StatusCode))"
    }
    catch {
        Write-Host "Error en validación frontend: $Name ($Url)" -ForegroundColor Red
        throw
    }
}

if ($FrontendOnly) {
    Write-Step "Smoke Frontend (sin login)"

    Test-FrontendEndpoint -Url "$BaseUrl/frontend" -Name "Frontend Home"
    Test-FrontendEndpoint -Url "$BaseUrl/frontend/admin" -Name "Frontend Admin"
    Test-FrontendEndpoint -Url "$BaseUrl/frontend/coach" -Name "Frontend Coach"
    Test-FrontendEndpoint -Url "$BaseUrl/frontend/athlete" -Name "Frontend Athlete"
    Test-FrontendEndpoint -Url "$BaseUrl/static/css/main.css" -Name "CSS principal"
    Test-FrontendEndpoint -Url "$BaseUrl/static/js/main.js" -Name "JS principal"

    $dashboard = Invoke-Api -Method "GET" -Url "$BaseUrl/frontend/dashboard-data" -Headers @{}
    if ($null -eq $dashboard.stats -or $null -eq $dashboard.modules) {
        throw "El endpoint /frontend/dashboard-data no devolvió stats/modules"
    }

    Write-Host "Dashboard data OK. Athletes: $($dashboard.stats.athletes), Modules: $($dashboard.modules.Count)"
    Write-Host "`nSmoke test frontend finalizado correctamente." -ForegroundColor Green
    exit 0
}

if ([string]::IsNullOrWhiteSpace($Username) -or [string]::IsNullOrWhiteSpace($Password)) {
    Write-Host "Uso:" -ForegroundColor Yellow
    Write-Host ".\scripts\smoke_athlete_app.ps1 -Username TU_USUARIO -Password TU_PASSWORD"
    Write-Host "Opcional: -Date 2026-07-25 -PaymentAmount 10 -SkipPayment -SkipProfileUpdate"
    Write-Host "Frontend solo: .\scripts\smoke_athlete_app.ps1 -FrontendOnly -BaseUrl http://127.0.0.1:5010"
    exit 1
}

if ([string]::IsNullOrWhiteSpace($Date)) {
    $Date = (Get-Date).ToString("yyyy-MM-dd")
}

Write-Step "1) Login"
$loginBody = @{
    username = $Username
    password = $Password
}
$login = Invoke-Api -Method "POST" -Url "$BaseUrl/auth/login" -Headers @{} -Body $loginBody
$token = $login.token
if ([string]::IsNullOrWhiteSpace($token)) {
    throw "No se obtuvo token en login"
}
$headers = @{ Authorization = "Bearer $token" }
Write-Host "Login OK. Rol: $($login.role)"

Write-Step "2) Perfil y navegación"
$me = Invoke-Api -Method "GET" -Url "$BaseUrl/auth/me" -Headers $headers
$nav = Invoke-Api -Method "GET" -Url "$BaseUrl/auth/navigation" -Headers $headers
Write-Host "Usuario: $($me.user.username)"
Write-Host "Vista: $($nav.view)"

Write-Step "3) Home atleta"
$home = Invoke-Api -Method "GET" -Url "$BaseUrl/athlete-app/home?date=$Date" -Headers $headers
Write-Host "Home OK. Fecha: $($home.date)"

Write-Step "4) Disponibilidad de clases"
$availability = Invoke-Api -Method "GET" -Url "$BaseUrl/athlete-app/class-booking/availability?date=$Date" -Headers $headers
Write-Host "Items disponibilidad: $($availability.count)"

$reservationId = $null
$selectedClassId = $null
$selectedScheduleId = $null

if ($availability.items -and $availability.items.Count -gt 0) {
    $firstAvailable = $availability.items | Where-Object { $_.is_available -eq $true } | Select-Object -First 1
    if ($null -ne $firstAvailable) {
        $selectedClassId = $firstAvailable.class.id_class
        $selectedScheduleId = $firstAvailable.schedule.id_schedule
    }
}

if ($null -ne $selectedClassId -and $null -ne $selectedScheduleId) {
    Write-Step "5) Reservar clase"
    $reserveBody = @{
        id_class = $selectedClassId
        id_schedule = $selectedScheduleId
        reservation_date = $Date
    }
    $reserveResult = Invoke-Api -Method "POST" -Url "$BaseUrl/athlete-app/class-booking/reserve" -Headers $headers -Body $reserveBody
    Write-Host "Reserva OK. id_reservation: $($reserveResult.reservation.id_reservation)"
    $reservationId = $reserveResult.reservation.id_reservation
}
else {
    Write-Host "No hay cupos disponibles para $Date. Se omite reserva/cancelación." -ForegroundColor Yellow
}

Write-Step "6) Historial de reservas"
$history = Invoke-Api -Method "GET" -Url "$BaseUrl/athlete-app/class-booking/history" -Headers $headers
Write-Host "Reservas históricas: $($history.count)"

if ($null -ne $reservationId) {
    Write-Step "7) Cancelar reserva recién creada"
    $cancel = Invoke-Api -Method "PUT" -Url "$BaseUrl/athlete-app/class-booking/cancel/$reservationId" -Headers $headers
    Write-Host "Cancelación OK: $($cancel.message)"
}

Write-Step "8) Mi membresía"
$membership = Invoke-Api -Method "GET" -Url "$BaseUrl/athlete-app/my-membership" -Headers $headers
$membershipCount = 0
if ($membership.memberships) {
    $membershipCount = $membership.memberships.Count
}
Write-Host "Membresías encontradas: $membershipCount"

if (-not $SkipPayment) {
    Write-Step "9) Registrar pago de prueba"
    $idMembership = $null
    if ($membership.memberships -and $membership.memberships.Count -gt 0) {
        $idMembership = $membership.memberships[0].id_membership
    }

    if ($null -eq $idMembership) {
        Write-Host "No hay membresías para registrar pago. Se omite pago." -ForegroundColor Yellow
    }
    else {
        $paymentMethods = Invoke-Api -Method "GET" -Url "$BaseUrl/payment-methods" -Headers $headers
        $idPaymentMethod = $null
        if ($paymentMethods -and $paymentMethods.Count -gt 0) {
            $idPaymentMethod = $paymentMethods[0].id_payment_method
        }

        if ($null -eq $idPaymentMethod) {
            Write-Host "No hay métodos de pago en catálogo. Se omite pago." -ForegroundColor Yellow
        }
        else {
            $paymentBody = @{
                id_membership = $idMembership
                id_payment_method = $idPaymentMethod
                amount = $PaymentAmount
                date = $Date
                receipt_url = $ReceiptUrl
            }

            $payment = Invoke-Api -Method "POST" -Url "$BaseUrl/athlete-app/payments" -Headers $headers -Body $paymentBody
            Write-Host "Pago OK. id_payment: $($payment.payment.id_payment)"
        }
    }
}
else {
    Write-Host "Pago omitido por parámetro -SkipPayment"
}

Write-Step "10) Listar pagos"
$myPayments = Invoke-Api -Method "GET" -Url "$BaseUrl/athlete-app/payments" -Headers $headers
Write-Host "Pagos del atleta: $($myPayments.count)"

Write-Step "11) Salud, notificaciones y perfil"
$health = Invoke-Api -Method "GET" -Url "$BaseUrl/athlete-app/my-health" -Headers $headers
$notifications = Invoke-Api -Method "GET" -Url "$BaseUrl/athlete-app/notifications?limit=5" -Headers $headers
$profile = Invoke-Api -Method "GET" -Url "$BaseUrl/athlete-app/my-profile" -Headers $headers
Write-Host "Health OK. Condiciones: $($health.medical_conditions.Count)"
Write-Host "Notifications OK. Items: $($notifications.count)"
Write-Host "Profile OK. Athlete id: $($profile.athlete.id_athlete)"

if (-not $SkipProfileUpdate) {
    Write-Step "12) Actualizar perfil (solo phone y photo_url)"
    $currentPhone = $profile.athlete.phone
    if ([string]::IsNullOrWhiteSpace([string]$currentPhone)) {
        $currentPhone = "5550000000"
    }
    $newPhone = "$currentPhone-smoke"

    $updateBody = @{
        phone = $newPhone
        photo_url = $ReceiptUrl
    }

    $updated = Invoke-Api -Method "PUT" -Url "$BaseUrl/athlete-app/my-profile" -Headers $headers -Body $updateBody
    Write-Host "Profile update OK: $($updated.message)"
}
else {
    Write-Host "Actualización de perfil omitida por parámetro -SkipProfileUpdate"
}

Write-Step "13) Logout"
$logout = Invoke-Api -Method "POST" -Url "$BaseUrl/auth/logout" -Headers $headers
Write-Host "Logout OK: $($logout.message)"

Write-Host "`nSmoke test finalizado correctamente." -ForegroundColor Green
