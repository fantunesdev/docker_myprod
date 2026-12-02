# Docker MyProd

## Desenvolvimento com recarga automática

O ambiente local segue o modelo do `docker_myfinance`: Compose independente,
código montado do checkout vizinho, servidor Django com recarga automática e
banco MySQL exclusivo de desenvolvimento.

```text
~/git/dev/
├── docker_myprod/
└── produtividade/
```

Requer Docker Engine e Docker Compose v2. Na pasta `docker_myprod`:

```bash
cp .env.dev.example .env.dev
id -u
id -g
```

Ajuste `DEV_UID` e `DEV_GID` em `.env.dev` conforme os valores acima. Se o código
estiver em outro lugar, ajuste `MYPROD_PATH` e use um caminho absoluto para
`DEV_DOCKERFILE`. Se o build falhar com `Temporary failure resolving`, use
`DEV_BUILD_NETWORK=host` em `.env.dev` no Linux.

```bash
docker compose --env-file .env.dev -f docker-compose.dev.yml config --quiet
docker compose --env-file .env.dev -f docker-compose.dev.yml build
docker compose --env-file .env.dev -f docker-compose.dev.yml run --rm app-myprod python manage.py makemigrations atividades login api
docker compose --env-file .env.dev -f docker-compose.dev.yml run --rm app-myprod python manage.py migrate
docker compose --env-file .env.dev -f docker-compose.dev.yml run --rm app-myprod python manage.py createsuperuser
docker compose --env-file .env.dev -f docker-compose.dev.yml up -d
```

Acesse **http://localhost:8001**. Configure outra porta em `MYPROD_DEV_PORT` se
necessário. O MySQL usa banco e usuário `myprod_dev` e não publica porta no host.
O banco começa vazio e permanece no volume próprio `myprod-dev_mysql-dev-data`.
O login usa o usuário criado por `createsuperuser`; não há usuários de produção.

O checkout atual não versiona as migrations dos aplicativos; por isso elas
precisam ser geradas antes do primeiro `migrate`. Os arquivos são criados no
checkout `produtividade` com o UID/GID configurado. Novas alterações dos models
exigem repetir `makemigrations` e `migrate`.

O `dev/dev_settings.py` utiliza as variáveis do ambiente fornecidas pelo Compose,
sem adaptador ou importação de configuração Python pessoal. O Compose fornece
`ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS` e `CSRF_TRUSTED_ORIGINS`; as origens
acompanham `MYPROD_DEV_PORT`. O Dockerfile usa Django 5.2.19.

### Arquivos de ambiente

- Desenvolvimento Docker: `docker_myprod/.env.dev`, usado explicitamente por
  `docker compose --env-file .env.dev -f docker-compose.dev.yml ...`.
- Produção Docker: `docker_myprod/.env`, usado pelo Compose de produção e seus
  mapeamentos `MYPROD_*`. As variáveis de CORS e CSRF têm mapeamentos separados.
- Execução direta do Django: copie `produtividade/.env.example` para
  `produtividade/.env` e preencha a chave e as credenciais do seu ambiente.
  O Django lê esse arquivo com `python-dotenv`; variáveis já exportadas têm
  prioridade. O arquivo não é obrigatório quando o ambiente já está completo.

Os arquivos pessoais `.env`/`.env.dev` são ignorados pelo Git. O exemplo não
contém credenciais. Os arquivos pessoais também ficam fora do contexto do
build de produção; o desenvolvimento monta o código e recebe as variáveis do
Compose. Depois de alterar `requirements.txt`, reconstrua a imagem de
`app-myprod` para instalar `python-dotenv`.

```sh
docker compose --env-file .env.dev -f docker-compose.dev.yml build app-myprod
docker compose --env-file .env.dev -f docker-compose.dev.yml up -d --no-deps app-myprod
```

Python recarrega automaticamente; para mudanças de HTML, CSS e JavaScript,
atualize a página no navegador. Os estáticos são servidos diretamente pelo
Django, sem `collectstatic` ou Nginx. A mídia usa `produtividade/media/`.
Alterações de dependências exigem novo build; mudanças em `.env.dev` exigem
recriar os containers com `up -d`.

