#!/bin/sh
# Invoked remotely by CI. GHCR credentials arrive on stdin and are removed afterwards.
set -eu
: "${DEPLOY_IMAGE:?Informe uma imagem GHCR fixada por digest}"
: "${DEPLOY_COMMIT:?Informe o SHA completo do código implantado}"
: "${REGISTRY_USER:?Informe o usuário do registry}"
BASEDIR=${BASEDIR:-/docker/prod}
DOCKER_CONFIG=$(mktemp -d)
export DOCKER_CONFIG
trap 'rm -rf "$DOCKER_CONFIG"' 0
trap 'exit 130' INT
trap 'exit 143' TERM

docker login ghcr.io -u "$REGISTRY_USER" --password-stdin
export DEPLOY_IMAGE DEPLOY_COMMIT BASEDIR
status=0
"$BASEDIR/mpupdate" || status=$?
exit "$status"
