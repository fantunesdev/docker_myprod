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

O `dev/dev_settings.py` fornece a configuração local para a `main`, que importa
`my_conf.py`, usando exclusivamente o ambiente do Compose. Ele não carrega o
arquivo pessoal `my_conf.py`. O Dockerfile instala também SimpleJWT, importado
pelo código mas ausente no `requirements.txt` dessa branch, e usa a mesma versão
do Django encontrada em produção: 5.2.19.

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

## Atualização de produção

O Compose de produção continua em `docker-compose.yml`, separado do ambiente
local. Na VM, o projeto está em `/docker/prod` e o código em `/docker/prod/myprod`.
O `mpupdate` atualiza **a branch já selecionada nesse checkout** com
`git pull --ff-only`, reconstrói `app-myprod` e recria somente esse serviço.
O comando local `~/git/bin/mpupdate` executa a rotina pela conexão SSH `producao`.

Para conferir o código implantado:

```bash
ssh producao 'git -C /docker/prod/myprod status --short; git -C /docker/prod/myprod log -1 --oneline; git -C /docker/prod/myprod branch --show-current'
```

Reconstruir o container não muda de branch. A funcionalidade de cadastrar uma
atividade semelhante em modal está na `main`, a partir do commit `bdef0e0`.
O checkout de produção foi encontrado na `develop`, commit `a9cb31b`, sem essa
alteração. A `main` também difere na configuração (`my_conf.py`) e nas
dependências (SimpleJWT), portanto precisa dessas adaptações antes de ser
implantada. O ambiente de desenvolvimento acima permite validar essa versão.
