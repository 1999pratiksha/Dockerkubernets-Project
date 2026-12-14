# Kubernetes Production Troubleshooting – Scenario-Based Interview Questions

## 1. CrashLoopBackOff Error

**⭐ S – Situation:**

The application pod is repeatedly restarting, and its status shows `CrashLoopBackOff`.

**⭐ T – Task:**

Identify why the container is terminating and fix the underlying application or configuration issue.

**⭐ A – Action:**

1. Check the pod status:

```bash
kubectl get pods -n solvative
```

2. Describe the pod:

```bash
kubectl describe pod <pod-name> -n solvative
```

3. Check the current container logs:

```bash
kubectl logs <pod-name> -n solvative
```

4. Check the previous container logs:

```bash
kubectl logs <pod-name> -n solvative --previous
```

5. Check the container exit code:

```bash
kubectl get pod <pod-name> -n solvative -o jsonpath='{.status.containerStatuses[*].lastState.terminated.exitCode}'
```

6. Check events:

```bash
kubectl get events -n solvative --sort-by='.lastTimestamp'
```

**Possible causes:**
- Application configuration error.
- Incorrect environment variables.
- Application process exits immediately.
- Database or external service connectivity failure.
- Incorrect container command or entrypoint.
- Liveness probe failure.
- OOMKilled due to exceeding memory limits.

**⭐ R – Resolution:**

- Fix the application configuration.
- Correct environment variables and secrets.
- Fix the application startup command.
- Check database connectivity.
- Adjust resource limits after coordinating with the application team.
- Correct the probe configuration.

Verify:

```bash
kubectl get pods -n solvative -w
kubectl logs <pod-name> -n solvative
```

The pod should become Running and Ready without repeated restarts.

---

## 2. What is OOMKilled? How do you troubleshoot it?

**⭐ S – Situation:**

The application container suddenly terminates, and its last termination reason shows `OOMKilled`.

OOM stands for Out Of Memory.

It happens when a container exceeds its available memory limit, and the Linux kernel's OOM killer terminates the process.

**⭐ T – Task:**

Identify why the application is consuming more memory than allocated and determine whether the issue is caused by a memory leak, insufficient memory, or application behaviour.

**⭐ A – Action:**

1. Check pod status:

```bash
kubectl get pods -n solvative
```

2. Describe the pod:

```bash
kubectl describe pod <pod-name> -n solvative
```

Look for:

```text
Reason: OOMKilled
Exit Code: 137
```

3. Check previous logs:

```bash
kubectl logs <pod-name> -n solvative --previous
```

4. Check memory consumption:

```bash
kubectl top pod -n solvative
```

5. Check node memory:

```bash
kubectl top nodes
```

6. Check configured memory requests and limits:

```bash
kubectl get deployment solvative-nodejs -n solvative -o yaml
```

7. Check container resource configuration:

```bash
kubectl describe pod <pod-name> -n solvative
```

**Possible causes:**

- Application memory leak.
- Insufficient memory limit.
- High traffic resulting in increased memory consumption.
- Large data processing.
- Memory-intensive application operations.
- Memory-intensive background jobs.

**⭐ R – Resolution:**

- Identify memory leaks with the application team.
- Analyze application memory consumption.
- Increase the memory limit after taking approval from the application team.
- Optimize application code.
- Configure appropriate memory requests and limits.
- Monitor memory consumption after the changes.

Example:

```yaml
resources:
  requests:
    memory: "256Mi"
  limits:
    memory: "512Mi"
```

Verify:

```bash
kubectl top pod -n solvative
kubectl describe pod <pod-name> -n solvative
```

**Important interview point:** Exit code 137 indicates SIGKILL, but it does not independently prove OOMKilled. Confirm the termination reason.

---

## 3. ImagePullBackOff Error

**⭐ S – Situation:**

The pod is unable to download the container image from Docker Hub or a private container registry. Its status shows `ImagePullBackOff`.

**⭐ T – Task:**

Identify why Kubernetes cannot pull the image.

**⭐ A – Action:**

1. Check pod status:

```bash
kubectl get pods -n solvative
```

2. Describe the pod:

```bash
kubectl describe pod <pod-name> -n solvative
```

3. Check events:

```bash
kubectl get events -n solvative --sort-by='.lastTimestamp'
```

Look for:
- Image not found.
- Authentication required.
- Invalid image tag.
- Registry connectivity failure.
- Image pull secret not found.

4. Check the image configured in the deployment:

```bash
kubectl get deployment solvative-nodejs -n solvative -o yaml
```

5. Check image pull secrets:

```bash
kubectl get secrets -n solvative
```

**Possible causes:**

- Incorrect image name.
- Incorrect image tag.
- Image does not exist in Docker Hub.
- Private repository authentication failure.
- Incorrect imagePullSecrets.
- Network connectivity issue with the registry.

**⭐ R – Resolution:**

Correct the image name and tag.

```bash
kubectl set image deployment/solvative-nodejs solvative-nodejs=naikpratiksha06/solvative-nodejs:v2 -n solvative
```

For private repositories, configure the correct image pull secret.

```bash
kubectl create secret docker-registry dockerhub-secret \
  --docker-server=https://index.docker.io/v1/ \
  --docker-username=<username> \
  --docker-password=<password> \
  -n solvative
```

Verify:

```bash
kubectl get pods -n solvative
```

---

## 4. Common Pod Failure States

**⭐ S – Situation:**

The application is not working because one or more pods are not reaching the Running and Ready state.

**⭐ T – Task:**

Identify the pod state and troubleshoot the underlying problem.

**⭐ A – Action:**

Check all pods:

```bash
kubectl get pods -n solvative -o wide
```

