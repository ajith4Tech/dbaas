from kubernetes import client
import json

from logging_config import get_logger

logger = get_logger(__name__)

def build_service_account(user_id: str):
    service_account_name = f"user-{user_id}-service-account"
    logger.debug("Building service account %s", service_account_name)
    service_account = client.V1ServiceAccount(
        metadata=client.V1ObjectMeta(name=service_account_name)
    )
    return service_account

def build_namespace(user_id: str):
    namespace_name = f"user-{user_id}"
    logger.debug("Building namespace %s", namespace_name)
    namespace = client.V1Namespace(
        metadata=client.V1ObjectMeta(name=namespace_name)
    )
    return namespace


def build_secret(user_id: str, secret_data: dict):
    secret_name = f"user-{user_id}-secret"
    logger.debug("Building secret %s keys=%s", secret_name, sorted(secret_data.keys()))
    secret = client.V1Secret(
        metadata=client.V1ObjectMeta(name=secret_name),
        string_data=secret_data,
        type="Opaque"
    )
    return secret

def build_pvc(user_id: str, storage_size: str):
    pvc_name = f"user-{user_id}-pvc"
    logger.debug("Building PVC %s size=%s storage_class=local-path", pvc_name, storage_size)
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
    logger.debug("Building deployment %s postgres=%s", deployment_name, pg_version)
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
    logger.debug("Building service %s", service_name)
    service = client.V1Service(
        metadata=client.V1ObjectMeta(name=service_name),
        spec=client.V1ServiceSpec(
            selector={"app": f"user-{user_id}-deployment"},
            ports=[client.V1ServicePort(port=5432, target_port=5432)],
            type="ClusterIP"
        )
    )
    return service

def build_pgadmin_configmap(
    user_id: str,
    configmap_data: dict,
):
    configmap_name = f"user-{user_id}-pgadmin-config"
    configmap_data = {
        "pg_host": configmap_data.get("pg_host", f"user-{user_id}-service"),
        "pg_port": int(configmap_data.get("pg_port", 5432)),
        "pg_db": configmap_data.get("pg_db", f"user_{user_id}_db"),
        "pg_user": configmap_data.get("pg_user", f"user_{user_id}")
    }
    servers = {
        "Servers": {
            "1": {
                "Name": f"PostgreSQL-{user_id}",
                "Group": "Servers",
                "Host": configmap_data["pg_host"],
                "Port": configmap_data["pg_port"],
                "MaintenanceDB": configmap_data["pg_db"],
                "Username": configmap_data["pg_user"],
                "SSLMode": "prefer"
            }
        }
    }
    configmap = client.V1ConfigMap(
        metadata = client.V1ObjectMeta(
            name=configmap_name
        ),
        data = {
            "servers.json": json.dumps(servers, indent=2)
        }
    )
    return configmap

def build_pgadmin_secret(
    user_id: str,
    pgadmin_email: str,
    pgadmin_password: str
):
    secret_name = f"user-{user_id}-pgadmin-secret"
    secret = client.V1Secret(
        metadata=client.V1ObjectMeta(name=secret_name),
        string_data={
            "email": pgadmin_email,
            "password": pgadmin_password
        },
        type="Opaque"
    )
    return secret

