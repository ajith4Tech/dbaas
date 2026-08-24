from k3s_client import v1, apps_v1
from logging_config import get_logger

logger = get_logger(__name__)


def list_namespaces():
    logger.debug("Listing namespaces")
    namespaces = v1.list_namespace(watch=False)
    names = [ns.metadata.name for ns in namespaces.items]
    logger.info("Found %s namespaces", len(names))
    return names


def list_secrets(namespace: str):
    logger.debug("Listing secrets in namespace=%s", namespace)
    secrets = v1.list_namespaced_secret(namespace=namespace, watch=False)
    names = [secret.metadata.name for secret in secrets.items]
    logger.info("Found %s secrets in namespace=%s", len(names), namespace)
    return names


def list_deployments(namespace: str):
    logger.debug("Listing deployments in namespace=%s", namespace)
    deployments = apps_v1.list_namespaced_deployment(namespace=namespace, watch=False)
    names = [deployment.metadata.name for deployment in deployments.items]
    logger.info("Found %s deployments in namespace=%s", len(names), namespace)
    return names


def list_pvcs(namespace: str):
    logger.debug("Listing PVCs in namespace=%s", namespace)
    pvcs = v1.list_namespaced_persistent_volume_claim(namespace=namespace, watch=False)
    names = [pvc.metadata.name for pvc in pvcs.items]
    logger.info("Found %s PVCs in namespace=%s", len(names), namespace)
    return names


def list_services(namespace: str):
    logger.debug("Listing services in namespace=%s", namespace)
    services = v1.list_namespaced_service(namespace=namespace, watch=False)
    names = [service.metadata.name for service in services.items]
    logger.info("Found %s services in namespace=%s", len(names), namespace)
    return names


if __name__ == "__main__":
    logger.info("Listing cluster resources")
    print("Namespaces:", list_namespaces())
    for ns in list_namespaces():
        print(f"Secrets in {ns}:", list_secrets(ns))
        print(f"Deployments in {ns}:", list_deployments(ns))
        print(f"PVCs in {ns}:", list_pvcs(ns))
        print(f"Services in {ns}:", list_services(ns))
