from k3s_client import v1, apps_v1, networking_v1, custom_objects_api
from kubernetes.client.exceptions import ApiException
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

def create_pgadmin_secret(user_id: str, secret_data: dict):
    secret = manifests.build_pgadmin_secret(user_id, secret_data.get("pgadmin_email"), secret_data.get("pgadmin_password"))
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

def create_pgadmin_configmap(user_id: str, config_data: dict):
    configmap = manifests.build_pgadmin_configmap(user_id, config_data)
    namespace_name = f"user-{user_id}"
    try:
        v1.read_namespaced_config_map(
            name=configmap.metadata.name, namespace=namespace_name
        )
        print(f"ConfigMap '{configmap.metadata.name}' already exists in namespace '{namespace_name}'.")
    except Exception as e:
        if e.status == 404:
            v1.create_namespaced_config_map(
                namespace=namespace_name, 
                body=configmap
                )
            print(f"ConfigMap '{configmap.metadata.name}' created in namespace '{namespace_name}'.")
        else:
            raise

def create_pgadmin_pvc(user_id: str, storage_size: str):
    pvc = manifests.build_pgadmin_pvc(user_id, storage_size)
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
        else:
            raise
        
def create_pgadmin_deployment(user_id:str):
    deployment = manifests.build_pgadmin_deployment(user_id)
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

def create_pgadmin_service(user_id: str):
    service = manifests.build_pgadmin_service(user_id)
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
            print(f"Service '{service.metadata.name}' created in namespace '{namespace_name}'.")

def create_pgadmin_ingress(user_id: str):
    ingress = manifests.build_pgadmin_ingress(user_id)
    namespace_name = f"user-{user_id}"
    try:
        networking_v1.read_namespaced_ingress(
            name = ingress.metadata.name,
            namespace = namespace_name
        )
        print(f"Ingress '{ingress.metadata.name}' already exists in namespace '{namespace_name}'")
    except Exception as e:
        if e.status == 404:
            networking_v1.create_namespaced_ingress(
                namespace = namespace_name,
                body = ingress
            )
            print(f"Ingress '{ingress.metadata.name}' created in namespace '{namespace_name}'")
        else:
            raise

def create_pgadmin_middleware(user_id: str):
    namespace_name = f"user-{user_id}"
    middleware_name = f"user-{user_id}-pgadmin-strip"
    middleware = manifests.build_pgadmin_middleware(user_id)
    try:
        custom_objects_api.get_namespaced_custom_object(
            group="traefik.io",
            version="v1alpha1",
            namespace=namespace_name,
            plural="middlewares",
            name=middleware_name
        )
        print(
            f"Middleware '{middleware_name}' already exists in namespace '{namespace_name}'. "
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
            print(
                f"Middleware '{middleware_name}' created in namespace '{namespace_name}'."
            )
        else:
            raise
    




def create_pgadmin_resources(user_id: str, secret_data: dict, config_data: dict, storage_size: str):
    create_pgadmin_secret(user_id, secret_data)
    create_pgadmin_configmap(user_id, config_data)
    create_pgadmin_pvc(user_id, storage_size)
    create_pgadmin_deployment(user_id)
    create_pgadmin_service(user_id)
    #create_pgadmin_middleware(user_id)
    create_pgadmin_ingress(user_id)
    
    


if __name__ == "__main__":
    user_id = "ajith"
    secret_data = {
        "username": "user_ajith",
        "password": "user_ajith_password"
    }
    secret_data_pgadmin = {
        "pgadmin_email": "pgadmin@gmail.com",
        "pgadmin_password": "pgadmin_password"
    }
    config_data_pgadmin = {
        "pg_host": "user-ajith-service",
        "pg_port": 5432,
        "pg_db": "user_ajith_db",
        "pg_user": "user_ajith"
    }
    
    storage_size = "1Gi"
    # create_namespace(user_id)
    # create_secret(user_id, secret_data)
    # create_pvc(user_id, storage_size)
    # create_deployment(user_id)
    # create_service(user_id)
    
    print("Secret Data:", secret_data_pgadmin)
    print("Config Data:", config_data_pgadmin)
    print("Storage Size:", storage_size)
    print("Creating resources for user:", user_id)
    create_pgadmin_resources(user_id, secret_data_pgadmin, config_data_pgadmin, storage_size)