Describe the affected pod:

```bash
kubectl describe pod <pod-name> -n solvative
```

Check events:

```bash
kubectl get events -n solvative --sort-by='.lastTimestamp'
```

**Common pod states:**

| Pod state | Meaning | Possible reason |
|---|---|---|
| Pending | Pod is waiting for scheduling or setup | Insufficient resources, PVC, taints |
| ContainerCreating | Container is being prepared | Image download, volume mount, networking |
| Running | At least one container is running | Check readiness separately |
| CrashLoopBackOff | Container repeatedly crashes | Application error, OOM |
| ImagePullBackOff | Image download repeatedly fails | Wrong image or authentication |
| ErrImagePull | Image pull attempt failed | Image or registry problem |
| CreateContainerConfigError | Container configuration failed | Missing Secret or ConfigMap |
| Evicted | Kubelet evicted the pod | Node resource pressure |
| Terminating | Pod is being deleted | Graceful shutdown or stuck finalizer |

**⭐ R – Resolution:**

Use the pod's describe output, logs, and events to identify the actual reason.

Apply the appropriate fix:
- Pending: Fix scheduling or volume issues.
- CrashLoopBackOff: Fix application startup or resource issues.
- ImagePullBackOff: Correct image configuration.
- Evicted: Resolve node resource pressure.
- ContainerCreating: Investigate image, storage, and networking.

---

## 5. Application Traffic Is Increasing – How Will You Scale?

**⭐ S – Situation:**

Application traffic is increasing, and existing pods are unable to handle the number of incoming requests. Response time increases and application performance degrades.

**⭐ T – Task:**

Scale the application to handle increased traffic and monitor whether the scaling is successful.

**⭐ A – Action:**

**Step 1: Understand what happens when traffic increases.**

- More users send requests to the application.
- Application CPU and memory consumption may increase.
- Response time increases.
- Existing pods may become overloaded.
- Requests may start failing.
- We need to increase application capacity.

**Step 2: Monitor current resource utilization.**

```bash
kubectl top nodes
kubectl top pods -n solvative
```

Check current deployment:

```bash
kubectl get deployment -n solvative
```

**Step 3: Decide between HPA and VPA.**

| HPA | VPA |
|---|---|
| Horizontal Pod Autoscaler | Vertical Pod Autoscaler |
| Increases or decreases pod replicas | Adjusts CPU and memory requests |
| Useful for handling increasing traffic | Useful when individual pods need more resources |
| Scales out/in | Adjusts resources allocated to containers |

For increasing application traffic, I would generally choose HPA.

**Step 4: Configure HPA.**

First ensure that Metrics Server is working:

```bash
kubectl top pods -n solvative
kubectl top nodes
```

Create HPA:

```bash
kubectl autoscale deployment solvative-nodejs \
  --cpu-percent=70 \
  --min=2 \
  --max=10 \
  -n solvative
```

Check HPA:

```bash
kubectl get hpa -n solvative
```

Describe HPA:

```bash
kubectl describe hpa -n solvative
```

**Step 5: Monitor scaling.**

```bash
kubectl get hpa -n solvative -w
```

```bash
kubectl get pods -n solvative -w
```

```bash
kubectl top pods -n solvative
```

**Step 6: Verify whether scaling is successful.**

- Check whether replica count increases.
- Check whether new pods become Ready.
- Check CPU utilization.
- Check application response time.
- Check whether requests are successfully handled.
- Check whether error rates decrease.

**⭐ R – Resolution:**

HPA automatically increases the number of replicas when the configured metric exceeds the target and scales down when demand decreases, subject to its scaling policies and stabilization settings.

I would confirm that all new replicas are Ready and that application latency and error rates have improved.

**Important:** HPA needs resource requests for CPU utilization-based scaling. VPA and HPA can also work together, but their CPU resource management must be configured carefully.

---

## 6. What Happens If the Master/Control Plane Node Fails?

**⭐ S – Situation:**

The Kubernetes master/control plane node suddenly becomes unavailable.

**⭐ T – Task:**

Determine whether existing workloads continue running and restore control-plane functionality.

**⭐ A – Action:**

Check node status:

```bash
kubectl get nodes
```

Check control-plane pods:

```bash
kubectl get pods -n kube-system -o wide
```

Check cluster information:

```bash
kubectl cluster-info
```

On the master node, check services:

```bash
sudo systemctl status kubelet
sudo systemctl status containerd
```

Check kubelet logs:

```bash
sudo journalctl -u kubelet -n 100 --no-pager
```

**What happens?**

- Existing worker-node containers generally continue running.
- Existing application traffic can continue if networking and application dependencies remain healthy.
- New deployments and scheduling decisions cannot be managed normally.
- Scaling and other API operations may fail.
- If the control plane is restored, normal management can resume.

**⭐ R – Resolution:**

- Check EC2 instance health.
- Check network connectivity.
- Check kubelet and container runtime.
- Investigate API server and etcd health.
- Restore the failed control-plane components.
- For production, use a highly available control plane with multiple control-plane nodes and an appropriately configured etcd quorum.

**Interview point:** A single-master kubeadm cluster is a single point of failure for cluster management.

---

## 7. What Happens If a Worker Node Fails?

**⭐ S – Situation:**

A worker node suddenly becomes NotReady or stops responding.

**⭐ T – Task:**

Identify the reason for node failure and ensure application workloads are running on healthy nodes.

**⭐ A – Action:**

Check nodes:

```bash
kubectl get nodes -o wide
```

Describe the failed node:

```bash
kubectl describe node <node-name>
```

Check node conditions:

```bash
kubectl get node <node-name> -o yaml
```

Check pods:

