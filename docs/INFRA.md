# Documentação de Infraestrutura: Cluster-Pi

**Data:** Maio 2026

Esta documentação detalha a migração do Uptime Kuma v2 para persistência em MariaDB e a implementação do Nginx Proxy Manager como porta de entrada centralizada.

## 1. Redes do Cluster (Overlay)

Para permitir a comunicação entre containers em diferentes Raspberry Pis (nós), foi criada uma rede overlay isolada.

### Rede Backend
Destinada à comunicação sensível entre aplicações e bancos de dados.

```bash
sudo docker network create --driver overlay --attachable backend-net
```

### Portas de Firewall
Para o Swarm funcionar, as seguintes portas foram liberadas no `ufw` em todos os nós:

- `2377/tcp` — Gerenciamento
- `7946/tcp` e `7946/udp` — Comunicação entre nós
- `4789/udp` — Tráfego de rede Overlay (VXLAN)

## 2. Configuração do Banco de Dados Central

Utilizamos um MariaDB centralizado para economizar memória RAM nos nós.

### Criação de bancos e usuários
No terminal do `pi-master`, acesse o container `database_mariadb` e execute:

```sql
-- Para o Uptime Kuma v2
CREATE DATABASE IF NOT EXISTS uptime_kuma_db;
CREATE USER 'kuma_user'@'%' IDENTIFIED BY 'SUA_SENHA_KUMA';
GRANT ALL PRIVILEGES ON uptime_kuma_db.* TO 'kuma_user'@'%';

-- Para o Nginx Proxy Manager
CREATE DATABASE IF NOT EXISTS nginx;
CREATE USER 'nginx_user'@'%' IDENTIFIED BY 'SUA_SENHA_NPM';
GRANT ALL PRIVILEGES ON nginx.* TO 'nginx_user'@'%';

FLUSH PRIVILEGES;
```

## 3. Stack: Uptime Kuma v2

O Kuma foi configurado para persistir dados no MariaDB. Devido a uma limitação técnica de checksum offloading nos drivers do Raspberry Pi OS, utilizamos o IP físico do master para a conexão do banco.

### Configuração de ambiente

```yaml
environment:
  - UPTIME_KUMA_DB_TYPE=mariadb
  - UPTIME_KUMA_DB_HOSTNAME=192.168.1.250 # IP físico do banco
  - UPTIME_KUMA_DB_PORT=3306
  - UPTIME_KUMA_DB_NAME=uptime_kuma_db
  - UPTIME_KUMA_DB_USERNAME=kuma_user
  - UPTIME_KUMA_DB_PASSWORD=SUA_SENHA_KUMA
```

## 4. Stack: Nginx Proxy Manager (NPM)

O NPM atua como o reverse proxy central, recebendo tráfego do túnel Cloudflare e distribuindo para os serviços do cluster.

### Configuração de serviço

```yaml
version: "3.8"
services:
  app:
    image: "jc21/nginx-proxy-manager:latest"
    ports:
      - "80:80"   # HTTP público
      - "81:81"   # Painel admin
      - "443:443" # HTTPS público
    environment:
      DB_MYSQL_HOST: "192.168.1.250"
      DB_MYSQL_PORT: 3306
      DB_MYSQL_USER: "nginx_user"
      DB_MYSQL_PASSWORD: "SUA_SENHA_NPM"
      DB_MYSQL_NAME: "nginx"
    volumes:
      - "/home/pi/cluster-data/npm/data:/data"
      - "/home/pi/cluster-data/npm/letsencrypt:/etc/letsencrypt"
    networks:
      - default
      - proxy-net
    deploy:
      placement:
        constraints: [node.hostname == pi-master]
```

## 5. Fluxo de Publicação de Novos Serviços

Para publicar qualquer novo serviço (por exemplo `meu-app.robsonhrodrigues.com.br`):

1. No Cloudflare, aponte o subdomínio no tunnel para `http://192.168.1.101:80` (IP do master, porta do NPM).
2. No Nginx Proxy Manager, crie um novo Proxy Host.

### Exemplo de configuração do Proxy Host

- `Domain Name`: `meu-app.robsonhrodrigues.com.br`
- `Forward Hostname`: `nome_da_stack_servico` (DNS interno do Docker)
- `Forward Port`: porta interna do container