```bash
# Acompanhar a aplicação
docker compose --env-file .env.dev -f docker-compose.dev.yml logs -f app-myprod

# Parar, preservando o banco
docker compose --env-file .env.dev -f docker-compose.dev.yml down
```

## Produção blue/green e CI/CD

O Compose de produção preserva os recursos já existentes: o volume nomeado
`mysql-myprod-vol`, os diretórios `./myprod/media` e
`./myprod/atividades/static`, as portas da aplicação e o caminho
`/docker/prod/myprod`. O banco mantém a referência `mysql:latest` que a stack
anterior usava; não troque a versão principal enquanto não confirmar a versão
que criou o volume atual. Nenhum comando de deploy executa `down -v`.

Os slots `app-myprod-blue` e `app-myprod-green` compartilham banco e mídia,
enquanto cada slot mantém seus próprios estáticos coletados. O caminho interno
`app-myprod:8000` continua apontando para o Nginx e segue disponível durante a
troca. O Nginx mantém a porta 82 e troca o upstream via arquivo em
`.myprod-deploy/nginx/default.conf`. O comando `mpupdate --rollback` aponta o
Nginx ao slot anterior. A rotina salva um dump consistente do banco em
`.myprod-deploy/backups/` antes de migrations. Migrations não são revertidas
automaticamente; precisam ser compatíveis com o slot que continua atendendo.

Na VM, o caminho permanece `/docker/prod`; a aplicação fica em
`/docker/prod/myprod`. Para uma atualização manual, `mpupdate` faz
`git pull --ff-only`, constrói a imagem e publica o próximo slot. Para o boot,
o serviço systemd usa `mpupdate --boot`, que recupera o slot e a imagem
registrados. Instale/atualize `myprod.service` uma vez como administrador.

O workflow `.github/workflows/myprod.yml` executa verificações Django, testes,
constrói a imagem e publica no GHCR; o job de deploy opcional usa imagem fixada
por digest e SSH com host key já confiável. Configure no repositório
`docker_myprod` as variáveis `MYPROD_DEPLOY_ENABLED=true`,
`MYPROD_SSH_HOST` (padrão `producao`) e `MYPROD_BASEDIR` (padrão
`/docker/prod`). Crie o environment `production`, habilite o package GHCR e
registre um runner Linux com os labels `self-hosted`, `linux` e
`myprod-deploy`. O usuário remoto precisa acessar Docker, o checkout e o estado
`.myprod-deploy`; o token temporário do GHCR é enviado pelo stdin e removido ao
fim. Se `fantunesdev/produtividade` for privado, crie `MYPROD_APP_TOKEN` com
acesso somente de leitura a esse repositório.

O workflow está neste repositório de infraestrutura. Para acionar o pipeline a
cada push em `main` de `fantunesdev/produtividade`, copie
`deploy/productividade-dispatch.yml` para
`produtividade/.github/workflows/myprod-dispatch.yml`. No repositório
`docker_myprod`, crie um fine-grained personal access token limitado a esse
repositório, com permissão **Contents: read and write**, e salve-o como secret
`MYPROD_DISPATCH_TOKEN` em `produtividade`. O workflow envia apenas o SHA do
commit para o evento `repository_dispatch` `produtividade-release`, que o
workflow de infraestrutura já recebe. Para um acionamento pontual, use
`workflow_dispatch` em `docker_myprod` e preencha `app_ref`.

### Websocket

O Nginx encaminha `/ws/` com HTTP/1.1 Upgrade e a imagem roda Daphne no ASGI.
O código atual de `produtividade/asgi.py` ainda expõe somente o handler HTTP
do Django, e o checkout não contém Channels, consumers ou rotas websocket. Por
isso o proxy já está pronto, mas endpoints websocket só funcionarão depois que
a aplicação adicionar esses componentes e publicar `websocket_urlpatterns` no
ASGI. O CI ainda não pode validar uma conexão websocket inexistente.
