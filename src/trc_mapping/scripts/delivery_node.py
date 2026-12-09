#!/usr/bin/env python3
import math
import time
import rclpy
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult

# Coordenadas (x, y, yaw_rad) no referencial 'map' do mapa mapa1final.
# O mapa cobre aproximadamente x de -7.247 a 19.953 e y de -9.079 a 2.021.
DELIVERY_POINTS = {
    'base': (0.00, 0.00, 0.00),   # pose onde o robô arranca
    # Pontos de entrega definidos no mapa e validados no Gazebo.
    # O operador seleciona o destino no menu antes de iniciar a entrega.
    'sala_1': (-5.67, -5.13, 0.0),
    'sala_2': (11.23, -3.73, 0.0),
    'gabinete': (4.23, 0.87, 0.0),
}


def make_pose(navigator: BasicNavigator, x: float, y: float, yaw: float) -> PoseStamped:
    pose = PoseStamped()
    pose.header.frame_id = 'map'
    pose.header.stamp = navigator.get_clock().now().to_msg()
    pose.pose.position.x = float(x)
    pose.pose.position.y = float(y)
    pose.pose.orientation.z = math.sin(yaw / 2.0)
    pose.pose.orientation.w = math.cos(yaw / 2.0)
    return pose


def main():
    rclpy.init()
    navigator = BasicNavigator()

    # Diz ao AMCL onde o robô está. Não dependemos só do initial_pose do YAML.
    x, y, yaw = DELIVERY_POINTS['base']
    navigator.setInitialPose(make_pose(navigator, x, y, yaw))

    print('A aguardar que o Nav2 e o AMCL fiquem ativos...')
    navigator.waitUntilNav2Active()
    print('CargoBot pronto para entregas.')

    try:
        while rclpy.ok():
            print('\nDestinos disponíveis:', ', '.join(DELIVERY_POINTS.keys()))
            dest = input('Indique o destino (ou "sair"): ').strip().lower()
            if dest == 'sair':
                break
            if dest not in DELIVERY_POINTS:
                print('Destino inválido.')
                continue

            input('Coloque a encomenda no robô e prima ENTER para iniciar a entrega...')
            x, y, yaw = DELIVERY_POINTS[dest]
            goal_pose = make_pose(navigator, x, y, yaw)

            print(f'A navegar para "{dest}" ({x}, {y})...')
            navigator.goToPose(goal_pose)

            while not navigator.isTaskComplete():
                time.sleep(0.25)

            result = navigator.getResult()
            if result == TaskResult.SUCCEEDED:
                print(f'Chegou ao destino "{dest}".')
                input('Recetor: retire a encomenda e prima ENTER para confirmar a receção...')
                print('Entrega concluída com sucesso!')
            elif result == TaskResult.CANCELED:
                print('Entrega cancelada.')
            else:
                print(f'Falha na navegação (código: {result}). Verifique obstáculos ou localização.')
    except KeyboardInterrupt:
        # Se o utilizador fizer Ctrl+C a meio, o robô para em vez de continuar.
        navigator.cancelTask()
    finally:
        rclpy.shutdown()


if __name__ == '__main__':
    main()
