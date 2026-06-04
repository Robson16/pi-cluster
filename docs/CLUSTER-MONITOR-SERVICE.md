# Documentação Técnica: Monitor Cluster Service

## 1. Visão Geral do Sistema
O serviço `monitor_cluster.service` gerencia ativamente a dissipação térmica da enclosure do cluster (caixa de MDF). Rodando no `pi-node-5`, o script lê dados de um sensor I2C (`BMP280`) e atua de forma autônoma sobre módulos de relé (`GPIOs`), publicando a telemetria via `MQTT` para o Home Assistant.

## 2. Lógica Térmica (Rampa com Histerese e Edge Computing)
O sistema atua de forma local e independente da rede para garantir a segurança do hardware. Possui dois coolers conectados a relés (active low) no `GPIO 23` (`fan_1`) e `GPIO 24` (`fan_2`), que operam em estágios distintos de calor:

### Estágio 1 (Cooler Principal - GPIO 23)
- **Liga (Trigger ON):** Quando a temperatura atinge 35.0°C ou mais.
- **Desliga (Trigger OFF):** Quando a temperatura cai para 33.0°C ou menos.

**Objetivo:** Ativar o cooler principal antes que a caixa alcance a faixa crítica e evitar ciclos rápidos de liga/desliga (bouncing dos relés).

### Estágio 2 (Cooler de Emergência - GPIO 24)
- **Liga (Trigger ON):** Quando a temperatura atinge o nível crítico de 40.0°C.
- **Desliga (Trigger OFF):** Quando a temperatura cai para 38.0°C ou menos.

**Objetivo:** Fornecer resfriamento agressivo caso a temperatura ambiente esteja muito alta ou a carga do cluster suba drasticamente.

## 3. Instalação e Dependências (Debian 12 Bookworm)
Devido às novas políticas de segurança do Debian Bookworm (PEP 668), o ambiente deve ser isolado. O controle de GPIOs usa a arquitetura nativa `lgpio`.

### 3.1 Dependências do Sistema Operacional (APT)
Ferramentas de compilação em C necessárias para o motor de GPIO:

```bash
sudo apt update
sudo apt install -y swig liblgpio-dev liblgpio1 python3-venv
```

### 3.2 Ambiente Virtual e Bibliotecas (PIP)
O script roda dentro de uma "bolha" dedicada para evitar conflitos:

```bash
# 1. Criar e ativar o ambiente virtual
python3 -m venv ~/scripts/cluster/venv
source ~/scripts/cluster/venv/bin/activate

# 2. Instalar as bibliotecas
pip install adafruit-circuitpython-bmp280 paho-mqtt gpiozero rpi-lgpio
```

## 4. Integração MQTT e Home Assistant
A comunicação `MQTT` é feita no broker Mosquitto provisionado pelo Docker Swarm no próprio nó, garantindo baixíssima latência.

**Broker:** `127.0.0.1` (Porta `1883`)

**Publicação (Telemetria):** Atualizada a cada 10 segundos.

**Tópicos Principais:**

- `homeassistant/sensor/cluster_case/temperature` (Valor instantâneo)
- `homeassistant/sensor/cluster_case/pressure` (Valor instantâneo)
- `homeassistant/switch/cluster_case/fan_1/state` (`retain=True`)
- `homeassistant/switch/cluster_case/fan_2/state` (`retain=True`)

**Nota:** Os estados dos coolers são enviados com `retain=True` para que o Home Assistant saiba instantaneamente se estão ligados ou desligados ao ser reiniciado.

Para que o Home Assistant leia estes dados, as entidades devem estar declaradas no `configuration.yaml` do Home Assistant sob o domínio `mqtt:`.

## 5. Execução e Inicialização com o S.O. (Systemd)
Para garantir que o serviço ligue junto com o Raspberry Pi e reinicie automaticamente em caso de falha, utilizamos o `systemd`.

1.  **Criar o arquivo de serviço:**
    ```bash
    sudo nano /etc/systemd/system/monitor_cluster.service
    ```

2.  **Conteúdo do serviço:**

    ```ini
    [Unit]
    Description=Monitor Termico do Cluster Case (BMP280 para MQTT)
    After=network.target

    [Service]
    ExecStart=/home/pi/scripts/cluster/venv/bin/python -u /home/pi/scripts/monitor_cluster.py
    WorkingDirectory=/home/pi/scripts
    Restart=always
    RestartSec=10
    User=pi

    [Install]
    WantedBy=multi-user.target
    ```

3.  **Ativar e Iniciar:**

    ```bash
    sudo systemctl daemon-reload
    sudo systemctl enable monitor_cluster.service
    sudo systemctl start monitor_cluster.service
    ```

## 6. Localização dos Arquivos (pi-node-5)
- **Diretório do Projeto:** `/home/pi/scripts/`
- **Script Principal:** `/home/pi/scripts/monitor_cluster.py`
- **Ambiente Virtual:** `/home/pi/scripts/cluster/venv/`
- **Serviço do Sistema:** `/etc/systemd/system/monitor_cluster.service`

## 7. Troubleshooting e Manutenção
Para aplicar manutenções, editar o script ou verificar falhas, utilize os comandos abaixo no `pi-node-5`:

### Reiniciar após alterar o código
Sempre que editar o arquivo `.py`, aplique as mudanças no serviço:

```bash
sudo systemctl restart monitor_cluster.service
```

### Visualizar Logs em Tempo Real
Para acompanhar a rampa térmica, as publicações no Mosquitto (📡 Enviado ->) ou eventuais erros de I2C:

```bash
journalctl -u monitor_cluster.service -f
```

### Interrupção Segura (Fail-Safe)
O script possui um bloco `KeyboardInterrupt` e tratamento de exceções. Se o serviço for parado ou reiniciado (`sudo systemctl stop monitor_cluster.service`), o sistema intercepta o sinal e desliga (envia `OFF`/`HIGH`) para ambos os relés dos exaustores, evitando que fiquem travados ligados indefinidamente caso o daemon morra.