```bash
kubectl get pods -A -o wide
```

On the affected worker:

```bash
sudo systemctl status kubelet
sudo systemctl status containerd
```

Check kubelet logs:

```bash
sudo journalctl -u kubelet -n 100 --no-pager
```

**Possible causes:**

- EC2 instance failure.
- Network connectivity issue.
- Kubelet service stopped.
- Container runtime failure.
- Node memory or disk pressure.
- Security group or firewall issue.

**⭐ R – Resolution:**

- Restore the worker node.
- Fix kubelet or containerd.
- Check networking and security groups.
- Ensure other worker nodes have sufficient resources.
- Allow Kubernetes to recreate controller-managed pods when appropriate.

Verify:

```bash
kubectl get nodes
kubectl get pods -n solvative -o wide
```

**Important:** Stateful workloads may face volume attachment delays. They do not necessarily restart immediately on another node.

---

## 8. Pod Is Stuck in Pending State

**⭐ S – Situation:**

The deployment is created, but its pod remains in Pending state.

**⭐ T – Task:**

Identify why the scheduler cannot place the pod on an available node or why pod setup cannot proceed.

**⭐ A – Action:**

1. Check pod status:

```bash
kubectl get pods -n solvative -o wide
```

2. Describe the pod:

```bash
kubectl describe pod <pod-name> -n solvative
```

3. Check node availability:

```bash
kubectl get nodes
```

4. Check node resources:

```bash
kubectl describe node <node-name>
kubectl top nodes
```

5. Check taints:

```bash
kubectl describe node <node-name> | grep -i taint
```

6. Check node selectors:

```bash
kubectl get pod <pod-name> -n solvative -o yaml
```

7. Check PVC:

```bash
kubectl get pvc -n solvative
```

**Possible causes:**

- Insufficient CPU or memory.
- Node selector does not match available nodes.
- Node affinity rules cannot be satisfied.
- Node taints prevent scheduling.
- PVC is not bound.
- Pod requests more resources than available.
- ResourceQuota or scheduling constraints.

**⭐ R – Resolution:**

- Increase available node capacity or reduce appropriate resource requests.
- Correct nodeSelector or node affinity.
- Add appropriate tolerations if required.
- Fix PVC and StorageClass configuration.
- Resolve namespace quota restrictions.

Verify:

```bash
kubectl get pods -n solvative -o wide
```

---

## 9. Pod Keeps Restarting – CrashLoopBackOff

**⭐ S – Situation:**

The pod repeatedly restarts, and the restart count keeps increasing.

**⭐ T – Task:**

Find the reason for container termination.

**⭐ A – Action:**

```bash
kubectl get pods -n solvative
```

```bash
kubectl describe pod <pod-name> -n solvative
```

```bash
kubectl logs <pod-name> -n solvative --previous
```

```bash
kubectl get pod <pod-name> -n solvative -o jsonpath='{.status.containerStatuses[*].lastState.terminated.reason}'
```

Check exit code:

```bash
kubectl get pod <pod-name> -n solvative -o jsonpath='{.status.containerStatuses[*].lastState.terminated.exitCode}'
```

**Common container exit codes:**

| Exit code | Meaning |
|---|---|
| 0 | Application exited successfully |
| 1 | General application error |
| 2 | Incorrect command or usage |
| 126 | Command found but not executable |
| 127 | Command not found |
| 137 | SIGKILL; often OOM-related |
| 143 | SIGTERM; graceful termination signal |

**⭐ R – Resolution:**

Identify whether the issue is caused by application failure, OOM, probe failure, or incorrect configuration and fix the root cause.

---

## 10. Pod Showing ImagePullBackOff

**⭐ S – Situation:**

The application pod is unable to download the configured image.

**⭐ T – Task:**

Check image name, tag, registry connectivity, and authentication.

**⭐ A – Action:**

```bash
kubectl get pods -n solvative
kubectl describe pod <pod-name> -n solvative
kubectl get events -n solvative --sort-by='.lastTimestamp'
kubectl get deployment solvative-nodejs -n solvative -o yaml
kubectl get secrets -n solvative
```

**⭐ R – Resolution:**

- Correct the image name and tag.
- Push the missing image to Docker Hub.
- Configure imagePullSecrets for private repositories.
- Fix registry connectivity.

Verify:

```bash
kubectl get pods -n solvative -w
```

---

## 11. Pod Was Running Successfully but Suddenly Restarted

**⭐ S – Situation:**

The application was running successfully, but suddenly the container restarted.

**⭐ T – Task:**

Identify what caused the previously running container to terminate.

**⭐ A – Action:**

```bash
kubectl get pods -n solvative
kubectl describe pod <pod-name> -n solvative
kubectl logs <pod-name> -n solvative --previous
kubectl top pod <pod-name> -n solvative
```

Check the last termination state:

```bash
kubectl get pod <pod-name> -n solvative -o yaml
```

**Possible causes:**

- OOMKilled: Container exceeded memory limit.
- Liveness probe failure: Kubelet restarted the container.
- Application process crashed.
- Node failure or container runtime issue.
- Manual container or pod restart.
- Container exited after completing its process.

**⭐ R – Resolution:**

- Investigate memory consumption.
- Fix application errors.
- Adjust probe settings.
- Fix node-level problems.
- Increase memory limit after approval from the application team if justified.

Verify restart count and pod health.

---

## 12. Can You Change the Memory Size of a Container?

**⭐ S – Situation:**

The application is experiencing OOMKilled because it is consuming more memory than its configured limit.

**⭐ T – Task:**

Determine whether the application genuinely requires additional memory or has a memory leak.

**⭐ A – Action:**

Check current memory:

