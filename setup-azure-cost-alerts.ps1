
# Sarpong Azure Monthly Cost Budget
# Target budget: GBP 5 per month
# Azure budget amount uses subscription billing currency.

$ErrorActionPreference = "Stop"

$BudgetName = "sarpong-monthly-budget"
$BudgetAmount = 5
$ApiVersion = "2026-06-01"

$Recipients = @(
    "YOUR_AZURE_EMAIL@example.com",
    "YOUR_BACKUP_EMAIL@example.com"
)

# Get active subscription
$SubscriptionId = (az account show --query id -o tsv).Trim()

if (-not $SubscriptionId) {
    throw "No active Azure subscription found."
}

# CORRECT RESOURCE PROVIDER
$Uri = "https://management.azure.com/subscriptions/$SubscriptionId/providers/Microsoft.Consumption/budgets/$BudgetName`?api-version=$ApiVersion"

# Budget dates
$UtcNow = [DateTime]::UtcNow
$StartDate = [DateTime]::new(
    $UtcNow.Year,
    $UtcNow.Month,
    1
).ToString("yyyy-MM-dd")

$EndDate = $UtcNow.AddYears(5).ToString("yyyy-MM-dd")

# Configure notifications
$Notifications = @{}

foreach ($Threshold in @(50, 80, 100)) {

    $Key = "Actual_GreaterThan_${Threshold}_Percent"

    $Notifications[$Key] = @{
        enabled = $true
        operator = "GreaterThan"
        threshold = $Threshold
        thresholdType = "Actual"
        contactEmails = $Recipients
        locale = "en-gb"
    }
}

# Forecast notification
$Notifications["Forecasted_GreaterThan_100_Percent"] = @{
    enabled = $true
    operator = "GreaterThan"
    threshold = 100
    thresholdType = "Forecasted"
    contactEmails = $Recipients
    locale = "en-gb"
}

# Create budget request
$Body = @{
    properties = @{
        category = "Cost"
        amount = $BudgetAmount
        timeGrain = "Monthly"

        timePeriod = @{
            startDate = "${StartDate}T00:00:00Z"
            endDate = "${EndDate}T00:00:00Z"
        }

        notifications = $Notifications
    }
}

$BodyJson = $Body | ConvertTo-Json -Depth 20 -Compress

Write-Host ""
Write-Host "SARPONG AZURE MONTHLY BUDGET" -ForegroundColor Cyan
Write-Host "Subscription: $SubscriptionId"
Write-Host "Budget: GBP 5 per month"
Write-Host "Actual alerts: 50%, 80%, 100%"
Write-Host "Forecast alert: 100%"
Write-Host "Recipients: $($Recipients -join ', ')"
Write-Host "API: Microsoft.Consumption"
Write-Host ""

$Approval = Read-Host "Type CREATE to continue"

if ($Approval -cne "CREATE") {
    Write-Host "Cancelled. No changes made."
    exit
}

Write-Host ""
Write-Host "Creating Azure budget..." -ForegroundColor Yellow

az rest `
    --method put `
    --url $Uri `
    --headers "Content-Type=application/json" `
    --body $BodyJson `
    -o json

if ($LASTEXITCODE -ne 0) {
    throw "Budget creation failed. Please share the complete Azure error."
}

Write-Host ""
Write-Host "Checking saved budget..." -ForegroundColor Cyan

az rest `
    --method get `
    --url $Uri `
    --query "{Name:name,Amount:properties.amount,Currency:properties.currentSpend.unit,Period:properties.timeGrain,Notifications:properties.notifications}" `
    -o json

if ($LASTEXITCODE -ne 0) {
    throw "Budget was submitted but verification failed."
}

Write-Host ""
Write-Host "Budget operation completed." -ForegroundColor Green
