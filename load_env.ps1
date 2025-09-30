Get-Content .env | ForEach-Object {
    $line = $_.Trim()
    if ($line -and $line -notlike '#*') {
        $key, $value = $line -split '=', 2
        [System.Environment]::SetEnvironmentVariable($key.Trim(), $value.Trim(), [System.EnvironmentVariableTarget]::Process)
    }
}