```bash
kubectl top pod <pod-name> -n solvative
```

Check deployment resources:

```bash
kubectl get deployment solvative-nodejs -n solvative -o yaml
```

Discuss with the application team:
- Current memory consumption.
- Expected memory requirement.
- Whether a memory leak exists.
- Required memory requests and limits.

**⭐ R – Resolution:**

After taking approval, update the deployment:

```bash
kubectl edit deployment solvative-nodejs -n solvative
```

Example:

```yaml
resources:
  requests:
    memory: "512Mi"
  limits:
    memory: "1Gi"
```

Verify:

```bash
kubectl describe pod <pod-name> -n solvative
kubectl top pods -n solvative
```

---

## 13. What Happens If You Delete a Pod?

**⭐ S – Situation:**

A pod is deleted manually, and we need to understand whether Kubernetes will create another pod.

**⭐ T – Task:**

Identify whether the pod is managed by a controller or was created independently.

**⭐ A – Action:**

Check the pod:

```bash
kubectl get pods -n solvative
kubectl describe pod <pod-name> -n solvative
```

Check its owner:

```bash
kubectl get pod <pod-name> -n solvative -o yaml
```

**Case 1: Pod managed by Deployment**

- Deployment manages ReplicaSet.
- ReplicaSet maintains the desired replica count.
- If a pod is deleted, ReplicaSet creates a replacement.

Example:

```bash
kubectl delete pod <pod-name> -n solvative
```

Verify:

```bash
kubectl get pods -n solvative -w
```

**Case 2: Standalone Pod**

- If a standalone pod is deleted, Kubernetes does not automatically recreate it.
- It needs to be created again using its YAML file or another API request.

**Case 3: StatefulSet**

- StatefulSet creates a replacement pod with the same stable identity and ordinal.
- Its persistent volume claim is normally retained.

**⭐ R – Resolution:**

Understand the workload controller before deleting pods.

---

## 14. Application Sometimes Returns HTTP 503 Server Error

**⭐ S – Situation:**

The application works sometimes, but intermittently returns HTTP 503 Service Unavailable.

**⭐ T – Task:**

Identify whether the issue is related to pod readiness, service endpoints, application health, or resource utilization.

**⭐ A – Action:**

1. Check pods:

```bash
kubectl get pods -n solvative -o wide
```

2. Check readiness:

```bash
kubectl describe pod <pod-name> -n solvative
```

3. Check service:

```bash
kubectl get svc -n solvative
```

4. Check endpoints:

```bash
kubectl get endpoints solvative-service -n solvative
```

5. Check EndpointSlices:

```bash
kubectl get endpointslices -n solvative
```

6. Check application logs:

```bash
kubectl logs <pod-name> -n solvative
```

7. Check resource utilization:

```bash
kubectl top pods -n solvative
```

**Possible causes:**

- Readiness probe failure.
- No healthy service endpoints.
- Application is overloaded.
- CPU throttling.
- Backend dependency unavailable.
- Network connectivity issues.
- Ingress or reverse-proxy configuration issues.

**⭐ R – Resolution:**

- Fix readiness probe configuration.
- Ensure healthy pods are available.
- Correct Service selectors.
- Investigate application and backend errors.
- Scale the application if traffic is exceeding capacity.
- Check Ingress and load balancer health.

Verify that service endpoints contain the healthy pod IP addresses.

---

## 15. Pod Is Getting Evicted Even Though CPU Usage Is Low

**⭐ S – Situation:**

A pod is getting evicted even though its CPU utilization is low.

**⭐ T – Task:**

Identify which node resource is under pressure.

**⭐ A – Action:**

Check pod status:

```bash
kubectl get pods -n solvative
```

Describe the pod:

```bash
kubectl describe pod <pod-name> -n solvative
```

Check node conditions:

```bash
kubectl describe node <node-name>
```

Check resources:

```bash
kubectl top nodes
kubectl top pods -n solvative
```

Check events:

```bash
kubectl get events -A --sort-by='.lastTimestamp'
```

**Possible causes:**

- MemoryPressure.
- DiskPressure.
- PIDPressure.
- Ephemeral storage consumption.
- Node filesystem running out of space.

**Important clarification:**

Node affinity, pod affinity, and taints are scheduling constraints. They are not normally direct eviction causes. They may affect where replacement pods can be scheduled.

**⭐ R – Resolution:**

- Free disk space.
- Investigate memory consumption.
- Configure ephemeral-storage requests and limits.
- Increase node capacity if required.
- Fix node-level resource pressure.
- Review pod scheduling constraints.

Verify:

```bash
kubectl get nodes
kubectl get pods -n solvative -o wide
```

---

## 16. Application Updated from V1 to V2 but Some Pods Are Still Running V1

**⭐ S – Situation:**

We updated the application from V1 to V2, but some pods are running V2 while others are still running V1.

**⭐ T – Task:**

Investigate whether the rolling update is progressing or is stuck.

**⭐ A – Action:**

Check deployment:

```bash
kubectl get deployment solvative-nodejs -n solvative
```

Check ReplicaSets:

```bash
kubectl get rs -n solvative
```

Check pods and images:

```bash
kubectl get pods -n solvative -o wide
```

```bash
kubectl describe deployment solvative-nodejs -n solvative
```

Check rollout status:

```bash
kubectl rollout status deployment/solvative-nodejs -n solvative
```

Check rollout history:

```bash
kubectl rollout history deployment/solvative-nodejs -n solvative
```

**Possible causes:**

- Rolling update is still progressing.
- New pods are failing readiness checks.
- New pods cannot pull the V2 image.
- Insufficient cluster resources.
- maxSurge and maxUnavailable configuration.
- Deployment progress deadline exceeded.

