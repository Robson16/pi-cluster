# 🧠 Raspberry Pi Swarm Cluster

Cluster doméstico baseado em Raspberry Pi 3 B+ utilizando Docker Swarm para automação residencial, monitoramento, serviços multimídia, DNS local, backups e infraestrutura self-hosted.

---

# 📦 Hardware

## Cluster Nodes

| Node      | Hardware              | Função principal                     |
| --------- | --------------------- | ----------------------------------- |
| pi-node-1 | Raspberry Pi 3 B+ 1GB | Infraestrutura / Proxy / Management |
| pi-node-2 | Raspberry Pi 3 B+ 1GB | IoT / Home Assistant                |
| pi-node-3 | Raspberry Pi 3 B+ 1GB | Media Services                      |
| pi-node-4 | Raspberry Pi 3 B+ 1GB | Database / Storage                  |
| pi-node-5 | Raspberry Pi 3 B+ 1GB | Backup Services                     |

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

| Stack | Serviços | Portas expostas | Observações |
| ----- | -------- | --------------- | ----------- |
| `backup` | Kopia server | `51515` (host) | Backup de dados via NFS |
| `database` | MariaDB, Adminer | `8082` (host) | Banco de dados e interface admin |
| `dns` | Pi-hole primary/secondary, orbital-sync | `53` TCP/UDP, `8081` (host) | DNS local redundante |
| `iot` | Mosquitto, Home Assistant | `1883`, `8123` (host) | MQTT e automação residencial |
| `monitor` | Dozzle, Glances, Visualizer | `9999`, `61208` (host), `8088` (ingress) | Monitoramento de containers e nós |
| `music` | Navidrome | `4533` (ingress) | Streaming de música |
| `network` | Cloudflare Tunnel (`cloudflared`) | nenhum | Acesso remoto seguro |
| `portainer` | Portainer CE + agent | `9000`, `9443`, `8000` (host) | Gerenciamento do Swarm |
| `proxy` | Nginx Proxy Manager | `80`, `81`, `443` (ingress) | Reverse proxy e gerenciamento de certificados |
| `uptime` | Uptime Kuma | `3001` (ingress) | Monitoramento de disponibilidade |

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

# 🧩 Arquitetura do Cluster

## 📌 Node Roles

### 🟦 pi-node-1

Rótulos atuais: nenhum definido (`map[]`).

Função provável: manager/infrastructure, mas não há labels explícitos no Swarm.

---

### 🟩 pi-node-2

Rótulos atuais: nenhum definido (`map[]`).

Função provável: worker reserva, sem labels específicos para serviços.

---

### 🟨 pi-node-3

Rótulos atuais:

* `role_dns=primary`
* `role_proxy=true`

Serviços principais esperados:

* Pi-hole Primary
* Proxy / serviços que dependem de `role_proxy`

---

### 🟥 pi-node-4

Rótulos atuais:

* `role_dns=secondary`
* `role_proxy=true`

Serviços principais esperados:

* Pi-hole Secondary
* Proxy / serviços que dependem de `role_proxy`

---

### 🟪 pi-node-5

Rótulos atuais:

* `role_dns=sync`
* `role_database=true`
* `role_homeassistant=true`
* `role_mqtt=true`
* `role_proxy=true`
* `role_storage=true`

Serviços principais esperados:

* Pi-hole Sync
* MariaDB
* Home Assistant
* Mosquitto MQTT
* Proxy / serviços com `role_proxy`
* Armazenamento NFS / volumes de dados

---

# � Label Mapping & Constraints

## ✅ Serviços com Labels Corretamente Alinhados

| Stack | Serviço | Label Constraint | Nó Alvo |
|-------|---------|------------------|--------|
| `backup` | kopia | `role_storage == true` | pi-node-5 |
| `database` | mariadb | `role_database == true` | pi-node-5 |
| `database` | adminer | `role_database == true` | pi-node-5 |
| `dns` | pihole_primary | `role_dns == primary` | pi-node-3 |
| `dns` | pihole_secondary | `role_dns == secondary` | pi-node-4 |
| `dns` | orbital-sync | `role_dns == sync` | pi-node-5 |
| `iot` | mosquitto | `role_mqtt == true` | pi-node-5 |
| `iot` | homeassistant | `role_homeassistant == true` | pi-node-5 |
| `proxy` | nginx | `role_proxy == true` | pi-node-3, 4, 5 |

## ⚠️ Serviços sem Constraints de Label

Os seguintes serviços podem rodar em qualquer nó e **não possuem** constraints de placement específicas:

| Stack | Serviço | Tipo | Observação |
|-------|---------|------|-----------|
| `music` | navidrome | Sem constraint | Pode rodar em qualquer nó |
| `network` | cloudflared | Sem constraint | Pode rodar em qualquer nó |
| `uptime` | kuma | Sem constraint | Pode rodar em qualquer nó |
| `monitor` | dozzle, glances, node-exporter, cadvisor | `mode: global` | Rode em todos os nós |
| `monitor` | visualizer, prometheus, grafana | `node.role == manager` | Requer nó manager |
| `portainer` | agent | `mode: global` | Rode em todos os nós |
| `portainer` | portainer | `node.role == manager` | Requer nó manager |

---

# �📁 Armazenamento

## Estratégia

Nenhum dado crítico deve permanecer no cartão SD dos Raspberry Pis.

Toda persistência utiliza:

* NAS via NFS
* NAS via CIFS/SMB
* RAID 1 no servidor NAS

---

## 🧠 Redes

A maioria das stacks usa a rede externa `proxy-net`.

Antes de implantar as stacks, crie a rede swarm overlay se ela não existir:

```sh
docker network create --driver overlay proxy-net
```

Se você estiver usando a variável de ambiente `PROXY_NETWORK`, crie a rede com esse nome:

```sh
PROXY_NETWORK=proxy-net sh scripts/create-proxy-network.sh
```

O `portainer` também usa a rede overlay `portainer_agent_network`.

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
