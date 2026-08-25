from k3s_client import v1, apps_v1, networking_v1, custom_objects_api
from kubernetes.client.exceptions import ApiException
import manifests
from logging_config import get_logger

logger = get_logger(__name__)


def _is_not_found(error: Exception) -> bool:
    return isinstance(error, ApiException) and error.status == 404


def create_namespace(user_id: str):
    namespace = manifests.build_namespace(user_id)
    logger.info("Ensuring namespace exists for user_id=%s name=%s", user_id, namespace.metadata.name)
    try:
        v1.read_namespace(name=namespace.metadata.name)
        logger.info("Namespace '%s' already exists", namespace.metadata.name)
    except Exception as e:
        if _is_not_found(e):
            v1.create_namespace(body=namespace)
            logger.info("Namespace '%s' created", namespace.metadata.name)
        else:
            logger.exception("Failed to create or read namespace '%s'", namespace.metadata.name)
            raise


def create_secret(user_id: str, secret_data: dict):
    secret = manifests.build_secret(user_id, secret_data)
    namespace_name = f"user-{user_id}"
    logger.info(
        "Ensuring secret exists name=%s namespace=%s keys=%s",
        secret.metadata.name,
        namespace_name,
        sorted(secret_data.keys()),
    )
    try:
        v1.read_namespaced_secret(
            name=secret.metadata.name, namespace=namespace_name
        )
        logger.info(
            "Secret '%s' already exists in namespace '%s'",
            secret.metadata.name,
            namespace_name,
        )
    except Exception as e:
        if _is_not_found(e):
            v1.create_namespaced_secret(
                namespace=namespace_name,
                body=secret
            )
            logger.info(
                "Secret '%s' created in namespace '%s'",
                secret.metadata.name,
                namespace_name,
            )
        else:
            logger.exception(
                "Failed to create or read secret '%s' in namespace '%s'",
                secret.metadata.name,
                namespace_name,
            )
            raise


def create_pvc(user_id: str, storage_size: str):
    pvc = manifests.build_pvc(user_id, storage_size)
    namespace_name = f"user-{user_id}"
    logger.info(
        "Ensuring PVC exists name=%s namespace=%s size=%s",
        pvc.metadata.name,
        namespace_name,
        storage_size,
    )
    try:
        v1.read_namespaced_persistent_volume_claim(
            name=pvc.metadata.name, namespace=namespace_name
        )
        logger.info(
            "PersistentVolumeClaim '%s' already exists in namespace '%s'",
            pvc.metadata.name,
            namespace_name,
        )
    except Exception as e:
        if _is_not_found(e):
            v1.create_namespaced_persistent_volume_claim(
                namespace=namespace_name,
                body=pvc
            )
            logger.info(
                "PersistentVolumeClaim '%s' created in namespace '%s'",
                pvc.metadata.name,
                namespace_name,
            )
        else:
            logger.exception(
                "Failed to create or read PVC '%s' in namespace '%s'",
                pvc.metadata.name,
                namespace_name,
            )
            raise


def create_deployment(user_id: str):
    deployment = manifests.build_deployment(user_id, "14")
    namespace_name = f"user-{user_id}"
    logger.info(
        "Ensuring deployment exists name=%s namespace=%s",
        deployment.metadata.name,
        namespace_name,
    )
    try:
        apps_v1.read_namespaced_deployment(
            name=deployment.metadata.name, namespace=namespace_name
        )
        logger.info(
            "Deployment '%s' already exists in namespace '%s'",
            deployment.metadata.name,
            namespace_name,
        )
    except Exception as e:
        if _is_not_found(e):
            apps_v1.create_namespaced_deployment(
                namespace=namespace_name,
                body=deployment
            )
            logger.info(
                "Deployment '%s' created in namespace '%s'",
                deployment.metadata.name,
                namespace_name,
            )
        else:
            logger.exception(
                "Failed to create or read deployment '%s' in namespace '%s'",
                deployment.metadata.name,
                namespace_name,
            )
            raise


def create_service(user_id: str):
    service = manifests.build_service(user_id)
    namespace_name = f"user-{user_id}"
    logger.info(
        "Ensuring service exists name=%s namespace=%s",
        service.metadata.name,
        namespace_name,
    )
    try:
        v1.read_namespaced_service(
            name=service.metadata.name, namespace=namespace_name
        )
        logger.info(
            "Service '%s' already exists in namespace '%s'",
            service.metadata.name,
            namespace_name,
        )
    except Exception as e:
        if _is_not_found(e):
            v1.create_namespaced_service(
                namespace=namespace_name,
                body=service
            )
            logger.info(
                "Service '%s' created in namespace '%s'",
                service.metadata.name,
                namespace_name,
            )
        else:
            logger.exception(
                "Failed to create or read service '%s' in namespace '%s'",
                service.metadata.name,
                namespace_name,
            )
            raise