**⭐ R – Resolution:**

If V2 is healthy, troubleshoot why old replicas have not been replaced.

If V2 is causing application failures, roll back to the stable version:

```bash
kubectl rollout undo deployment/solvative-nodejs -n solvative
```

Verify:

```bash
kubectl rollout status deployment/solvative-nodejs -n solvative
kubectl get pods -n solvative
```

**Interview point:** Do not roll back automatically just because old and new versions temporarily coexist during a rolling update.

---

## 17. Even After Increasing Memory Limit, Application Is Still Getting OOMKilled

**⭐ S – Situation:**

We increased the container memory limit, but the application is still getting OOMKilled.

**⭐ T – Task:**

Investigate why memory consumption continues to exceed the newly configured limit.

**⭐ A – Action:**

1. Check termination reason:

```bash
kubectl describe pod <pod-name> -n solvative
```

2. Check memory usage:

```bash
kubectl top pod <pod-name> -n solvative
```

3. Check memory configuration:

```bash
kubectl get deployment solvative-nodejs -n solvative -o yaml
```

4. Check node memory:

```bash
kubectl describe node <node-name>
```

5. Check previous logs:

```bash
kubectl logs <pod-name> -n solvative --previous
```

**Possible causes:**

- Application memory leak.
- Memory usage grows continuously.
- Increased traffic.
- Memory limit was not actually updated on the running pod.
- Java heap or application runtime memory configuration is incorrect.
- Native memory consumption.
- Node memory pressure or other resource constraints.

**⭐ R – Resolution:**

- Check whether the new pod has received the updated memory limit.
- Perform application memory profiling.
- Investigate memory leaks.
- Optimize application code.
- Review runtime memory configuration.
- Coordinate with the application team before making further resource changes.

---

## 18. Deployment YAML Specifies 3 Replicas but Only 2 Pods Are Available

**⭐ S – Situation:**

Deployment YAML specifies three replicas, but only two pods are available.

**⭐ T – Task:**

Identify why Kubernetes cannot maintain three available replicas.

**⭐ A – Action:**

Check deployment:

```bash
kubectl get deployment solvative-nodejs -n solvative
```

Check ReplicaSet:

```bash
kubectl get rs -n solvative
```

Check pods:

```bash
kubectl get pods -n solvative -o wide
```

Describe deployment:

```bash
kubectl describe deployment solvative-nodejs -n solvative
```

Check pending pods:

```bash
kubectl describe pod <pod-name> -n solvative
```

Check resources:

```bash
kubectl top nodes
```

**Possible causes:**

- Insufficient CPU or memory.
- One pod is in Pending state.
- ImagePullBackOff.
- CrashLoopBackOff.
- Readiness probe failure.
- Node selector or taint mismatch.
- PVC binding issue.
- ResourceQuota restrictions.

**⭐ R – Resolution:**

Identify the third pod's actual status and resolve its specific issue.

Verify:

```bash
kubectl get deployment solvative-nodejs -n solvative
kubectl get pods -n solvative
```

Expected:

```text
READY   3/3
```

---

## 19. Updated Image from V1 to V2 but Old Version Is Still Running

**⭐ S – Situation:**

We updated the deployment image from V1 to V2, but the application is still serving the old version.

**⭐ T – Task:**

Check whether the deployment image was updated and whether the rollout completed.

**⭐ A – Action:**

Check image:

```bash
kubectl get deployment solvative-nodejs -n solvative -o wide
```

Check pods:

```bash
kubectl get pods -n solvative -o wide
```

Check rollout:

```bash
kubectl rollout status deployment/solvative-nodejs -n solvative
```

Check ReplicaSets:

```bash
kubectl get rs -n solvative
```

**Possible causes:**

- Deployment image was not updated.
- Wrong container name was used in set image.
- Image tag was not changed.
- Same mutable image tag was reused.
- imagePullPolicy is set to IfNotPresent and the node has a cached image.
- Rollout is incomplete.
- Application is serving cached or old content.

**⭐ R – Resolution:**

Use a unique version tag:

```bash
kubectl set image deployment/solvative-nodejs \
  solvative-nodejs=naikpratiksha06/solvative-nodejs:v2 \
  -n solvative
```

Check:

```bash
kubectl rollout status deployment/solvative-nodejs -n solvative
kubectl get pods -n solvative -o jsonpath='{.items[*].spec.containers[*].image}'
```

Verify the application version through its health or version endpoint.

---

## 20. V2 Has a Bug. How Will You Roll Back?

**⭐ S – Situation:**

We deployed V2, but the application is failing intermittently due to a bug.

**⭐ T – Task:**

Restore the application to the last stable version as quickly as possible.

**⭐ A – Action:**

Check rollout history:

```bash
kubectl rollout history deployment/solvative-nodejs -n solvative
```

Check current deployment:

```bash
kubectl describe deployment solvative-nodejs -n solvative
```

Rollback:

```bash
kubectl rollout undo deployment/solvative-nodejs -n solvative
```

Rollback to a particular revision:

```bash
kubectl rollout undo deployment/solvative-nodejs --to-revision=2 -n solvative
```

Monitor rollout:

```bash
kubectl rollout status deployment/solvative-nodejs -n solvative
```

**⭐ R – Resolution:**

Confirm that the stable version is deployed and all replicas are Ready.

```bash
kubectl get pods -n solvative
kubectl get deployment solvative-nodejs -n solvative
```

Check application health and logs.

---

## 21. All Pods Are Running but Users Cannot Access the Application

**⭐ S – Situation:**

All application pods show Running, but users are unable to access the application.

**⭐ T – Task:**

Investigate the complete request path from the user to the application.

