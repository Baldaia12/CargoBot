# CargoBot

Projeto desenvolvido em ROS 2 Jazzy, Ubuntu 24.04 LTS e Gazebo Harmonic.
Todos os testes foram realizados em simulação.

## Estrutura

```text
TRC/
├── README.md
├── ambiente.bash
├── src/
├── aulas/
├── maps/
├── videos/
└── relatorio/
```

As pastas `build/`, `install/` e `log/` são criadas automaticamente e não devem ser incluídas no ZIP.

## 1. Instalação das dependências

Abrir um terminal novo:

```bash
sudo apt update

sudo apt install -y \
  python3-colcon-common-extensions \
  python3-rosdep \
  ros-jazzy-ros-gz \
  ros-jazzy-navigation2 \
  ros-jazzy-nav2-bringup \
  ros-jazzy-slam-toolbox \
  ros-jazzy-teleop-twist-keyboard \
  ros-jazzy-gz-ros2-control \
  ros-jazzy-rviz2
```

Se o `rosdep` ainda não tiver sido inicializado:

```bash
sudo rosdep init
```

Atualizar as dependências:

```bash
rosdep update
```

## 2. Compilação

Entrar na raiz do projeto:

```bash
cd /caminho/para/TRC
```

Carregar o ROS:

```bash
source /opt/ros/jazzy/setup.bash
```

Instalar as dependências dos pacotes do projeto:

```bash
rosdep install \
  --from-paths src aulas \
  --ignore-src \
  --rosdistro jazzy \
  -r -y
```

Compilar:

```bash
colcon build \
  --symlink-install \
  --parallel-workers 3 \
  --cmake-args -DBUILD_TESTING=OFF
```

Em todos os terminais usados durante a execução, carregar:

```bash
source ambiente.bash
```

## 3. Requisito 1 -- Mapeamento manual

### Terminal 1

```bash
cd /caminho/para/TRC
source ambiente.bash

ros2 launch trc_mapping manual.launch.py
```

### Terminal 2

```bash
cd /caminho/para/TRC
source ambiente.bash

ros2 run teleop_twist_keyboard teleop_twist_keyboard \
  --ros-args \
  -p stamped:=true \
  -p use_sim_time:=true \
  -p speed:=0.2
```

Controlos principais:

- `i` -- avançar;
- `j` -- rodar para a esquerda;
- `l` -- rodar para a direita;
- `k` -- parar.

Percorrer manualmente os corredores e as salas.

### Guardar o mapa manual

Manter a simulação aberta e abrir outro terminal:

```bash
cd /caminho/para/TRC
source ambiente.bash

ros2 run nav2_map_server map_saver_cli \
  -f maps/NOME_MAPA_MANUAL \
  --ros-args \
  -p use_sim_time:=true \
  -p save_map_timeout:=15.0
```

Substituir `NOME_MAPA_MANUAL` pelo nome pretendido, sem escrever `.pgm` ou `.yaml`.

Serão criados:

```text
maps/NOME_MAPA_MANUAL.pgm
maps/NOME_MAPA_MANUAL.yaml
```

## 4. Requisito 2 -- Exploração autónoma

Fechar primeiro a execução manual com `Ctrl+C`.

### Iniciar a exploração

```bash
cd /caminho/para/TRC
source ambiente.bash

ros2 launch trc_mapping autonomous_mapping.launch.py
```

Não iniciar o teleop durante esta execução. O robô deve explorar autonomamente.

### Guardar o mapa autónomo

Manter a simulação aberta e abrir outro terminal:

```bash
cd /caminho/para/TRC
source ambiente.bash

ros2 run nav2_map_server map_saver_cli \
  -f maps/NOME_MAPA_AUTONOMO \
  --ros-args \
  -p use_sim_time:=true \
  -p save_map_timeout:=15.0
```

Substituir `NOME_MAPA_AUTONOMO` pelo nome pretendido.

Serão criados:

```text
maps/NOME_MAPA_AUTONOMO.pgm
maps/NOME_MAPA_AUTONOMO.yaml
```

## 5. Requisito 3 -- Navegação autónoma

Fechar a exploração autónoma antes de iniciar.

Substituir `NOME_MAPA_MANUAL` pelo nome escolhido no requisito 1:

```bash
cd /caminho/para/TRC
source ambiente.bash

ros2 launch trc_mapping navigation.launch.py \
  map:="$(pwd)/maps/NOME_MAPA_MANUAL.yaml"
```

No RViz:

1. selecionar **2D Goal Pose** no **+**;
2. clicar numa zona livre;


## 6. Requisito 4 -- Entrega de carga

Manter o `navigation.launch.py` a correr e abrir outro terminal:

```bash
cd /caminho/para/TRC
source ambiente.bash

ros2 run trc_mapping delivery_node.py
```

Escolher um destino:

```text
base
sala_1
sala_2
gabinete
sair
```

Depois de escolher o destino:

1. pressionar `Enter`;
2. confirmar a colocação da encomenda com `Enter`;
3. aguardar a chegada do robô;
4. confirmar a receção com `Enter`.

Para terminar:

```text
sair
```


```