def build_pgadmin_deployment(user_id: str):
    deployment_name = f"user-{user_id}-pgadmin-deployment"
    logger.debug("Building pgAdmin deployment %s", deployment_name)
    configmap_name = f"user-{user_id}-pgadmin-config"
    secret_name = f"user-{user_id}-pgadmin-secret"
    
    deployment = client.V1Deployment(
        metadata=client.V1ObjectMeta(name=deployment_name),
        spec=client.V1DeploymentSpec(
            replicas=1,
            strategy=client.V1DeploymentStrategy(type="Recreate"),
            selector=client.V1LabelSelector(
                match_labels={"app": deployment_name}
            ),
            template=client.V1PodTemplateSpec(
                metadata=client.V1ObjectMeta(labels={"app": deployment_name}),
                spec=client.V1PodSpec(
                    security_context=client.V1PodSecurityContext(
                        fs_group = 5050,
                        run_as_user = 5050
                    ),
                    containers=[
                        client.V1Container(
                            name="pgadmin",
                            image="dpage/pgadmin4:8",
                            ports=[client.V1ContainerPort(container_port=80)],
                            env=[
                                client.V1EnvVar(
                                    name="PGADMIN_DEFAULT_EMAIL",
                                    value_from=client.V1EnvVarSource(
                                        secret_key_ref=client.V1SecretKeySelector(
                                            name=secret_name,
                                            key="email"
                                        )
                                    )
                                ),
                                client.V1EnvVar(
                                    name="PGADMIN_DEFAULT_PASSWORD",
                                    value_from=client.V1EnvVarSource(
                                        secret_key_ref=client.V1SecretKeySelector(
                                            name=secret_name,
                                            key="password"
                                        )
                                    )
                                ),
                                client.V1EnvVar(
                                    name="SCRIPT_NAME",
                                    value=f"/pgadmin/{user_id}"
                                )
                            ],
                            volume_mounts=[
                                client.V1VolumeMount(
                                    name="pgadmin-config-volume",
                                    mount_path="/pgadmin4/servers.json",
                                    sub_path="servers.json",
                                    read_only=True
                                ),
                                client.V1VolumeMount(
                                    name="pgadmin-data",
                                    mount_path="/var/lib/pgadmin"
                                )
                            ]
                        )
                    ],
                    
                    volumes=[
                        client.V1Volume(
                            name="pgadmin-config-volume",
                            config_map=client.V1ConfigMapVolumeSource(
                                name=configmap_name
                            )
                        ),
                        client.V1Volume(
                            name="pgadmin-data",
                            persistent_volume_claim=client.V1PersistentVolumeClaimVolumeSource(
                                claim_name=f"user-{user_id}-pgadmin-pvc"
                            )   
                        )
                    ]
                )
            )
        )
    )
    return deployment

def build_pgadmin_service(user_id: str):
    service_name = f"user-{user_id}-pgadmin-service"
    
    service = client.V1Service(
        metadata = client.V1ObjectMeta(name=service_name),
        spec = client.V1ServiceSpec(
            selector={"app": f"user-{user_id}-pgadmin-deployment"},
            ports=[client.V1ServicePort(port=80, target_port=80)],
            type="ClusterIP"
        )
    )
    return service

def build_pgadmin_pvc(user_id: str, storage_size: str):
    pvc_name = f"user-{user_id}-pgadmin-pvc"
    logger.debug("Building pgAdmin PVC %s size=%s", pvc_name, storage_size)
    
    pvc = client.V1PersistentVolumeClaim(
        metadata = client.V1ObjectMeta(name=pvc_name),
        spec = client.V1PersistentVolumeClaimSpec(
            access_modes=["ReadWriteOnce"],
            storage_class_name="local-path",
            resources=client.V1ResourceRequirements(
                requests={"storage": storage_size}
            )
        )
    )
    return pvc

def build_pgadmin_ingress(user_id: str):
    ingress_name = f"user-{user_id}-pgadmin-ingress"
    logger.debug("Building pgAdmin ingress %s path=/pgadmin/%s", ingress_name, user_id)
    service_name = f"user-{user_id}-pgadmin-service"
    namespace_name = f"user-{user_id}"
    middleware_name = f"user-{user_id}-pgadmin-strip"
    ingress = client.V1Ingress(
        metadata = client.V1ObjectMeta(
            name=ingress_name,
             annotations={
                "traefik.ingress.kubernetes.io/router.entrypoints": "web",
            }
        ),
        spec = client.V1IngressSpec(
            rules = [
                client.V1IngressRule(
                    http=client.V1HTTPIngressRuleValue(
                        paths=[
                            client.V1HTTPIngressPath(
                                path=f"/pgadmin/{user_id}",
                                path_type="Prefix",
                                backend=client.V1IngressBackend(
                                    service=client.V1IngressServiceBackend(
                                        name = service_name,
                                        port=client.V1ServiceBackendPort(number=80)
                                    )
                                )
                            )
                        ]
                    )
                )
            ]
        )
    )
                                
    return ingress

def build_pgadmin_middleware(user_id: str):
    middleware_name = f"user-{user_id}-pgadmin-strip"
    return {
        "apiVersion": "traefik.io/v1alpha1",
        "kind": "Middleware",
        "metadata": {
            "name": middleware_name,
            "namespace": f"user-{user_id}"
        },
        "spec": {
            "stripPrefix": {
                "prefixes": [
                    f"/pgadmin/{user_id}"
                    ]
            }
        }
    }
    