from k3s_client import v1, apps_v1
import manifests

def create_namespace(user_id: str):
    namespace = manifests.build_namespace(user_id)
    if not v1.read_namespace(name=namespace.metadata.name):
        v1.create_namespace(body=namespace)
        print(f"Namespace '{namespace.metadata.name}' created.")
    else:
        print(f"Namespace '{namespace.metadata.name}' already exists.")
    
def list_namespaces():
    namespaces = v1.list_namespace(watch=False)
    print("Listing namespaces:")
    for ns in namespaces.items:
        print(ns.metadata.name)

def create_secret(user_id: str, secret_data: dict):
    secret = manifests.build_secret(user_id, secret_data)
    namespace_name = f"user-{user_id}"
    try:
        v1.read_namespaced_secret(
            name=secret.metadata.name, namespace=namespace_name
        )
        print(f"Secret '{secret.metadata.name}' already exists in namespace '{namespace_name}'.")
    except Exception as e:
        if e.status == 404:
            v1.create_namespaced_secret(
                namespace=namespace_name, 
                body=secret
                )
            print(f"Secret '{secret.metadata.name}' created in namespace '{namespace_name}'.")

def create_pvc(user_id: str, storage_size: str):
    pvc = manifests.build_pvc(user_id, storage_size)
    namespace_name = f"user-{user_id}"
    try:
        v1.read_namespaced_persistent_volume_claim(
            name=pvc.metadata.name, namespace=namespace_name
        )
        print(f"PersistentVolumeClaim '{pvc.metadata.name}' already exists in namespace '{namespace_name}'.")
    except Exception as e:
        if e.status == 404:
            v1.create_namespaced_persistent_volume_claim(
                namespace=namespace_name, 
                body=pvc
                )
            print(f"PersistentVolumeClaim '{pvc.metadata.name}' created in namespace '{namespace_name}'.")

def create_deployment(user_id: str):
    deployment = manifests.build_deployment(user_id, "14")
    namespace_name = f"user-{user_id}"
    try:
        apps_v1.read_namespaced_deployment(
            name=deployment.metadata.name, namespace=namespace_name
        )
        print(f"Deployment '{deployment.metadata.name}' already exists in namespace '{namespace_name}'.")
    except Exception as e:
        if e.status == 404:
            apps_v1.create_namespaced_deployment(
                namespace=namespace_name, 
                body=deployment
                )
            print(f"Deployment '{deployment.metadata.name}' created in namespace '{namespace_name}'.")

def create_service(user_id: str):
    service = manifests.build_service(user_id)
    namespace_name = f"user-{user_id}"
    try:
        v1.read_namespaced_service(
            name=service.metadata.name, namespace=namespace_name
        )
        print(f"Service '{service.metadata.name}' already exists in namespace '{namespace_name}'.")
    except Exception as e:
        if e.status == 404:
            v1.create_namespaced_service(
                namespace=namespace_name, 
                body=service
                )
        print(f"Service '{service.metadata.name}' created.")
    else:
        print(f"Service '{service.metadata.name}' already exists.")


if __name__ == "__main__":
    user_id = "ajith"
    secret_data = {
        "username": "user_ajith",
        "password": "user_ajith_password"
    }
    storage_size = "1Gi"
    create_namespace(user_id)
    create_secret(user_id, secret_data)
    create_pvc(user_id, storage_size)
    create_deployment(user_id)
    create_service(user_id)