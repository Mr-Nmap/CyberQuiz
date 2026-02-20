# Detailed analysis of question_stats
$statsFile = 'C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\statistics.json'
$statsContent = [System.IO.File]::ReadAllText($statsFile)
$stats = $statsContent | ConvertFrom-Json

$qsKeys = @($stats.question_stats.PSObject.Properties | Where-Object { $_.MemberType -eq 'NoteProperty' })

$totalCorrect = 0
$totalIncorrect = 0
$zeroEntries = 0
$onlyCorrect = 0
$onlyIncorrect = 0
$bothCount = 0

foreach ($key in $qsKeys) {
    $c = [int]$key.Value.correct
    $i = [int]$key.Value.incorrect
    $totalCorrect += $c
    $totalIncorrect += $i
    if ($c -eq 0 -and $i -eq 0) { $zeroEntries++ }
    elseif ($c -gt 0 -and $i -eq 0) { $onlyCorrect++ }
    elseif ($c -eq 0 -and $i -gt 0) { $onlyIncorrect++ }
    else { $bothCount++ }
}

Write-Host "=== question_stats Analyse ==="
Write-Host "Eintraege gesamt: $($qsKeys.Count)"
Write-Host "Richtig gesamt: $totalCorrect"
Write-Host "Falsch gesamt: $totalIncorrect"
Write-Host "Summe: $($totalCorrect + $totalIncorrect)"
Write-Host ""
Write-Host "Eintraege mit correct=0 UND incorrect=0: $zeroEntries"
Write-Host "Eintraege nur richtig (incorrect=0): $onlyCorrect"
Write-Host "Eintraege nur falsch (correct=0): $onlyIncorrect"
Write-Host "Eintraege mit beidem: $bothCount"
Write-Host ""

# Show some zero entries if they exist
if ($zeroEntries -gt 0) {
    Write-Host "Beispiele fuer Null-Eintraege:"
    $count = 0
    foreach ($key in $qsKeys) {
        if ([int]$key.Value.correct -eq 0 -and [int]$key.Value.incorrect -eq 0) {
            Write-Host "  ID '$($key.Name)': correct=0, incorrect=0"
            $count++
            if ($count -ge 10) { break }
        }
    }
}

Write-Host ""
Write-Host "=== global_statistics.json ==="
$globalFile = 'C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\global_statistics.json'
$globalContent = [System.IO.File]::ReadAllText($globalFile)
$global = $globalContent | ConvertFrom-Json
Write-Host "Richtig: $($global.total_correct)"
Write-Host "Falsch: $($global.total_wrong)"
Write-Host "Summe: $($global.total_correct + $global.total_wrong)"
Write-Host "Sessions: $($global.total_sessions)"