def create_pgadmin_secret(user_id: str, secret_data: dict):
    secret = manifests.build_pgadmin_secret(
        user_id, secret_data.get("pgadmin_email"), secret_data.get("pgadmin_password")
    )
    namespace_name = f"user-{user_id}"
    logger.info(
        "Ensuring pgAdmin secret exists name=%s namespace=%s",
        secret.metadata.name,
        namespace_name,
    )
    try:
        v1.read_namespaced_secret(
            name=secret.metadata.name, namespace=namespace_name
        )
        logger.info(
            "Secret '%s' already exists in namespace '%s'",
            secret.metadata.name,
            namespace_name,
        )
    except Exception as e:
        if _is_not_found(e):
            v1.create_namespaced_secret(
                namespace=namespace_name,
                body=secret
            )
            logger.info(
                "Secret '%s' created in namespace '%s'",
                secret.metadata.name,
                namespace_name,
            )
        else:
            logger.exception(
                "Failed to create or read pgAdmin secret '%s' in namespace '%s'",
                secret.metadata.name,
                namespace_name,
            )
            raise


def create_pgadmin_configmap(user_id: str, config_data: dict):
    configmap = manifests.build_pgadmin_configmap(user_id, config_data)
    namespace_name = f"user-{user_id}"
    logger.info(
        "Ensuring pgAdmin configmap exists name=%s namespace=%s host=%s db=%s",
        configmap.metadata.name,
        namespace_name,
        config_data.get("pg_host"),
        config_data.get("pg_db"),
    )
    try:
        v1.read_namespaced_config_map(
            name=configmap.metadata.name, namespace=namespace_name
        )
        logger.info(
            "ConfigMap '%s' already exists in namespace '%s'",
            configmap.metadata.name,
            namespace_name,
        )
    except Exception as e:
        if _is_not_found(e):
            v1.create_namespaced_config_map(
                namespace=namespace_name,
                body=configmap
            )
            logger.info(
                "ConfigMap '%s' created in namespace '%s'",
                configmap.metadata.name,
                namespace_name,
            )
        else:
            logger.exception(
                "Failed to create or read configmap '%s' in namespace '%s'",
                configmap.metadata.name,
                namespace_name,
            )
            raise


def create_pgadmin_pvc(user_id: str, storage_size: str):
    pvc = manifests.build_pgadmin_pvc(user_id, storage_size)
    namespace_name = f"user-{user_id}"
    logger.info(
        "Ensuring pgAdmin PVC exists name=%s namespace=%s size=%s",
        pvc.metadata.name,
        namespace_name,
        storage_size,
    )
    try:
        v1.read_namespaced_persistent_volume_claim(
            name=pvc.metadata.name, namespace=namespace_name
        )
        logger.info(
            "PersistentVolumeClaim '%s' already exists in namespace '%s'",
            pvc.metadata.name,
            namespace_name,
        )
    except Exception as e:
        if _is_not_found(e):
            v1.create_namespaced_persistent_volume_claim(
                namespace=namespace_name,
                body=pvc
            )
            logger.info(
                "PersistentVolumeClaim '%s' created in namespace '%s'",
                pvc.metadata.name,
                namespace_name,
            )
        else:
            logger.exception(
                "Failed to create or read pgAdmin PVC '%s' in namespace '%s'",
                pvc.metadata.name,
                namespace_name,
            )
            raise


def create_pgadmin_deployment(user_id: str):
    deployment = manifests.build_pgadmin_deployment(user_id)
    namespace_name = f"user-{user_id}"
    logger.info(
        "Ensuring pgAdmin deployment exists name=%s namespace=%s",
        deployment.metadata.name,
        namespace_name,
    )
    try:
        apps_v1.read_namespaced_deployment(
            name=deployment.metadata.name, namespace=namespace_name
        )
        logger.info(
            "Deployment '%s' already exists in namespace '%s'",
            deployment.metadata.name,
            namespace_name,
        )
    except Exception as e:
        if _is_not_found(e):
            apps_v1.create_namespaced_deployment(
                namespace=namespace_name,
                body=deployment
            )
            logger.info(
                "Deployment '%s' created in namespace '%s'",
                deployment.metadata.name,
                namespace_name,
            )
        else:
            logger.exception(
                "Failed to create or read pgAdmin deployment '%s' in namespace '%s'",
                deployment.metadata.name,
                namespace_name,
            )
            raise


