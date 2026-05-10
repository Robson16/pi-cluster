# Documentação Técnica: Cluster Monitor Service

## 1. Visão Geral do Sistema

O serviço cluster-monitor.service gerencia ativamente a dissipação térmica da enclosure do cluster (caixa de MDF). O script lê dados de um sensor I2C e atua de forma autônoma sobre os GPIOs, publicando a telemetria via MQTT para o Home Assistant.

## 2. Lógica Térmica (Rampa com Histerese)

O sistema possui dois exaustores (fan_1 no GPIO 27 e fan_2 no GPIO 22) que operam em estágios distintos de calor:

### Estágio 1 (Exaustor Principal)

- **Liga (Trigger ON):** Quando a temperatura atinge 35.0°C ou mais.
- **Desliga (Trigger OFF):** Quando a temperatura cai para 32.0°C ou menos.
- **Objetivo:** Manter a caixa em uma média térmica saudável de 33-34°C, evitando ciclos rápidos de liga/desliga no cooler primário.

### Estágio 2 (Exaustor de Emergência)

- **Liga (Trigger ON):** Quando a temperatura atinge o nível crítico de 40.0°C.
- **Desliga (Trigger OFF):** Quando a temperatura cai para 37.0°C ou menos.
- **Objetivo:** Fornecer resfriamento de emergência caso a carga computacional aumente drasticamente ou a temperatura ambiente esteja muito alta.

## 3. Topologia de Rede e Comunicação

O script garante alta disponibilidade de telemetria através da seguinte ordem de conexão MQTT:

- **Tentativa 1 (127.0.0.1):** Tenta conexão local caso o Mosquitto esteja alocado pelo Swarm no próprio nó 2.
- **Tentativa 2 (192.168.1.250):** Conecta via IP Virtual (Keepalived / Routing Mesh) garantindo que alcançará o broker independentemente do nó em que o container estiver rodando.

### Publicação de Dados

- Atualiza a cada 10 segundos (UPDATE_INTERVAL).
- Envia as chaves com `retain=True` para os estados dos exaustores, garantindo que o Home Assistant saiba o estado correto dos coolers mesmo que o HA seja reiniciado.

## 4. Localização dos Arquivos

- **Diretório do Projeto:** `/home/pi/cluster-monitor/`
- **Script Principal:** `/home/pi/cluster-monitor/cluster-monitor.py`
- **Ambiente Virtual:** Utiliza um venv dedicado na pasta do projeto para isolamento das bibliotecas.

## 5. Troubleshooting e Manutenção

Para aplicar manutenções, editar o script ou verificar falhas, utilize os comandos abaixo no pi-node-2:

#### Reiniciar após alterar código

Sempre que editar o arquivo .py, aplique as mudanças com:

```bash
sudo systemctl restart cluster-monitor.service
```
#### Visualizar Logs e Gatilhos de Temperatura

Para acompanhar a rampa térmica "ao vivo" (visualizar os prints do script como "🔥 Temp alta"):

```bash
journalctl -u cluster-monitor.service -f
```
#### Interrupção Segura

Se o serviço for parado (`sudo systemctl stop cluster-monitor.service`), o bloco KeyboardInterrupt no código garantirá que ambos os exaustores sejam desligados, evitando que fiquem travados ligados indefinidamente.