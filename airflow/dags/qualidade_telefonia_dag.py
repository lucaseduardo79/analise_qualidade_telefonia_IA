from airflow import DAG
from airflow.providers.amazon.aws.operators.ecs import ECSOperator
from airflow.providers.amazon.aws.sensors.ecs import ECSTaskSensor
from datetime import datetime, timedelta

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 3,
    'retry_delay': timedelta(minutes=5)
}

dag = DAG(
    'qualidade_telefonia_ecs',
    default_args=default_args,
    description='Executa análise de qualidade de telefonia via ECS',
    schedule_interval='@daily',
    catchup=False
)

launch_ecs_task = ECSOperator(
    task_id='launch_ecs_task',
    dag=dag,
    cluster='qualidade-telefonia-cluster',
    task_definition="{{ var.value.qualidade_telefonia_task_definition_arn }}",
    launch_type='FARGATE',
    overrides={},
    network_configuration={
        'awsvpcConfiguration': {
            'subnets': ["{{ var.value.subnet_id }}"],
            'securityGroups': ["{{ var.value.security_group_id }}"],
            'assignPublicIp': 'ENABLED'
        }
    },
    aws_conn_id='aws_default',
    region_name="{{ var.value.aws_region }}",
    awake=True,
    poll_interval=30
)

check_task_status = ECSTaskSensor(
    task_id='check_task_status',
    dag=dag,
    cluster='qualidade-telefonia-cluster',
    task_id_to_check=launch_ecs_task.output,
    aws_conn_id='aws_default',
    region_name="{{ var.value.aws_region }}"
)

launch_ecs_task >> check_task_status
