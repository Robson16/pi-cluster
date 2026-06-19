# Como listar todos os sensores do Home Assistant no terminal do Raspberry Pi

Este documento mostra como listar todas as entidades do tipo `sensor` que o Home Assistant expõe, usando o terminal do Raspberry Pi onde o Home Assistant está rodando.

## Pré-requisitos

- Home Assistant está rodando em um container no Raspberry Pi, conforme o stack `stacks/iot.yaml`.
- O container Home Assistant usa `network_mode: host`, portanto o serviço está disponível em `http://localhost:8123` no próprio Raspberry Pi.
- Você precisa de um token de acesso de longo prazo do Home Assistant.

## Passo 1: gerar token de acesso de longo prazo

1. Acesse o Home Assistant pelo navegador.
2. Clique no seu usuário no canto inferior esquerdo.
3. Role até `Long-Lived Access Tokens` e crie um novo token.
4. Copie o token e mantenha em local seguro.

## Passo 2: conectar no Raspberry Pi

No seu computador, conecte-se ao Raspberry Pi via SSH:

```bash
ssh pi@<IP_DO_RASPBERRY_PI>
```

Substitua `<IP_DO_RASPBERRY_PI>` pelo endereço IP do seu Pi.

## Passo 3: instalar `jq` (opcional, mas recomendado)

Se você ainda não tiver `jq` instalado no Raspberry Pi, instale:

```bash
sudo apt update
sudo apt install jq -y
```

## Passo 4: executar o comando para listar sensores

No terminal do Raspberry Pi, execute o comando abaixo substituindo `SEU_TOKEN_AQUI` pelo token de acesso gerado:

```bash
curl -s -H "Authorization: Bearer SEU_TOKEN_AQUI" \
  -H "Content-Type: application/json" \
  http://localhost:8123/api/states | \
  jq '.[] | select(.entity_id | startswith("sensor.")) | {entity_id, state, attributes}'
```

### Apenas os IDs dos sensores

Para listar somente os IDs das entidades do tipo sensor:

```bash
curl -s -H "Authorization: Bearer SEU_TOKEN_AQUI" \
  -H "Content-Type: application/json" \
  http://localhost:8123/api/states | \
  jq -r '.[] | select(.entity_id | startswith("sensor.")) | .entity_id'
```

## Observações

- Se o Home Assistant estiver rodando em outra máquina ou porta, substitua `http://localhost:8123` pelo endereço correto.
- O comando retorna todas as entidades `sensor.*` registradas no Home Assistant, incluindo seus valores atuais e atributos.
- O token tem prazo de validade enquanto você não o revogar. Não compartilhe o token publicamente.

## Exemplo rápido

```bash
ssh pi@<IP_DO_RASPBERRY_PI>
curl -s -H "Authorization: Bearer SEU_TOKEN_AQUI" \
  -H "Content-Type: application/json" \
  http://localhost:8123/api/states | \
  jq -r '.[] | select(.entity_id | startswith("sensor.")) | .entity_id'
```

Isso lista todos os sensores visíveis pelo Home Assistant diretamente no terminal do Raspberry Pi.