**⭐ A – Action:**

1. Check pod status:

```bash
kubectl get pods -n solvative -o wide
```

2. Check readiness:

```bash
kubectl describe pod <pod-name> -n solvative
```

3. Check service:

```bash
kubectl get svc -n solvative
```

4. Check service endpoints:

```bash
kubectl get endpoints -n solvative
```

5. Check service selectors:

```bash
kubectl describe svc solvative-service -n solvative
```

6. Test application from inside the cluster:

```bash
kubectl run test-pod -n solvative --rm -it \
  --image=curlimages/curl -- sh
```

Inside the temporary pod:

```bash
curl http://solvative-service:3000/
```

7. Check Ingress:

```bash
kubectl get ingress -n solvative
kubectl describe ingress -n solvative
```

8. Check network policies:

```bash
kubectl get networkpolicy -n solvative
```

**Possible causes:**

- Service selector mismatch.
- No service endpoints.
- Incorrect service port or targetPort.
- Application listening on localhost instead of 0.0.0.0.
- NodePort or LoadBalancer configuration issue.
- Ingress misconfiguration.
- Security group or firewall restrictions.
- NetworkPolicy blocking traffic.
- Application readiness issue.

**⭐ R – Resolution:**

Troubleshoot the request path:

User → Load Balancer/Ingress → Service → Endpoints → Pod → Container Port.

Correct the faulty configuration and test access from inside and outside the cluster.

---

## 22. Worker Node Suddenly Loses Connection with Control Plane

**⭐ S – Situation:**

A worker node suddenly loses communication with the Kubernetes control plane and becomes NotReady.

**⭐ T – Task:**

Identify why the kubelet cannot communicate with the API server.

**⭐ A – Action:**

Check nodes:

```bash
kubectl get nodes -o wide
```

Describe worker:

```bash
kubectl describe node <worker-name>
```

On the worker:

```bash
sudo systemctl status kubelet
sudo systemctl status containerd
```

Check kubelet logs:

```bash
sudo journalctl -u kubelet -n 100 --no-pager
```

Check API server connectivity:

```bash
curl -k https://<master-private-ip>:6443/healthz
```

Check network connectivity:

```bash
ping <master-private-ip>
```

Check port connectivity if netcat is installed:

```bash
nc -zv <master-private-ip> 6443
```

**Possible causes:**

- Worker EC2 instance network issue.
- Security group blocking TCP 6443.
- Kubelet service stopped.
- Container runtime failure.
- Incorrect API server endpoint.
- Certificate expiration or authentication issues.
- DNS or routing problem.

**⭐ R – Resolution:**

- Fix security group and network connectivity.
- Restart kubelet if it has stopped:

```bash
sudo systemctl restart kubelet
```

- Restore containerd if necessary.
- Check certificate validity and kubelet configuration.
- Verify that the worker reconnects.

```bash
kubectl get nodes -w
```

---

## 23. Readiness Probe Failure – How Will You Troubleshoot?

**⭐ S – Situation:**

The application pod is Running, but its readiness probe is failing. The pod is not receiving traffic through the Service.

**⭐ T – Task:**

Identify why Kubernetes cannot confirm that the application is ready to receive requests.

**⭐ A – Action:**

Check pod:

```bash
kubectl get pods -n solvative
```

Describe pod:

```bash
kubectl describe pod <pod-name> -n solvative
```

Check logs:

```bash
kubectl logs <pod-name> -n solvative
```

Check endpoints:

```bash
kubectl get endpoints solvative-service -n solvative
```

Check probe configuration:

```bash
kubectl get deployment solvative-nodejs -n solvative -o yaml
```

**Common causes:**

- Incorrect health check path.
- Wrong container port.
- Application is still starting.
- Health endpoint returns HTTP 500.
- Application is overloaded.
- External dependency required by the health check is unavailable.
- Probe timeout is too short.

**⭐ R – Resolution:**

Correct the probe path, port, timing, and failure threshold based on application startup and health behaviour.

Example:

```yaml
readinessProbe:
  httpGet:
    path: /health
    port: 3000
  initialDelaySeconds: 10
  periodSeconds: 5
  timeoutSeconds: 2
  failureThreshold: 3
```

Verify:

```bash
kubectl get pods -n solvative
kubectl get endpoints solvative-service -n solvative
```

---

## 24. Multi-Container Pod Patterns – Init Container and Sidecar

**⭐ S – Situation:**

An application requires multiple containers to work together inside the same pod.

**⭐ T – Task:**

Choose the appropriate container pattern based on the application requirement.

**⭐ A – Action:**

**1. Init Container**

- Runs before application containers start.
- Performs initialization tasks.
- Must complete successfully before normal application containers start.

Examples:
- Database readiness checks.
- Downloading configuration.
- Preparing directories.

**2. Sidecar Container**

- Runs alongside the main application container.
- Provides supporting functionality.

Examples:
- Log collection.
- Monitoring.
- Service proxy.

**3. Ambassador Container**

- Acts as a proxy for communication with external services.
- Main application communicates through the ambassador.

**4. Adapter Container**

- Transforms application output into a standardized format.
- Useful for log and metrics transformation.

**⭐ R – Resolution:**

Choose the pattern based on the requirement.

- Initialization → Init Container.
- Supporting functionality → Sidecar.
- External communication proxy → Ambassador.
- Data or output transformation → Adapter.

Check:

```bash
kubectl get pods -n solvative
kubectl describe pod <pod-name> -n solvative
kubectl logs <pod-name> -n solvative -c <container-name>
```

---

## 25. Kubernetes Restart Policies and Container Exit Codes

**⭐ S – Situation:**

