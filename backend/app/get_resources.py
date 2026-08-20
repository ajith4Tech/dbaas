from k3s_client import v1, apps_v1

def list_namespaces():
    namespaces = v1.list_namespace(watch=False)
    return [ns.metadata.name for ns in namespaces.items]

def list_secrets(namespace: str):
    secrets = v1.list_namespaced_secret(namespace=namespace, watch=False)
    return [secret.metadata.name for secret in secrets.items]

def list_deployments(namespace: str):
    deployments = apps_v1.list_namespaced_deployment(namespace=namespace, watch=False)
    return [deployment.metadata.name for deployment in deployments.items]

def list_pvcs(namespace: str):
    pvcs = v1.list_namespaced_persistent_volume_claim(namespace=namespace, watch=False)
    return [pvc.metadata.name for pvc in pvcs.items]

def list_services(namespace: str):
    services = v1.list_namespaced_service(namespace=namespace, watch=False)
    return [service.metadata.name for service in services.items]


if __name__ == "__main__":
    print("Namespaces:", list_namespaces())
    for ns in list_namespaces():
        print(f"Secrets in {ns}:", list_secrets(ns))
        print(f"Deployments in {ns}:", list_deployments(ns))
        print(f"PVCs in {ns}:", list_pvcs(ns))
        print(f"Services in {ns}:", list_services(ns))