def create_pgadmin_service(user_id: str):
    service = manifests.build_pgadmin_service(user_id)
    namespace_name = f"user-{user_id}"
    logger.info(
        "Ensuring pgAdmin service exists name=%s namespace=%s",
        service.metadata.name,
        namespace_name,
    )
    try:
        v1.read_namespaced_service(
            name=service.metadata.name, namespace=namespace_name
        )
        logger.info(
            "Service '%s' already exists in namespace '%s'",
            service.metadata.name,
            namespace_name,
        )
    except Exception as e:
        if _is_not_found(e):
            v1.create_namespaced_service(
                namespace=namespace_name,
                body=service
            )
            logger.info(
                "Service '%s' created in namespace '%s'",
                service.metadata.name,
                namespace_name,
            )
        else:
            logger.exception(
                "Failed to create or read pgAdmin service '%s' in namespace '%s'",
                service.metadata.name,
                namespace_name,
            )
            raise


def create_pgadmin_ingress(user_id: str):
    ingress = manifests.build_pgadmin_ingress(user_id)
    namespace_name = f"user-{user_id}"
    logger.info(
        "Ensuring pgAdmin ingress exists name=%s namespace=%s path=/pgadmin/%s",
        ingress.metadata.name,
        namespace_name,
        user_id,
    )
    try:
        networking_v1.read_namespaced_ingress(
            name=ingress.metadata.name,
            namespace=namespace_name
        )
        logger.info(
            "Ingress '%s' already exists in namespace '%s'",
            ingress.metadata.name,
            namespace_name,
        )
    except Exception as e:
        if _is_not_found(e):
            networking_v1.create_namespaced_ingress(
                namespace=namespace_name,
                body=ingress
            )
            logger.info(
                "Ingress '%s' created in namespace '%s'",
                ingress.metadata.name,
                namespace_name,
            )
        else:
            logger.exception(
                "Failed to create or read ingress '%s' in namespace '%s'",
                ingress.metadata.name,
                namespace_name,
            )
            raise


def create_pgadmin_middleware(user_id: str):
    namespace_name = f"user-{user_id}"
    middleware_name = f"user-{user_id}-pgadmin-strip"
    middleware = manifests.build_pgadmin_middleware(user_id)
    logger.info(
        "Ensuring pgAdmin middleware exists name=%s namespace=%s",
        middleware_name,
        namespace_name,
    )
    try:
        custom_objects_api.get_namespaced_custom_object(
            group="traefik.io",
            version="v1alpha1",
            namespace=namespace_name,
            plural="middlewares",
            name=middleware_name
        )
        logger.info(
            "Middleware '%s' already exists in namespace '%s'",
            middleware_name,
            namespace_name,
        )
    except ApiException as e:
        if e.status == 404:
            custom_objects_api.create_namespaced_custom_object(
                group="traefik.io",
                version="v1alpha1",
                namespace=namespace_name,
                plural="middlewares",
                body=middleware
            )
            logger.info(
                "Middleware '%s' created in namespace '%s'",
                middleware_name,
                namespace_name,
            )
        else:
            logger.exception(
                "Failed to create or read middleware '%s' in namespace '%s'",
                middleware_name,
                namespace_name,
            )
            raise


def create_pgadmin_resources(user_id: str, secret_data: dict, config_data: dict, storage_size: str):
    logger.info("Creating pgAdmin resources for user_id=%s storage_size=%s", user_id, storage_size)
    create_pgadmin_secret(user_id, secret_data)
    create_pgadmin_configmap(user_id, config_data)
    create_pgadmin_pvc(user_id, storage_size)
    create_pgadmin_deployment(user_id)
    create_pgadmin_service(user_id)
    # create_pgadmin_middleware(user_id)
    create_pgadmin_ingress(user_id)
    logger.info("Finished creating pgAdmin resources for user_id=%s", user_id)


if __name__ == "__main__":
    user_id = "praveen"
    secret_data = {
        "username": "user_praveen",
        "password": "user_praveen_password"
    }
    secret_data_pgadmin = {
        "pgadmin_email": "pgadmin@gmail.com",
        "pgadmin_password": "pgadmin_password"
    }
    config_data_pgadmin = {
        "pg_host": "user-praveen-service",
        "pg_port": 5432,
        "pg_db": "user_praveen_db",
        "pg_user": "user_praveen"
    }

    storage_size = "1Gi"
    logger.info("Starting resource creation for user_id=%s storage_size=%s", user_id, storage_size)
    create_namespace(user_id)
    create_secret(user_id, secret_data)
    create_pvc(user_id, storage_size)
    create_deployment(user_id)
    create_service(user_id)
    create_pgadmin_resources(user_id, secret_data_pgadmin, config_data_pgadmin, storage_size)
    logger.info("Completed resource creation for user_id=%s", user_id)


