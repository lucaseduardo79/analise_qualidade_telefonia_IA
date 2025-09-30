# Sistema de Análise de Qualidade de Atendimento

## 🚀 Sobre o Projeto
Sistema automatizado para análise de qualidade de atendimento telefônico, utilizando processamento de linguagem natural para avaliar transcrições de chamadas com base em critérios predefinidos.

## 🛠️ Tecnologias Utilizadas
- Python 3.12+
- LangChain
- Docker
- AWS (ECS, ECR, S3)
- PostgreSQL/Redshift
- Terraform

## 🏗️ Estrutura do Projeto

```
project/
├── agent/
│   ├── __init__.py
│   ├── graph.py
│   ├── nodes.py
│   ├── states.py
├── retriever/
│   ├── __init__.py
│   ├── tools.py
├── utils/
│   ├── __init__.py
│   ├── config.py
│   ├── main.py
├── Dockerfile
├── requirements.txt
├── .env
```

### Passos para a Conversão

# Divisão do Código em Arquivos

agent/states.py: Define o estado do LangGraph (FullState) e constantes como formulários e pontuações.
agent/graph.py: Contém a função criar_full_graph para construir o grafo de estados.
agent/nodes.py: Contém os nós do grafo (como ler_transcricao_node, avaliar_contexto_ligacao_node, etc.).
retriever/tools.py: Funções utilitárias para interagir com S3, Redshift, e processar transcrições.
utils/config.py: Configurações, como variáveis de ambiente e inicialização do LLM.
utils/main.py: Ponto de entrada do aplicativo, equivalente à função run da DAG.


# Dockerização

Criar um Dockerfile para configurar o ambiente Python com dependências.
Configurar um arquivo .env para variáveis de ambiente.
Garantir que o contêiner possa acessar AWS, OpenAI, e Redshift.


# Ajustes

Substituir dependências específicas do Airflow (como Variable e PostgresHook) por alternativas independentes (como python-dotenv para variáveis de ambiente e psycopg2 para conexão com Redshift).
Manter a lógica de avaliação e processamento intacta.

### Componentes Principais

1. **`agent/states.py`**
   - Contém as definições de estado e constantes.

2. **`agent/graph.py`**
   - Contém a função para criar o grafo de estados.

3. **`agent/nodes.py`**
   - Contém as funções dos nós do grafo.

4. **`utils/config.py`**
   - Configurações e inicialização de variáveis globais.

5. **`retriever/tools.py`**
   - Funções utilitárias para acesso a dados e processamento.

6. **`utils/main.py`**
   - Ponto de entrada do aplicativo.

7. **Arquivos de Configuração**
   - `.env.example`: Template para variáveis de ambiente
   - `requirements.txt`: Dependências do projeto
   - `Dockerfile`: Configuração de containerização

## 🚀 Como Executar com Docker

1. **Clone o repositório**:
```bash
# Clone o repositório
git clone [URL_DO_SEU_REPOSITORIO]
```

2. **Configure as variáveis de ambiente**:
```bash
cp .env.example .env
```

3. **Edite o arquivo `.env` com suas chaves de API**:
```
OPENAI_API_KEY=
S3_BUCKET=dados-
REDSHIFT_DB=
REDSHIFT_USER=
REDSHIFT_PASSWORD=
REDSHIFT_HOST=
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=

```

4. **Construa a imagem Docker**:
```bash
docker build -t qualidade-telefonia .
```

5. **Execute o container**:
```bash
docker run --env-file .env qualidade-telefonia
```



Enviar a Imagem Docker para o ECR

1. **Carregar Variáveis**:

```bash
.\load_env.ps1
```

2. **Autenticar no ECR**:
```bash
$ecr_password = aws ecr get-login-password --region $env:AWS_DEFAULT_REGION
$ecr_password | docker login --username AWS --password-stdin "$env:AWS_ACCOUNT_ID.dkr.ecr.$env:AWS_DEFAULT_REGION.amazonaws.com"
```

2. **Execute o script terraform**:
```bash
cd C:\Projetos\rh_analise_qualidade_telefonia
./exec.ps1
````

3. **Taggear a Imagem: Após o terraform apply, obtenha a URL do repositório ECR**:
```bash
cd C:\Projetos\rh_analise_qualidade_telefonia\terraform
terraform output ecr_repository_url
```

Taggear a imagem:
```bash
docker tag qualidade-telefonia:latest "$env:AWS_ACCOUNT_ID.dkr.ecr.$env:AWS_DEFAULT_REGION.amazonaws.com/qualidade-telefonia-repo:latest"
```

4. **Enviar a Imagem**:
```bash
docker push "$env:AWS_ACCOUNT_ID.dkr.ecr.$env:AWS_DEFAULT_REGION.amazonaws.com/qualidade-telefonia-repo:latest"
```

6. **Confirme que a imagem foi enviada**:
```bash
aws ecr list-images --repository-name qualidade-telefonia-repo --region $env:AWS_DEFAULT_REGION
```

7. **Testar a URL do ALB**:
```bash
Invoke-WebRequest -Uri http://qualidade-telefonia-alb-640967967.us-east-1.elb.amazonaws.com
```
*Acompanhar carga:
```bash
aws logs tail /ecs/qualidade-telefonia --region $env:AWS_DEFAULT_REGION
```

*Se necessário:

1. **Forçar a Implantação**:
```bash
aws ecs update-service --cluster qualidade-telefonia-cluster --service qualidade-telefonia-service --force-new-deployment --region $env:AWS_DEFAULT_REGION
```

2. **Verificar o Status do Serviço**:
```bash
aws ecs describe-services --cluster qualidade-telefonia-cluster --services qualidade-telefonia-service --region $env:AWS_DEFAULT_REGION
```

3. **Inspecionar os Logs no CloudWatch**:
```bash
aws logs tail /ecs/qualidade-telefonia --region $env:AWS_DEFAULT_REGION
```

*Se necessário:
**deletar imagem no ecr**:
```bash
aws ecr batch-delete-image --repository-name qualidade-telefonia-repo --image-ids imageTag=latest --region us-east-1
  ```

**Executar terraform destroy**:
```bash
cd C:\Projetos\rh_analise_qualidade_telefonia\infrastructure \terraform
terraform destroy -auto-approve -var="force_delete_ecr=true" -var="aws_region=$env:AWS_DEFAULT_REGION" -var="s3_bucket=$env:S3_BUCKET" -var="redshift_db=$env:REDSHIFT_DB" -var="redshift_host=$env:REDSHIFT_HOST" -var="redshift_user=$env:REDSHIFT_USER" -var="redshift_password=$env:REDSHIFT_PASSWORD" -var="openai_api_key=$env:OPENAI_API_KEY" -var="aws_access_key_id=$env:AWS_ACCESS_KEY_ID" -var="aws_secret_access_key=$env:AWS_SECRET_ACCESS_KEY" -var="aws_account_id=$env:AWS_ACCOUNT_ID"
  ```

  **Verificar o Estado do Terraform**:
```bash
terraform state list
  ```