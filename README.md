# Autoscaling ActiveMQ Consumer on Kubernetes with KEDA

This project demonstrates autoscaling a consumer Deployment based on ActiveMQ queue length using KEDA.

## Directory structure
- k8s/
  - base/
    - namespace.yaml: Namespace `messaging`
    - secrets.yaml: Secret for ActiveMQ credentials
  - app/
    - consumer-deployment.yaml: Sample consumer Deployment (image placeholder)
    - producer-deployment.yaml: Optional producer to generate load
  - keda/
    - trigger-auth.yaml: KEDA TriggerAuthentication referencing the Secret
    - scaledobject.yaml: KEDA ScaledObject for `consumer`
- docs/
  - LinkedIn-post-fa.md: Short Persian post

## Prerequisites
- Kubernetes cluster and kubectl
- KEDA v2.x installed
- ActiveMQ (Classic) accessible from cluster; web/management on port 8161 with Jolokia (/api/jolokia)
- Container registry for your producer/consumer images

## Build and push images
Replace placeholders with your registry/namespace/tag and Dockerfile paths.
```
docker login

# Producer
docker build -t <REGISTRY>/<NAMESPACE>/producer:<TAG> -f ./producer/Dockerfile .
docker push <REGISTRY>/<NAMESPACE>/producer:<TAG>

# Consumer
docker build -t <REGISTRY>/<NAMESPACE>/consumer:<TAG> -f ./consumer/Dockerfile .
docker push <REGISTRY>/<NAMESPACE>/consumer:<TAG>
```

## Deploy (order matters)
1) Base resources
```
kubectl apply -f k8s/base/namespace.yaml
kubectl apply -f k8s/base/secrets.yaml
```
2) App Deployments (update image placeholders first)
```
kubectl apply -f k8s/app/consumer-deployment.yaml
# Optional load generator
kubectl apply -f k8s/app/producer-deployment.yaml
```
3) KEDA resources
```
kubectl apply -f k8s/keda/trigger-auth.yaml
kubectl apply -f k8s/keda/scaledobject.yaml
```

## How it works
- KEDA queries ActiveMQ management (e.g., queue.messaging.svc.cluster.local:8161) for queue depth.
- The scaler uses targetQueueSize to derive desired replicas, limited by min/max.
- If the broker is unreachable, fallback keeps a safe number of replicas running.

## Test
- Send messages to the queue (e.g., `my_queue`).
- Observe scaling:
```
kubectl get deploy consumer -n messaging -w
kubectl get hpa -n messaging
kubectl logs deploy/keda-operator -n keda -f
```

## Troubleshooting
- 401/403: Check Secret values and TriggerAuthentication reference.
- 404: Verify broker DNS/port and Jolokia at /api/jolokia.
- brokerName mismatch: Use the exact name shown in ActiveMQ console MBeans.
- No scaling: Ensure Deployment is named `consumer` in namespace `messaging` and KEDA operator is running.

## Notes
- Example targets ActiveMQ Classic. For Artemis, use the Artemis scaler.
- Replace placeholder images with your real images and configure env vars to match your app.
