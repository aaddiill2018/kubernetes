import kopf                        # pip install kopf kubernetes
import kubernetes

@kopf.on.create('mycompany.com', 'v1', 'databases')
def create_database(spec, name, namespace, **kwargs):
    engine   = spec.get('engine', 'postgres')
    replicas = spec.get('replicas', 1)
    storage  = spec.get('storage', '1Gi')

    print(f"Creating database {name}: {engine} x{replicas}")

    # create deployment
    api = kubernetes.client.AppsV1Api()
    deployment = {
        "apiVersion": "apps/v1",
        "kind": "Deployment",
        "metadata": {"name": f"db-{name}", "namespace": namespace},
        "spec": {
            "replicas": replicas,
            "selector": {"matchLabels": {"app": f"db-{name}"}},
            "template": {
                "metadata": {"labels": {"app": f"db-{name}"}},
                "spec": {
                    "containers": [{
                        "name": "database",
                        "image": f"{engine}:latest"
                    }]
                }
            }
        }
    }
    api.create_namespaced_deployment(namespace, deployment)

@kopf.on.delete('mycompany.com', 'v1', 'databases')
def delete_database(spec, name, namespace, **kwargs):
    print(f"Deleting database {name}")
    api = kubernetes.client.AppsV1Api()
    api.delete_namespaced_deployment(f"db-{name}", namespace)