A container exits after execution, and we need to understand whether Kubernetes will restart it.

**⭐ T – Task:**

Identify the exit code and restart policy.

**⭐ A – Action:**

Check pod:

```bash
kubectl get pods -n solvative
```

Describe pod:

```bash
kubectl describe pod <pod-name> -n solvative
```

Check restart policy:

```bash
kubectl get pod <pod-name> -n solvative -o jsonpath='{.spec.restartPolicy}'
```

**Restart policies:**

| Policy | Exit code 0 | Non-zero exit code |
|---|---|---|
| Always | Restart | Restart |
| OnFailure | No restart | Restart |
| Never | No restart | No restart |

**Important:**

- Deployment and ReplicaSet-managed pods normally use `Always`.
- Job pods normally use `OnFailure` or `Never`.
- A Job retries failed work according to its retry configuration.
- A successful exit code 0 does not necessarily mean the entire application is healthy.

**⭐ R – Resolution:**

Select the restart policy based on the workload.

- Long-running applications → Deployment with Always.
- Batch processing → Job.
- One-time execution → Job with appropriate completion settings.

---

## 26. Difference Between Pod, Job and Deployment

**⭐ S – Situation:**

We need to decide which Kubernetes workload resource is appropriate for an application.

**⭐ T – Task:**

Understand the purpose and responsibilities of Pod, Job and Deployment.

**⭐ A – Action:**

| Feature | Pod | Job | Deployment |
|---|---|---|---|
| Purpose | Runs containers | Runs tasks to completion | Manages long-running applications |
| Main responsibility | Container execution | Successful task completion | Desired replica management |
| Restart behaviour | Based on restartPolicy | Based on Job configuration | Maintains pods through ReplicaSet |
| Replicas | One pod object | Parallelism can create multiple pods | Supports multiple replicas |
| Self-healing | No replacement controller | Creates replacement attempts for failed work | Recreates failed/deleted pods |
| Use case | Simple testing | Database migration, batch tasks | Web application, API |
| Scaling | Not directly | Parallelism/completions | Manual or HPA |
| Rolling update | No | No | Yes |

**Additional Kubernetes resources:**

- ReplicaSet: Maintains the required number of pod replicas.
- StatefulSet: Manages stateful applications with stable identity and storage.
- DaemonSet: Runs a pod on every eligible node.
- CronJob: Runs Jobs on a scheduled basis.
- Service: Provides stable networking to pods.
- ConfigMap: Stores non-sensitive configuration.
- Secret: Stores sensitive configuration.
- PersistentVolume: Represents storage resources.
- PersistentVolumeClaim: Requests storage.
- Ingress: Manages HTTP/HTTPS routing into the cluster.

**⭐ R – Resolution:**

For a continuously running application, use Deployment. For finite tasks, use Job. For scheduled tasks, use CronJob.

---

## 27. Pod Keeps Restarting Even Though Application Is Running

**⭐ S – Situation:**

The application appears to be running, but the pod restart count keeps increasing.

**⭐ T – Task:**

Identify why Kubernetes is restarting the container even though the application process appears healthy.

**⭐ A – Action:**

```bash
kubectl get pods -n solvative
kubectl describe pod <pod-name> -n solvative
kubectl logs <pod-name> -n solvative --previous
kubectl logs <pod-name> -n solvative
```

Check probe configuration:

```bash
kubectl get deployment solvative-nodejs -n solvative -o yaml
```

**Possible causes:**

- Liveness probe failure.
- Application startup takes longer than expected.
- Memory limit exceeded.
- Application process exits.
- Incorrect health check path.
- Incorrect probe port.
- Container process receives SIGTERM or SIGKILL.

**⭐ R – Resolution:**

- Correct the liveness probe.
- Add a startup probe if startup is slow.
- Investigate OOMKilled.
- Fix application errors.
- Verify that the application process remains active.

---

## 28. Application Takes 90 Seconds to Start and Gets Killed During Startup

**⭐ S – Situation:**

The application takes approximately 90 seconds to initialize. During startup, Kubernetes restarts the container because its liveness probe fails.

**⭐ T – Task:**

Allow sufficient startup time without unnecessarily delaying failure detection after the application becomes unhealthy.

**⭐ A – Action:**

Check the pod:

```bash
kubectl describe pod <pod-name> -n solvative
```

Check logs:

```bash
kubectl logs <pod-name> -n solvative
```

Check probe configuration:

```bash
kubectl get deployment solvative-nodejs -n solvative -o yaml
```

**⭐ R – Resolution:**

Configure a startup probe.

Example:

```yaml
startupProbe:
  httpGet:
    path: /health
    port: 3000
  periodSeconds: 10
  failureThreshold: 15

livenessProbe:
  httpGet:
    path: /health
    port: 3000
  periodSeconds: 10
  failureThreshold: 3

readinessProbe:
  httpGet:
    path: /health
    port: 3000
  periodSeconds: 5
  failureThreshold: 3
```

**Explanation:**

- Startup probe: Gives the application time to start.
- failureThreshold: Number of consecutive failures allowed.
- periodSeconds: Time interval between probe checks.
- Once startup succeeds, liveness and readiness probes become active.

In this example, the startup probe allows up to approximately 150 seconds for successful startup.

---

## 29. PVC Is Stuck in Pending State

**⭐ S – Situation:**

The PersistentVolumeClaim is created, but its status remains Pending.

**⭐ T – Task:**

Identify why Kubernetes cannot provision or bind the requested storage.

**⭐ A – Action:**

Check PVC:

```bash
kubectl get pvc -n solvative
```

Describe PVC:

```bash
kubectl describe pvc <pvc-name> -n solvative
```

Check PV:

```bash
kubectl get pv
```

