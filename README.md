# 🧠 Raspberry Pi Swarm Cluster

Cluster doméstico baseado em Raspberry Pi 3 B+ utilizando Docker Swarm para automação residencial, monitoramento, serviços multimídia, DNS local, backups e infraestrutura self-hosted.

---

# 📦 Hardware

Este projeto usa um cluster de Raspberry Pi 3 B+ com múltiplos nós dedicados a infraestrutura, automação, multimídia, armazenamento e backup.

---

# 🖥️ Stack Tecnológica

* Docker Swarm
* Portainer
* Nginx Proxy Manager
* Cloudflare Tunnel
* Home Assistant
* Mosquitto MQTT
* Pi-hole
* Navidrome
* MariaDB
* Adminer
* Kopia
* Glances
* Dozzle
* Uptime Kuma

---

# 🚀 Stacks Incluídas

O repositório contém stacks para vários serviços chave do cluster, incluindo:

* backup e armazenamento
* banco de dados e ferramentas administrativas
* DNS local redundante
* MQTT e automação residencial
* monitoramento de containers e nós
* streaming multimídia
* túnel seguro para acesso remoto
* gerenciamento do Swarm
* proxy reverso e certificados TLS
* monitoramento de disponibilidade

---

# 🗂️ Estrutura do Repositório

```text
pi-cluster/
│
├── stacks/
│   ├── backup.yaml
│   ├── database.yaml
│   ├── dns.yaml
│   ├── iot.yaml
│   ├── monitor.yaml
│   ├── music.yaml
│   ├── network.yaml
│   ├── portainer.yaml
│   ├── proxy.yaml
│   └── uptime.yaml
│
├── env/
│   ├── backup.env
│   ├── backup.env.example
│   ├── database.env
│   ├── database.env.example
│   ├── dns.env
│   ├── dns.env.example
│   ├── iot.env
│   ├── iot.env.example
│   ├── monitor.env
│   ├── monitor.env.example
│   ├── music.env
│   ├── music.env.example
│   ├── network.env
│   ├── network.env.example
│   ├── portainer.env
│   ├── portainer.env.example
│   ├── proxy.env
│   ├── proxy.env.example
│   ├── uptime.env
│   └── uptime.env.example
│
├── docs/
│   ├── CLUSTER-MONITOR-SERVICE.md
│   ├── HOW-TO-ADD-NEW-NODES.md
│   ├── INFRA.md
│   └── TODO.md
│
└── README.md
```

---


## 🧠 Redes

As stacks do Swarm usam redes overlay para comunicação internalizada entre serviços.

Antes de implantar as stacks, crie a rede overlay necessária localmente, por exemplo:

```sh
docker network create --driver overlay <network-name>
```

Use variáveis de ambiente para definir nomes de rede e evitar deixar detalhes fixos no repositório.

---

# ⚙️ Variáveis de Ambiente

Cada stack tem um arquivo `.env` correspondente.

> Não armazene credenciais reais em repositórios públicos. Use os arquivos `*.env.example` como modelo e mantenha os arquivos `.env` fora do controle de versão.

## Exemplo

```env
TZ=America/Sao_Paulo
PUID=1000
PGID=1000
```
