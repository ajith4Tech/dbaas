from kubernetes import client, config

from logging_config import get_logger

logger = get_logger(__name__)

try:
    config.load_kube_config()
    logger.info("Loaded kubeconfig and initialized Kubernetes API clients")
except Exception:
    logger.exception("Failed to load kubeconfig")
    raise

v1 = client.CoreV1Api()
apps_v1 = client.AppsV1Api()
networking_v1 = client.NetworkingV1Api()
custom_objects_api = client.CustomObjectsApi()