Check StorageClass:

```bash
kubectl get storageclass
```

Describe StorageClass:

```bash
kubectl describe storageclass <storage-class-name>
```

Check events:

```bash
kubectl get events -n solvative --sort-by='.lastTimestamp'
```

**Possible causes:**

- No matching PersistentVolume.
- StorageClass does not exist.
- Incorrect access mode.
- Requested storage size exceeds available PV capacity.
- Dynamic provisioner is unavailable.
- AWS EBS CSI driver is not installed or not functioning.
- IAM permissions are missing.
- EBS volume and node availability zones do not match.

**⭐ R – Resolution:**

- Correct StorageClass configuration.
- Ensure a suitable PV exists for static provisioning.
- Install and configure the required CSI driver for dynamic provisioning.
- Fix IAM permissions.
- Check availability zone compatibility.
- Verify storage capacity and access modes.

Verify:

```bash
kubectl get pvc -n solvative
kubectl get pv
```

Expected PVC status:

```text
STATUS: Bound
```

---

## 30. Node Crashes and Stateful Pod Is Rescheduled, but the New Pod Is Stuck in ContainerCreating

**⭐ S – Situation:**

A worker node crashes. A StatefulSet pod needs to run on another healthy worker, but the new pod remains in ContainerCreating.

**⭐ T – Task:**

Investigate whether the persistent volume is still attached to the failed worker node.

**⭐ A – Action:**

Check pod:

```bash
kubectl get pods -n solvative -o wide
```

Describe pod:

```bash
kubectl describe pod <pod-name> -n solvative
```

Check PVC:

```bash
kubectl get pvc -n solvative
```

Check PV:

```bash
kubectl get pv
```

Check VolumeAttachment:

```bash
kubectl get volumeattachments
```

Describe the attachment:

```bash
kubectl describe volumeattachment <volumeattachment-name>
```

Check node status:

```bash
kubectl get nodes
```

**Possible causes:**

- Old worker node is still considered to have the volume attached.
- EBS volume detach operation is delayed.
- CSI controller or node plugin issue.
- Volume attachment conflict.
- Availability zone mismatch.
- Storage or filesystem mount problem.

**⭐ R – Resolution:**

- Verify the failed worker node's actual state.
- Check whether the EBS volume is still attached.
- Allow Kubernetes and the CSI driver to complete safe detach and reattach operations.
- Investigate VolumeAttachment events.
- If necessary, follow the storage recovery procedure before any manual AWS detach operation.

**Important:** Never force-detach an EBS volume without confirming the old node is no longer using it. This can cause filesystem corruption or data loss.

Verify:

```bash
kubectl get pods -n solvative -o wide
kubectl get volumeattachments
```

---

## 31. PVC Is Bound but Pod Is Unable to Start

**⭐ S – Situation:**

PVC status is Bound, but the application pod is not starting successfully.

**⭐ T – Task:**

Identify whether the problem is related to volume attachment, mounting, permissions, or scheduling.

**⭐ A – Action:**

Check PVC:

```bash
kubectl get pvc -n solvative
```

Check PV:

```bash
kubectl get pv
```

Check pod:

```bash
kubectl get pods -n solvative -o wide
```

Describe pod:

```bash
kubectl describe pod <pod-name> -n solvative
```

Check volume attachment:

```bash
kubectl get volumeattachments
```

Check storage configuration:

```bash
kubectl get pod <pod-name> -n solvative -o yaml
```

**Possible causes:**

- Volume is not attached to the node.
- Volume mount failure.
- Incorrect mountPath.
- File permission issue.
- Access mode conflict.
- Volume already mounted by another workload.
- EBS volume availability zone mismatch.
- CSI driver problem.

**⭐ R – Resolution:**

- Check VolumeAttachment.
- Fix CSI driver issues.
- Correct volumeMount and mountPath.
- Fix filesystem permissions.
- Verify access modes.
- Ensure storage and node availability zone compatibility.

Verify:

```bash
kubectl describe pod <pod-name> -n solvative
kubectl get pvc -n solvative
```

---

## 32. PVC Is Deleted While It Is Still Mounted to a Running Pod

**⭐ S – Situation:**

A PVC is deleted while an application pod is still using the volume.

**⭐ T – Task:**

Understand what happens to the pod, PVC, PV and underlying storage.

**⭐ A – Action:**

Check PVC:

```bash
kubectl get pvc -n solvative
```

Check pods:

```bash
kubectl get pods -n solvative -o wide
```

Check PV:

```bash
kubectl get pv
```

Check volume attachments:

```bash
kubectl get volumeattachments
```

**What happens?**

- Kubernetes normally protects a PVC that is actively used by a pod through the PVC protection finalizer.
- The PVC can show Terminating while the pod is still using it.
- Once the pod stops using the PVC, Kubernetes can complete PVC deletion.
- The fate of the underlying PV and storage depends on the PV reclaim policy.

**Reclaim policies:**

| Policy | What happens after PVC deletion |
|---|---|
| Retain | PV and underlying storage are retained for manual recovery |
| Delete | PV and underlying storage are deleted by the provisioner, when supported |

**⭐ R – Resolution:**

- First verify which pod is using the PVC.
- Stop or safely migrate the application workload.
- Back up important data.
- Delete the PVC only when appropriate.
- Check the PV reclaim policy before deletion.
- Verify whether the underlying storage is retained or deleted.

Commands:

```bash
kubectl describe pvc <pvc-name> -n solvative
kubectl describe pv <pv-name>
kubectl get pv
```

**Important interview point:** Deleting a PVC does not immediately mean the running pod loses its mounted data. PVC protection helps prevent deletion while it is actively in use.
