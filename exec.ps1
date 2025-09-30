# exec.ps1
# Carregar variáveis do .env
Get-Content .env | ForEach-Object 
{
    $line = $_.Trim()
    if ($line -and $line -notlike '#*') {
        $key, $value = $line -split '=', 2
        [System.Environment]::SetEnvironmentVariable($key.Trim(), $value.Trim(), [System.EnvironmentVariableTarget]::Process)
    }
}

# Definir a chave do estado do Terraform
$API_STATE_KEY = "qualidade-telefonia/terraform.tfstate"

# Entrar no diretório terraform
Set-Location -Path terraform -ErrorAction Stop

# Inicializar o Terraform com configurações de backend
terraform init -upgrade `
  -backend-config="bucket=$env:AWS_TF_STATE_BUCKET" `
  -backend-config="region=$env:AWS_DEFAULT_REGION" `
  -backend-config="access_key=$env:AWS_ACCESS_KEY_ID" `
  -backend-config="secret_key=$env:AWS_SECRET_ACCESS_KEY" `
  -backend-config="key=$API_STATE_KEY" `
  -reconfigure

# Verificar o plano do Terraform
terraform plan `
  -var="aws_region=$env:AWS_DEFAULT_REGION" `
  -var="s3_bucket=$env:S3_BUCKET" `
  -var="redshift_db=$env:REDSHIFT_DB" `
  -var="redshift_host=$env:REDSHIFT_HOST" `
  -var="redshift_user=$env:REDSHIFT_USER" `
  -var="redshift_password=$env:REDSHIFT_PASSWORD" `
  -var="openai_api_key=$env:OPENAI_API_KEY" `
  -var="aws_access_key_id=$env:AWS_ACCESS_KEY_ID" `
  -var="aws_secret_access_key=$env:AWS_SECRET_ACCESS_KEY"

# Aplicar o Terraform
terraform apply -auto-approve `
  -var="aws_region=$env:AWS_DEFAULT_REGION" `
  -var="s3_bucket=$env:S3_BUCKET" `
  -var="redshift_db=$env:REDSHIFT_DB" `
  -var="redshift_host=$env:REDSHIFT_HOST" `
  -var="redshift_user=$env:REDSHIFT_USER" `
  -var="redshift_password=$env:REDSHIFT_PASSWORD" `
  -var="openai_api_key=$env:OPENAI_API_KEY" `
  -var="aws_access_key_id=$env:AWS_ACCESS_KEY_ID" `
  -var="aws_secret_access_key=$env:AWS_SECRET_ACCESS_KEY"