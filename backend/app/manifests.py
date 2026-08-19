from kubernetes import client
from kubernetes.client.exceptions import ApiException
def build_namespace(user_id: str):
    namespace_name = f"user-{user_id}"
    namespace = client.V1Namespace(
        metadata=client.V1ObjectMeta(name=namespace_name)
    )
    return namespace


def build_secret(user_id: str, secret_data: dict):
    secret_name = f"user-{user_id}-secret"
    secret = client.V1Secret(
        metadata=client.V1ObjectMeta(name=secret_name),
        string_data=secret_data,
        type="Opaque"
    )
    return secret

def build_pvc(user_id: str, storage_size: str):
    pvc_name = f"user-{user_id}-pvc"
    pvc = client.V1PersistentVolumeClaim(
        metadata=client.V1ObjectMeta(name=pvc_name),
        spec=client.V1PersistentVolumeClaimSpec(
            access_modes=["ReadWriteOnce"],
            storage_class_name="local-path",
            resources=client.V1ResourceRequirements(
                requests={"storage": storage_size}
            )
        )
    )
    return pvc

def build_deployment(user_id: str, pg_version: str):
    deployment_name = f"user-{user_id}-deployment"
    deployment = client.V1Deployment(
        metadata=client.V1ObjectMeta(name=deployment_name),
        spec=client.V1DeploymentSpec(
            strategy=client.V1DeploymentStrategy(type="Recreate"),
            replicas=1,
            selector=client.V1LabelSelector(
                match_labels={"app": deployment_name}
            ),
            template=client.V1PodTemplateSpec(
                metadata=client.V1ObjectMeta(labels={"app": deployment_name}),
                spec=client.V1PodSpec(
                    containers=[
                        client.V1Container(
                            name="postgres",
                            image=f"postgres:{pg_version}",
                            ports=[client.V1ContainerPort(container_port=5432)],
                            env=[
                                client.V1EnvVar(
                                    name="POSTGRES_DB",
                                    value=f"user_{user_id}_db"
                                ),
                                client.V1EnvVar(
                                    name="POSTGRES_USER",
                                    value_from=client.V1EnvVarSource(
                                        secret_key_ref=client.V1SecretKeySelector(
                                            name=f"user-{user_id}-secret",
                                            key="username"
                                        )
                                    )
                                ),
                                client.V1EnvVar(
                                    name="POSTGRES_PASSWORD",
                                    value_from=client.V1EnvVarSource(
                                        secret_key_ref=client.V1SecretKeySelector(
                                            name=f"user-{user_id}-secret",
                                            key="password"
                                        )
                                    )
                                )
                            ],
                            readiness_probe=client.V1Probe(
                                _exec=client.V1ExecAction(
                                    command=["sh", "-c", "pg_isready -h localhost -U \"$POSTGRES_USER\" -d \"$POSTGRES_DB\""]
                                ),
                                initial_delay_seconds=5,
                                period_seconds=10,
                                timeout_seconds=5,
                                failure_threshold=3,
                                success_threshold=1
                            ),
                            liveness_probe=client.V1Probe(
                                _exec=client.V1ExecAction(
                                    command=["sh", "-c", "pg_isready -h localhost -U \"$POSTGRES_USER\" -d \"$POSTGRES_DB\""]
                                ),
                                initial_delay_seconds=20,
                                period_seconds=10,
                                timeout_seconds=5,
                                failure_threshold=3,
                                success_threshold=1
                            ),
                            volume_mounts=[
                                client.V1VolumeMount(
                                    name="postgres-storage",
                                    mount_path="/var/lib/postgresql/data"
                                )
                            ]
                        )
                    ],
                    volumes=[
                        client.V1Volume(
                            name="postgres-storage",
                            persistent_volume_claim=client.V1PersistentVolumeClaimVolumeSource(
                                claim_name=f"user-{user_id}-pvc"
                            )
                        )
                    ]
                )
            )
        )
    )
    return deployment

def build_service(user_id: str):
    service_name = f"user-{user_id}-service"
    service = client.V1Service(
        metadata=client.V1ObjectMeta(name=service_name),
        spec=client.V1ServiceSpec(
            selector={"app": f"user-{user_id}-deployment"},
            ports=[client.V1ServicePort(port=5432, target_port=5432)],
            type="ClusterIP"
        )
    )
    return service