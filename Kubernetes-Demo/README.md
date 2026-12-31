# Kubernetes Demo
# Complete DevOps Training Lab Manual
## Deploying a Three-Tier Python Application with Docker, Kubernetes and Jenkins

**Audience:** Freshers and students new to DevOps  
**Environment:** Windows 10/11, PowerShell, Visual Studio Code and Docker Desktop  
**Application:** Existing Task Manager application  
**Application components:** HTML/jQuery user interface, Python Flask REST API and MySQL 8.4  
**Training style:** Learn one concept, perform one lab, verify the result, then continue.

---

# 1. Training Goal

In the earlier Docker exercises, we created a working three-tier application using Docker Compose. We will continue with that same application. We will not create a new application.

The project has three containers:

1. **User interface:** HTML, CSS and jQuery served by Nginx.
2. **Backend:** Python Flask REST API served by Gunicorn.
3. **Database:** MySQL 8.4.

Docker Compose starts these containers and connects them through a Docker network. In this manual, Kubernetes will take responsibility for running and managing the containers. Jenkins will automate testing, building, publishing and deployment.

By the end, a student should be able to make a small code change, push it to GitHub, watch Jenkins build new Docker images, and see Kubernetes update the running application.

## 1.1 Final learning outcomes

Students will learn to:

- Explain the difference between Docker, Docker Compose and Kubernetes.
- Create a local Kubernetes cluster using kind.
- Understand Nodes, Pods, Deployments and Services.
- Deploy existing Docker images to Kubernetes.
- Configure application settings using ConfigMaps.
- protect passwords using Kubernetes Secrets.
- Keep database files outside the lifetime of a Pod using Persistent Volumes.
- Use readiness, liveness and startup probes.
- Scale application Pods and perform rolling updates.
- Use GitHub as the source-code repository.
- Use Jenkins Pipeline as code.
- Build and push versioned images to Docker Hub.
- Deploy the new image to Kubernetes and verify the rollout.

## 1.2 Final architecture

```text
Developer
   |
   | git push
   v
GitHub repository
   |
   | webhook or Jenkins polling
   v
Jenkins Pipeline
   |
   +---- Run tests
   |
   +---- Build UI image
   |
   +---- Build API image
   |
   +---- Push images to Docker Hub
   |
   +---- Update Kubernetes Deployments
                 |
                 v
          Kubernetes cluster
                 |
        +--------+--------+
        |                 |
        v                 v
    UI Service         API Service
        |                 |
        v                 v
     UI Pods           API Pods
                          |
                          v
                     MySQL Service
                          |
                          v
                      MySQL Pod
                          |
                          v
                   Persistent Volume
```

The database is not exposed to the public internet. The browser talks to the UI, the UI talks to the API, and the API talks to MySQL.

---

# 2. Understand the Important Concepts

## 2.1 What is container orchestration?

Imagine a school with many classrooms. Someone must make sure that the required classrooms are open, students are assigned, and another classroom is opened when more students arrive. If a classroom becomes unusable, the school must arrange a replacement.

Kubernetes performs a similar job for application containers. It starts containers, replaces failed ones, maintains the required number of copies, and helps update applications safely. This activity is called **container orchestration**.

## 2.2 Kubernetes vocabulary

| Term | Simple explanation | Our example |
|---|---|---|
| Cluster | A working Kubernetes environment | Our local training environment |
| Node | A machine that runs application workloads | A kind node container |
| Pod | The smallest unit Kubernetes schedules | A UI, API or MySQL Pod |
| Deployment | Maintains the required number of Pods | API Deployment with two replicas |
| Service | A stable network address for a group of Pods | `api-service` |
| ConfigMap | Stores non-secret settings | Database host name |
| Secret | Stores sensitive settings | Database password |
| Persistent Volume | Storage that exists separately from a Pod | MySQL data directory |
| Persistent Volume Claim | A request for storage | MySQL storage request |
| Namespace | A logical area inside a cluster | `taskmanager` |
| Probe | A health check for an application | API health endpoint |

### Remember this analogy

- A **Pod** is like a classroom.
- A **container** is the application running inside that classroom.
- A **Deployment** is the administrator ensuring that the required number of classrooms exists.
- A **Service** is the reception desk that directs visitors to an available classroom.

## 2.3 Docker versus Kubernetes

| Docker | Kubernetes |
|---|---|
| Builds and runs containers | Manages container workloads |
| Docker Compose can start multiple containers | Deployments and Services manage application components |
| A container can be started manually | Kubernetes maintains the declared desired state |
| Compose service names provide local networking | Kubernetes Services provide stable networking |
| Scaling is generally managed through Compose commands | Deployments can scale Pods |
| Does not by itself provide the full Kubernetes orchestration model | Provides orchestration, recovery and rollout features |

Docker is still required in this lab. Kubernetes does not replace the need to build Docker images.

---

# 3. Check the Existing Project

## 3.1 Expected project structure

Open the existing `3-Tier-App` folder in Visual Studio Code.

The project should look similar to this:

```text
3-Tier-App/
|
+-- compose.yaml
+-- .env
|
+-- api/
|   +-- Dockerfile
|   +-- app.py
|   +-- requirements.txt
|
+-- ui/
|   +-- Dockerfile
|   +-- nginx.conf
|   +-- index.html
|   +-- styles.css
|   +-- app.js
|
+-- db/
|   +-- init/
|       +-- 01-schema.sql
|
+-- k8s/                 (we will create this)
|
+-- Jenkinsfile          (we will create this)
```

The database schema file is used when MySQL initializes a new, empty data directory. If the MySQL volume already contains data, MySQL does not automatically rerun initialization scripts. Do not delete the existing Docker volume unless you intentionally want to remove the local database data.

## 3.2 Confirm Docker Compose works

Open PowerShell in the project root.

```powershell
cd "$HOME\OneDrive\Documents\My Projects\Docker\3-Tier-App"
docker compose ps
```

If the containers are not running:

```powershell
docker compose up --build -d
```

Check the logs:

```powershell
docker compose logs --tail=50
```

Test the application using the URL configured in the existing Compose file. In the earlier exercise, the user interface was exposed on port `8080`.

Open:

```text
http://localhost:8080
```

Confirm that the application loads and that its create, read, update and delete operations work.

**Checkpoint:** Do not continue until the application works in Docker Compose.

## 3.3 Important difference between Compose and Kubernetes

The Compose network is not shared with Kubernetes. Kubernetes Pods cannot automatically use Docker Compose service names.

For example, a Compose environment may use:

```text
DB_HOST=mysql
```

In Kubernetes, we will use the Kubernetes Service name:

```text
DB_HOST=mysql-service
```

The Kubernetes Service provides a stable name even if the MySQL Pod is replaced.

---

# 4. Install the Required Tools

We will use **kind**, which creates a local Kubernetes cluster using Docker containers. This is suitable for learning and testing. It is not a replacement for a production Kubernetes environment.

## 4.1 Prerequisites

Install or verify the following:

| Tool | Purpose |
|---|---|
| Docker Desktop | Runs Docker containers and kind nodes |
| Windows PowerShell | Runs commands |
| Visual Studio Code | Edits files |
| Git | Tracks source-code changes |
| kubectl | Communicates with Kubernetes |
| kind | Creates a local Kubernetes cluster |
| GitHub account | Stores source code |
| Docker Hub account | Stores built images |
| Jenkins | Automates the delivery process |

Use Linux containers in Docker Desktop. Ensure Docker Desktop is running before continuing. For kind, allocate approximately 8 gigabytes of memory to Docker Desktop if your computer has sufficient memory.

Useful official installation references:

- Docker Desktop: https://docs.docker.com/desktop/setup/install/windows-install/
- kubectl: https://kubernetes.io/docs/tasks/tools/
- kind: https://kind.sigs.k8s.io/docs/user/quick-start/
- Git: https://git-scm.com/downloads

## 4.2 Verify Docker

```powershell
docker --version
docker info
```

If `docker info` cannot connect to the Docker engine, open Docker Desktop and wait until it reports that the engine is running.

## 4.3 Install kubectl

Use the official Kubernetes installation instructions for Windows. One installation method using winget is:

```powershell
winget install -e --id Kubernetes.kubectl
```

Close and reopen PowerShell, then run:

```powershell
kubectl version --client
```

If winget cannot find the package, use the official Kubernetes installation page linked above.

## 4.4 Install kind

If Chocolatey is installed:

```powershell
choco install kind -y
```

Alternatively, download the Windows executable from the official kind release instructions and place `kind.exe` in a folder included in the Windows `PATH`.

Verify:

```powershell
kind version
```

## 4.5 Verify Git

```powershell
git --version
```

**Checkpoint:** Docker, kubectl, kind and Git should all return version information.

---

# 5. Create the Kubernetes Cluster

## 5.1 What is a Kubernetes cluster?

A Kubernetes cluster is the environment in which Kubernetes manages applications. A cluster contains a control plane and one or more worker nodes.

For this training exercise, kind creates Kubernetes nodes as Docker containers. This means we can learn Kubernetes without renting a cloud server.

## 5.2 Create a cluster configuration file

In the project root, create a folder:

```powershell
New-Item -ItemType Directory -Force -Path .\k8s
```

Create `k8s/kind-config.yaml`:

```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4

nodes:
  - role: control-plane
    extraPortMappings:
      - containerPort: 30080
        hostPort: 8080
        protocol: TCP
```

This maps port `8080` on the Windows host to port `30080` on the kind node. We will later expose the user interface through a Kubernetes NodePort Service.

## 5.3 Create the cluster

```powershell
kind create cluster --name taskmanager --config .\k8s\kind-config.yaml
```

Wait for the command to finish.

## 5.4 Verify the cluster

```powershell
kubectl cluster-info --context kind-taskmanager
kubectl get nodes
```

Expected result: one node with a status of `Ready`.

Example:

```text
NAME                        STATUS   ROLES           AGE   VERSION
taskmanager-control-plane   Ready    control-plane   1m    v1.x.x
```

The exact Kubernetes version may differ.

## 5.5 Understand the cluster

```powershell
kubectl get nodes -o wide
kubectl get pods -A
```

The `-A` option means all namespaces. Kubernetes runs its own system Pods. These are not part of our Task Manager application.

**Checkpoint:** The kind cluster exists and its node is Ready.

---

# 6. Create a Namespace

A namespace is like a separate room in a large building. It helps us group related resources.

We will keep all Task Manager resources inside a namespace named `taskmanager`.

Create `k8s/namespace.yaml`:

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: taskmanager
```

Apply it:

```powershell
kubectl apply -f .\k8s\namespace.yaml
```

Verify:

```powershell
kubectl get namespaces
```

Set the namespace as the default for the current kubectl context:

```powershell
kubectl config set-context --current --namespace=taskmanager
```

From this point, most commands will operate inside the `taskmanager` namespace unless a namespace is explicitly supplied.

---

# 7. Make the Application Ready for Kubernetes

## 7.1 Understand container images

A Docker image is a packaged copy of an application. A container is a running instance of that image.

Kubernetes normally pulls images from a container registry such as Docker Hub. We will therefore build and publish our UI and API images.

MySQL will use the official MySQL image.

## 7.2 Review the API Dockerfile

The existing API Dockerfile should install the Python requirements and start the Flask application using Gunicorn.

A representative Dockerfile is:

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
```

Keep the existing working Dockerfile if it already performs these operations. The `app:app` value assumes that the Python file is `app.py` and the Flask application object is named `app`. Adjust it if your application uses a different name.

## 7.3 Review the UI Dockerfile

The existing UI image should serve the static website through Nginx.

A representative Dockerfile is:

```dockerfile
FROM nginx:alpine

COPY . /usr/share/nginx/html

EXPOSE 80
```

The UI image listens on port `80` inside the container. Kubernetes will expose it through a Service.

## 7.4 Configure API-to-database communication

The Flask application must read database settings from environment variables. It must not assume that MySQL is available at `localhost`.

The important settings are:

```text
DB_HOST
DB_PORT
DB_NAME
DB_USER
DB_PASSWORD
```

For Kubernetes, we will supply these values using a ConfigMap and a Secret.

Example Python configuration:

```python
import os

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "database": os.getenv("DB_NAME", "taskmanager"),
    "user": os.getenv("DB_USER", "appuser"),
    "password": os.getenv("DB_PASSWORD", "")
}
```

Adapt the names to the configuration already used by your Flask application. Do not replace a working database connection implementation without checking its existing structure.

## 7.5 Provide a health endpoint

Kubernetes needs a way to check whether the API is responding.

Add a simple endpoint to the Flask application, using the same Flask application object:

```python
@app.get("/health")
def health():
    return {"status": "healthy"}, 200
```

If the API already has a health endpoint, reuse it. The path used in the Kubernetes probe must match the real endpoint.

A health endpoint should confirm that the application process is responding. A separate readiness endpoint can also check whether essential dependencies, such as the database, are available.

---

# 8. Build and Publish Docker Images

## 8.1 Why do we need Docker Hub?

Imagine a student builds a Docker image on one laptop. Kubernetes running on another machine cannot automatically see that local image.

A container registry solves this problem. It stores images so that Kubernetes can download them.

We will use Docker Hub for this exercise.

Create a Docker Hub account if you do not already have one:

https://hub.docker.com/

Create two repositories:

```text
YOUR_DOCKERHUB_USERNAME/taskmanager-ui
YOUR_DOCKERHUB_USERNAME/taskmanager-api
```

Use your own Docker Hub username in every command below.

## 8.2 Log in to Docker Hub

```powershell
docker login
```

Enter your Docker Hub credentials when prompted. For automated systems, use a Docker Hub access token rather than your account password.

## 8.3 Build the API image

Run this command from the project root:

```powershell
docker build -t YOUR_DOCKERHUB_USERNAME/taskmanager-api:v1 .\api
```

## 8.4 Build the UI image

```powershell
docker build -t YOUR_DOCKERHUB_USERNAME/taskmanager-ui:v1 .\ui
```

## 8.5 Check the images

```powershell
docker images
```

You should see both images.

## 8.6 Push the images

```powershell
docker push YOUR_DOCKERHUB_USERNAME/taskmanager-api:v1
docker push YOUR_DOCKERHUB_USERNAME/taskmanager-ui:v1
```

Replace the sample username with the actual account name.

**Checkpoint:** Open Docker Hub in a browser and confirm that both repositories contain the `v1` image tag.

---

# 9. Create Kubernetes Configuration Files

Create the following folder structure:

```text
k8s/
|
+-- kind-config.yaml
+-- namespace.yaml
+-- configmap.yaml
+-- secret.yaml
+-- mysql-pv.yaml
+-- mysql.yaml
+-- api.yaml
+-- ui.yaml
```

We will create each file one at a time.

## 9.1 Create a ConfigMap

A ConfigMap stores ordinary configuration values. It is not intended for passwords.

Create `k8s/configmap.yaml`:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: taskmanager-config
  namespace: taskmanager

data:
  DB_HOST: mysql-service
  DB_PORT: "3306"
  DB_NAME: taskmanager
```

Apply:

```powershell
kubectl apply -f .\k8s\configmap.yaml
```

Verify:

```powershell
kubectl get configmaps
kubectl describe configmap taskmanager-config
```

**Why is `DB_HOST` set to `mysql-service`?**

Because Kubernetes will create a Service with that name. Kubernetes DNS allows other Pods in the same namespace to reach that Service by its name.

## 9.2 Create a Secret

Passwords should not be stored in ordinary configuration files or directly inside application images.

Create `k8s/secret.yaml`:

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: taskmanager-secret
  namespace: taskmanager

type: Opaque

stringData:
  DB_USER: appuser
  DB_PASSWORD: ChangeThisTrainingPassword123!
  MYSQL_ROOT_PASSWORD: ChangeThisRootPassword123!
```

Apply:

```powershell
kubectl apply -f .\k8s\secret.yaml
```

Verify:

```powershell
kubectl get secrets
```

Do not use `kubectl describe secret` or print decoded Secret values during a classroom demonstration unless there is a specific reason.

**Important security lesson:** Kubernetes Secrets are not automatically a complete secret-management solution. Base64 encoding is not encryption. In a real environment, configure encryption at rest, restrict access using role-based access control, and consider an external secret manager. Do not commit real passwords to GitHub. For this beginner lab, the values are disposable training credentials.

---

# 10. Deploy MySQL with Persistent Storage

## 10.1 Why does MySQL need persistent storage?

A Pod can be deleted and recreated. If the database files are stored only inside the container's writable layer, replacing the container can cause data loss.

A Persistent Volume provides storage independently of the Pod.

We will create a simple static host-path Persistent Volume for our single-node local training cluster. This is a learning setup, not a production database storage design.

## 10.2 Prepare a folder for database data

In PowerShell, run:

```powershell
New-Item -ItemType Directory -Force -Path .\k8s\mysql-data
```

## 10.3 Mount the folder into the kind node

Update `k8s/kind-config.yaml` to include the following `extraMounts` section:

```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4

nodes:
  - role: control-plane

    extraPortMappings:
      - containerPort: 30080
        hostPort: 8080
        protocol: TCP

    extraMounts:
      - hostPath: ./k8s/mysql-data
        containerPath: /var/local-path-provisioner/mysql
```

**Important:** The kind cluster must be recreated for this new node mount to take effect. This is a new training setup, so perform this before deploying MySQL. If you already created the cluster in Section 5, delete it and recreate it now. Do not do this after storing important database data.

```powershell
kind delete cluster --name taskmanager
kind create cluster --name taskmanager --config .\k8s\kind-config.yaml
```

Reapply the namespace and set it as the current namespace:

```powershell
kubectl apply -f .\k8s\namespace.yaml
kubectl config set-context --current --namespace=taskmanager
```

Reapply the ConfigMap and Secret:

```powershell
kubectl apply -f .\k8s\configmap.yaml
kubectl apply -f .\k8s\secret.yaml
```

## 10.4 Create a Persistent Volume and Persistent Volume Claim

Create `k8s/mysql-pv.yaml`:

```yaml
apiVersion: v1
kind: PersistentVolume
metadata:
  name: mysql-pv

spec:
  capacity:
    storage: 2Gi

  accessModes:
    - ReadWriteOnce

  persistentVolumeReclaimPolicy: Retain

  storageClassName: manual

  hostPath:
    path: /var/local-path-provisioner/mysql
    type: DirectoryOrCreate

  claimRef:
    namespace: taskmanager
    name: mysql-pvc
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: mysql-pvc
  namespace: taskmanager

spec:
  accessModes:
    - ReadWriteOnce

  storageClassName: manual

  resources:
    requests:
      storage: 2Gi

  volumeName: mysql-pv
```

Apply:

```powershell
kubectl apply -f .\k8s\mysql-pv.yaml
```

Verify:

```powershell
kubectl get pv
kubectl get pvc
```

Expected status for the claim: `Bound`.

## 10.5 Prepare the database initialization script (before the first MySQL start)

If `db/init/01-schema.sql` creates tables required by the Flask API, create its ConfigMap **before starting MySQL for the first time**:

```powershell
kubectl create configmap mysql-init `
  --from-file=01-schema.sql=./db/init/01-schema.sql `
  -n taskmanager
```

If the ConfigMap already exists, update it with:

```powershell
kubectl create configmap mysql-init `
  --from-file=01-schema.sql=./db/init/01-schema.sql `
  -n taskmanager `
  --dry-run=client -o yaml | kubectl apply -f -
```

The MySQL Deployment below mounts this file into the official image's initialization directory. The script runs only when MySQL initializes an empty data directory.

## 10.6 Create the MySQL Deployment and Service

Create `k8s/mysql.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mysql
  namespace: taskmanager

spec:
  replicas: 1

  selector:
    matchLabels:
      app: mysql

  template:
    metadata:
      labels:
        app: mysql

    spec:
      containers:
        - name: mysql
          image: mysql:8.4

          ports:
            - containerPort: 3306

          env:
            - name: MYSQL_DATABASE
              valueFrom:
                configMapKeyRef:
                  name: taskmanager-config
                  key: DB_NAME

            - name: MYSQL_USER
              valueFrom:
                secretKeyRef:
                  name: taskmanager-secret
                  key: DB_USER

            - name: MYSQL_PASSWORD
              valueFrom:
                secretKeyRef:
                  name: taskmanager-secret
                  key: DB_PASSWORD

            - name: MYSQL_ROOT_PASSWORD
              valueFrom:
                secretKeyRef:
                  name: taskmanager-secret
                  key: MYSQL_ROOT_PASSWORD

          volumeMounts:
            - name: mysql-storage
              mountPath: /var/lib/mysql
            - name: mysql-init
              mountPath: /docker-entrypoint-initdb.d/01-schema.sql
              subPath: 01-schema.sql

          readinessProbe:
            exec:
              command:
                - sh
                - -c
                - mysqladmin ping -h 127.0.0.1 -uroot -p"$MYSQL_ROOT_PASSWORD"
            initialDelaySeconds: 20
            periodSeconds: 10

          livenessProbe:
            exec:
              command:
                - sh
                - -c
                - mysqladmin ping -h 127.0.0.1 -uroot -p"$MYSQL_ROOT_PASSWORD"
            initialDelaySeconds: 60
            periodSeconds: 20

      volumes:
        - name: mysql-storage
          persistentVolumeClaim:
            claimName: mysql-pvc
        - name: mysql-init
          configMap:
            name: mysql-init
---
apiVersion: v1
kind: Service
metadata:
  name: mysql-service
  namespace: taskmanager

spec:
  selector:
    app: mysql

  ports:
    - port: 3306
      targetPort: 3306

  type: ClusterIP
```

Apply:

```powershell
kubectl apply -f .\k8s\mysql.yaml
```

Check:

```powershell
kubectl get deployments
kubectl get pods
kubectl get services
kubectl get pvc
```

Wait until the MySQL Pod is Ready.

If it does not become Ready:

```powershell
kubectl describe pod -l app=mysql
kubectl logs deployment/mysql
```

## 10.6 Understand the MySQL Service

The MySQL Pod may be replaced in the future. Its internal address can change.

The API should not try to remember the Pod's address. It should connect to:

```text
mysql-service:3306
```

The Service forwards requests to the MySQL Pod selected by the label `app: mysql`.

## 10.7 Verify database initialization

Check the MySQL logs:

```powershell
kubectl logs deployment/mysql -n taskmanager
```

Confirm that the expected database and tables exist. The initialization script is not rerun when the persistent data directory already contains a database. For an existing database, use a controlled database migration process instead.

**Checkpoint:** MySQL Deployment is available, its Service exists, and its Persistent Volume Claim is Bound.

---

# 11. Deploy the Flask Backend

## 11.1 Create the API Deployment

Create `k8s/api.yaml`.

Replace `YOUR_DOCKERHUB_USERNAME` with your Docker Hub username.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
  namespace: taskmanager

spec:
  replicas: 2

  selector:
    matchLabels:
      app: api

  template:
    metadata:
      labels:
        app: api

    spec:
      containers:
        - name: api
          image: YOUR_DOCKERHUB_USERNAME/taskmanager-api:v1
          imagePullPolicy: Always

          ports:
            - containerPort: 5000

          envFrom:
            - configMapRef:
                name: taskmanager-config

          env:
            - name: DB_USER
              valueFrom:
                secretKeyRef:
                  name: taskmanager-secret
                  key: DB_USER

            - name: DB_PASSWORD
              valueFrom:
                secretKeyRef:
                  name: taskmanager-secret
                  key: DB_PASSWORD

          readinessProbe:
            httpGet:
              path: /health
              port: 5000
            initialDelaySeconds: 10
            periodSeconds: 5

          livenessProbe:
            httpGet:
              path: /health
              port: 5000
            initialDelaySeconds: 20
            periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: api-service
  namespace: taskmanager

spec:
  selector:
    app: api

  ports:
    - port: 5000
      targetPort: 5000

  type: ClusterIP
```

## 11.2 Apply the API Deployment

```powershell
kubectl apply -f .\k8s\api.yaml
```

Verify:

```powershell
kubectl get deployments
kubectl get pods -o wide
kubectl get services
```

You should see two API Pods.

## 11.3 Understand replicas

We configured:

```yaml
replicas: 2
```

This means Kubernetes should maintain two API Pods.

If one Pod fails, the Deployment controller attempts to create a replacement.

Try observing the Pods:

```powershell
kubectl get pods -w
```

Press `Ctrl+C` to stop watching.

## 11.4 Verify API connectivity to MySQL

Check API logs:

```powershell
kubectl logs deployment/api
```

If the API reports a database connection error, check:

1. Is MySQL Ready?
2. Does `mysql-service` exist?
3. Is `DB_HOST` set to `mysql-service`?
4. Do the database name, user and password match?
5. Does the database schema exist?
6. Does the API retry its database connection while MySQL is starting?

Kubernetes does not guarantee that the database will be ready before the API starts. The application should handle temporary database unavailability and retry its connection.

## 11.5 Test the API from inside the cluster

Start a temporary test Pod:

```powershell
kubectl run api-test `
  --image=curlimages/curl `
  --restart=Never `
  -it --rm `
  -n taskmanager `
  -- curl -i http://api-service:5000/health
```

Expected result: HTTP 200 and a healthy response.

If the command exits before you can see the output, run it again. This temporary Pod is only for testing.

---

# 12. Deploy the User Interface

## 12.1 Important: Configure the UI API address

The browser loads the UI from the user's computer. Therefore, JavaScript running in the browser cannot use the Kubernetes-only DNS name `api-service`.

This distinction is very important:

- `api-service` works for communication from another Pod inside Kubernetes.
- `localhost` in browser JavaScript refers to the user's own computer.
- The browser needs an address that it can reach.

For this local lab, we will expose the API through a NodePort and use the Windows host name `localhost` in the UI.

The kind cluster configuration must include a port mapping for the API as well. Update `k8s/kind-config.yaml` before creating the cluster:

```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4

nodes:
  - role: control-plane

    extraPortMappings:
      - containerPort: 30080
        hostPort: 8080
        protocol: TCP
      - containerPort: 30050
        hostPort: 5000
        protocol: TCP

    extraMounts:
      - hostPath: ./k8s/mysql-data
        containerPath: /var/local-path-provisioner/mysql
```

If the cluster already exists, kind does not apply these new port mappings to an existing node. For a clean training setup, recreate the cluster before deploying the application and reapply the namespace, ConfigMap, Secret, storage and MySQL resources.

For a more realistic deployment, configure Nginx to proxy `/api/` to the backend Service, or use an Ingress controller. That avoids exposing the API separately and avoids browser cross-origin issues. We will introduce Ingress as an extension exercise.

## 12.2 Set the API URL in the UI

In `ui/app.js`, configure the API base URL to match the API address exposed to the browser.

For example:

```javascript
const API_BASE_URL = "http://localhost:5000";
```

Update the existing AJAX calls to use this base URL. Do not replace the rest of the application's working JavaScript.

If your existing Nginx configuration already proxies API requests, keep that design and use a relative URL such as `/api` instead.

Rebuild and push the UI image after changing the UI:

```powershell
docker build -t YOUR_DOCKERHUB_USERNAME/taskmanager-ui:v1 .\ui
docker push YOUR_DOCKERHUB_USERNAME/taskmanager-ui:v1
```

## 12.3 Create the UI Deployment and Service

Create `k8s/ui.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ui
  namespace: taskmanager

spec:
  replicas: 2

  selector:
    matchLabels:
      app: ui

  template:
    metadata:
      labels:
        app: ui

    spec:
      containers:
        - name: ui
          image: YOUR_DOCKERHUB_USERNAME/taskmanager-ui:v1
          imagePullPolicy: Always

          ports:
            - containerPort: 80

          readinessProbe:
            httpGet:
              path: /
              port: 80
            initialDelaySeconds: 5
            periodSeconds: 5

          livenessProbe:
            httpGet:
              path: /
              port: 80
            initialDelaySeconds: 15
            periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: ui-service
  namespace: taskmanager

spec:
  selector:
    app: ui

  ports:
    - port: 80
      targetPort: 80
      nodePort: 30080

  type: NodePort
```

Create `k8s/api-nodeport.yaml`:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: api-public-service
  namespace: taskmanager

spec:
  selector:
    app: api

  ports:
    - port: 5000
      targetPort: 5000
      nodePort: 30050

  type: NodePort
```

Apply:

```powershell
kubectl apply -f .\k8s\ui.yaml
kubectl apply -f .\k8s\api-nodeport.yaml
```

Verify:

```powershell
kubectl get pods
kubectl get services
kubectl get deployments
```

## 12.4 Open the application

Open a browser:

```text
http://localhost:8080
```

The API should be reachable at:

```text
http://localhost:5000
```

Test the application. Create a task, view it, update it and delete it. Confirm that the records are stored in MySQL.

**Checkpoint:** The entire application works through Kubernetes, not Docker Compose.

---

# 13. Understand Kubernetes Networking

## 13.1 Why do we need Services?

Pods are replaceable. A Pod may be deleted and a new Pod may be created with a different internal IP address.

A Service provides a stable address that does not change when a Pod is replaced.

Our application has these Services:

| Service | Type | Purpose |
|---|---|---|
| `ui-service` | NodePort | Allows the browser to reach the UI |
| `api-service` | ClusterIP | Allows internal components to reach the API |
| `api-public-service` | NodePort | Exposes the API for this local training example |
| `mysql-service` | ClusterIP | Allows the API to reach MySQL |

## 13.2 Test service discovery

Run:

```powershell
kubectl get endpoints
```

On newer Kubernetes versions, you can also use:

```powershell
kubectl get endpointslices
```

The Service should have endpoints corresponding to the matching ready Pods.

## 13.3 Understand ClusterIP, NodePort and LoadBalancer

| Service type | Simple meaning | Common use |
|---|---|---|
| ClusterIP | Internal cluster address | API and database |
| NodePort | Opens a port on each node | Local training and simple testing |
| LoadBalancer | Requests an external load balancer from the environment | Cloud environments |

For a production application, prefer a controlled external entry point, such as an Ingress controller or Gateway, rather than exposing every internal component.

---

# 14. Explore Kubernetes Self-Healing

One of the important features of Kubernetes is that it tries to maintain the desired state.

## 14.1 Delete an API Pod

First list the API Pods:

```powershell
kubectl get pods -l app=api
```

Delete one Pod. Replace the sample name with an actual Pod name:

```powershell
kubectl delete pod API_POD_NAME
```

Now run:

```powershell
kubectl get pods -l app=api -w
```

You should see Kubernetes create a replacement Pod.

This is called self-healing.

## 14.2 Understand health probes

There are three commonly used probes:

| Probe | Question it answers |
|---|---|
| Startup probe | Has the application finished starting? |
| Readiness probe | Is the application ready to receive requests? |
| Liveness probe | Should Kubernetes restart this container? |

A readiness failure removes a Pod from the Service's ready endpoints. A liveness failure can cause Kubernetes to restart the container. A startup probe is useful when an application takes a long time to initialize.

## 14.3 Add a startup probe to the API

Add this section to the API container in `api.yaml`:

```yaml
          startupProbe:
            httpGet:
              path: /health
              port: 5000
            failureThreshold: 30
            periodSeconds: 5
```

Apply:

```powershell
kubectl apply -f .\k8s\api.yaml
```

The startup probe gives the application time to start before the other probes become active.

---

# 15. Scale the Application

Imagine the Task Manager application is receiving more visitors. One API Pod may not be enough.

Kubernetes can run more copies.

## 15.1 Scale API replicas

```powershell
kubectl scale deployment api --replicas=3
```

Verify:

```powershell
kubectl get pods -l app=api
kubectl get deployment api
```

## 15.2 Scale the UI

```powershell
kubectl scale deployment ui --replicas=3
```

## 15.3 Scale down

```powershell
kubectl scale deployment api --replicas=2
```

**Important:** MySQL remains at one replica in this exercise. A database is stateful, and simply increasing its Deployment replicas does not create a safe, synchronized database cluster. Production databases require a proper high-availability design.

---

# 16. Perform Rolling Updates and Rollbacks

## 16.1 What is a rolling update?

Suppose we have two API Pods running version `v1`. We publish version `v2`.

Kubernetes can gradually create new Pods and remove old Pods. This avoids replacing every application instance at the same moment.

## 16.2 Build a new image version

Make a small safe change to the API, such as changing a response message. Test it locally.

Build and push:

```powershell
docker build -t YOUR_DOCKERHUB_USERNAME/taskmanager-api:v2 .\api
docker push YOUR_DOCKERHUB_USERNAME/taskmanager-api:v2
```

## 16.3 Update the Deployment

```powershell
kubectl set image deployment/api api=YOUR_DOCKERHUB_USERNAME/taskmanager-api:v2
```

Watch the rollout:

```powershell
kubectl rollout status deployment/api
kubectl get pods -l app=api
```

## 16.4 Check rollout history

```powershell
kubectl rollout history deployment/api
```

## 16.5 Roll back

If the new version has a problem:

```powershell
kubectl rollout undo deployment/api
```

Verify:

```powershell
kubectl rollout status deployment/api
kubectl describe deployment api
```

This is a basic rollback. In real environments, database schema changes must also be designed to remain compatible with both the old and new application versions.

---

# 17. Useful Kubernetes Commands

| Command | What it does |
|---|---|
| `kubectl get nodes` | Lists cluster nodes |
| `kubectl get pods` | Lists Pods in the current namespace |
| `kubectl get pods -A` | Lists Pods in every namespace |
| `kubectl get deployments` | Lists Deployments |
| `kubectl get services` | Lists Services |
| `kubectl get pvc` | Lists storage claims |
| `kubectl describe pod POD_NAME` | Shows detailed Pod information |
| `kubectl logs POD_NAME` | Displays container logs |
| `kubectl logs deployment/api` | Displays logs from a selected Deployment Pod |
| `kubectl exec -it POD_NAME -- sh` | Opens a shell inside a container |
| `kubectl apply -f FILE.yaml` | Creates or updates resources |
| `kubectl delete -f FILE.yaml` | Deletes resources described in a file |
| `kubectl rollout status deployment/api` | Checks rollout progress |
| `kubectl scale deployment/api --replicas=3` | Changes the number of API Pods |

---

# 18. Introduce Jenkins and Continuous Integration

## 18.1 What is Continuous Integration?

Imagine five developers working on the same application. Each developer makes changes. If nobody checks whether those changes work together, the application may break when everything is combined.

Continuous Integration means developers frequently combine their changes into a shared repository, and automated checks run to identify problems early.

## 18.2 What is Continuous Delivery?

After the application passes the required checks, the team prepares a tested version that can be deployed.

In this training pipeline, we will also automate deployment to our local Kubernetes cluster. That makes the example a Continuous Deployment pipeline for the training environment.

## 18.3 What is Jenkins?

Jenkins is an automation server. It can watch a source-code repository and run a sequence of tasks whenever a change is detected.

Our Jenkins pipeline will perform these stages:

```text
Developer pushes code
        |
        v
Jenkins checks out source code
        |
        v
Run application tests
        |
        v
Build UI Docker image
        |
        v
Build API Docker image
        |
        v
Push images to Docker Hub
        |
        v
Update Kubernetes Deployments
        |
        v
Wait for rollout
        |
        v
Application updated
```

## 18.4 What is a Jenkinsfile?

A Jenkinsfile is a text file containing the instructions for a Jenkins pipeline. It is stored in the same Git repository as the application.

This is called Pipeline as Code.

We will create a `Jenkinsfile` in the project root.

---

# 19. Prepare the GitHub Repository

## 19.1 Initialize Git if required

From the project root:

```powershell
git status
```

If Git has not been initialized:

```powershell
git init
```

Set your identity if required:

```powershell
git config user.name "Your Name"
git config user.email "your-email@example.com"
```

## 19.2 Create a `.gitignore`

Create `.gitignore`:

```gitignore
.env
.venv/
venv/
__pycache__/
*.pyc
k8s/mysql-data/
*.log
```

Do not commit passwords, database files, virtual environments or generated logs.

## 19.3 Review what will be committed

```powershell
git status
```

Confirm that `.env` and `k8s/mysql-data` are not included.

## 19.4 Commit and push

```powershell
git add .
git commit -m "Add Kubernetes deployment configuration"
git branch -M main
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/3-Tier-App.git
git push -u origin main
```

If the remote already exists, do not add it again. Check it using:

```powershell
git remote -v
```

For classroom practice, students should create a feature branch, commit a change, push the branch, open a Pull Request, review it and merge it into `main`.

---

# 20. Run Jenkins Using Docker Desktop

For this local learning environment, we will run Jenkins in a Docker container. The Jenkins container will use the Docker engine to build images and will use a Kubernetes configuration file to deploy to the local kind cluster.

**Training security warning:** Mounting the Docker socket gives Jenkins powerful control over the Docker engine. Giving Jenkins access to a Kubernetes configuration also gives it the permissions contained in that configuration. This setup is for a trusted, isolated laptop lab only. Do not expose it to the internet or use it as a production Jenkins design.

## 20.1 Create a Jenkins Dockerfile

Create a folder named `jenkins` in the project root.

Create `jenkins/Dockerfile`:

```dockerfile
FROM jenkins/jenkins:lts-jdk21

USER root

RUN apt-get update \
    && apt-get install -y ca-certificates curl gnupg \
    && install -m 0755 -d /etc/apt/keyrings \
    && curl -fsSL https://download.docker.com/linux/debian/gpg \
       -o /etc/apt/keyrings/docker.asc \
    && chmod a+r /etc/apt/keyrings/docker.asc \
    && echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/debian \
       $(. /etc/os-release && echo "$VERSION_CODENAME") stable" \
       > /etc/apt/sources.list.d/docker.list \
    && apt-get update \
    && apt-get install -y docker-ce-cli \
    && rm -rf /var/lib/apt/lists/*

RUN curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl" \
    && install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl \
    && rm kubectl

USER jenkins
```

This image adds the Docker command-line client and kubectl to Jenkins. The Docker engine itself continues to run in Docker Desktop.

## 20.2 Create a Jenkins Compose file

Create `jenkins/compose.yaml`:

```yaml
services:
  jenkins:
    build:
      context: .
      dockerfile: Dockerfile

    container_name: taskmanager-jenkins

    restart: unless-stopped

    ports:
      - "8081:8080"
      - "50000:50000"

    volumes:
      - jenkins_home:/var/jenkins_home
      - /var/run/docker.sock:/var/run/docker.sock
      - ../jenkins-kubeconfig:/var/jenkins_home/.kube/config:ro

    extra_hosts:
      - "host.docker.internal:host-gateway"

volumes:
  jenkins_home:
```

This file expects a kubeconfig file named `jenkins-kubeconfig` in the project root. We will create it in the next step.

## 20.3 Prepare a Jenkins-accessible kubeconfig

The kubeconfig generated by kind normally refers to `127.0.0.1`. Inside the Jenkins container, `127.0.0.1` means the Jenkins container itself, not the Windows host.

We therefore need a copy of the kubeconfig that uses `host.docker.internal`.

First, ensure the kind API server is published on host port `6443`. If it is not, recreate the cluster with this API server setting in `kind-config.yaml`:

```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4

apiServerAddress: "0.0.0.0"
apiServerPort: 6443
apiServerCertSANs:
  - host.docker.internal

nodes:
  - role: control-plane

    extraPortMappings:
      - containerPort: 30080
        hostPort: 8080
        protocol: TCP
      - containerPort: 30050
        hostPort: 5000
        protocol: TCP

    extraMounts:
      - hostPath: ./k8s/mysql-data
        containerPath: /var/local-path-provisioner/mysql
```

Create or recreate the cluster:

```powershell
kind delete cluster --name taskmanager
kind create cluster --name taskmanager --config .\k8s\kind-config.yaml
```

Reapply all Kubernetes resources from the earlier sections.

Now export a separate kubeconfig:

```powershell
kind get kubeconfig --name taskmanager > .\jenkins-kubeconfig
```

Open `jenkins-kubeconfig` in Visual Studio Code. Replace the API server address:

```text
https://127.0.0.1:6443
```

with:

```text
https://host.docker.internal:6443
```

Do not change the certificate-authority data or client certificate data.

This file contains credentials that can access the cluster. Keep it out of Git:

```gitignore
jenkins-kubeconfig
```

For a real organization, do not give a pipeline an administrator kubeconfig. Create a dedicated Kubernetes service account or identity with only the permissions needed for the application namespace.

## 20.4 Build and start Jenkins

From the project root:

```powershell
docker compose -f .\jenkins\compose.yaml up --build -d
```

Check:

```powershell
docker ps
docker logs taskmanager-jenkins
```

Open:

```text
http://localhost:8081
```

## 20.5 Retrieve the initial Jenkins password

```powershell
docker exec taskmanager-jenkins `
  cat /var/jenkins_home/secrets/initialAdminPassword
```

Copy the password into the Jenkins setup page.

Choose **Install suggested plugins** and create the first administrator account.

## 20.6 Install required Jenkins plugins

Open:

**Manage Jenkins → Plugins**

Ensure these plugins are installed:

- Pipeline
- Git
- Credentials Binding
- Docker Pipeline (optional for this particular pipeline because we use Docker command-line instructions directly)

Restart Jenkins if requested.

---

# 21. Configure Jenkins Credentials

Jenkins must access Docker Hub and GitHub. Do not write account passwords directly into a Jenkinsfile.

## 21.1 Create Docker Hub credentials

In Docker Hub, create an access token.

In Jenkins, open:

**Manage Jenkins → Credentials → System → Global credentials → Add Credentials**

Choose:

- Kind: Username with password
- Username: Your Docker Hub username
- Password: Docker Hub access token
- ID: `dockerhub-credentials`

Save.

## 21.2 Configure GitHub access

If the GitHub repository is public, Jenkins can usually clone it without credentials.

For a private repository, create a suitable GitHub access token and store it in Jenkins Credentials. Use a narrowly scoped token with only the required repository access.

## 21.3 Understand credential identifiers

The Jenkinsfile uses the credential ID, not the actual password.

For example:

```groovy
withCredentials([
    usernamePassword(
        credentialsId: 'dockerhub-credentials',
        usernameVariable: 'DOCKER_USER',
        passwordVariable: 'DOCKER_TOKEN'
    )
]) {
    // Commands that require Docker Hub authentication
}
```

Jenkins makes the values available to the block without requiring the password to be written into the source code.

---

# 22. Create the Jenkins Pipeline

## 22.1 Decide the image names

Use these names consistently:

```text
YOUR_DOCKERHUB_USERNAME/taskmanager-ui
YOUR_DOCKERHUB_USERNAME/taskmanager-api
```

The image tag will be the Jenkins build number. This gives each build a unique version.

## 22.2 Add basic API tests

Create `api/test_health.py`:

```python
from app import app

def test_health_endpoint():
    client = app.test_client()
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"
```

Ensure the Python requirements include pytest:

```text
pytest
```

Install dependencies locally and run:

```powershell
python -m pip install -r .\api\requirements.txt
python -m pytest .\api
```

If importing `app` starts external services or performs database operations immediately, refactor the application so that importing the Flask app does not require a live database connection. Automated tests should be repeatable and should not depend on a developer's personal database.

## 22.3 Create the Jenkinsfile

Create `Jenkinsfile` in the project root.

Replace `YOUR_DOCKERHUB_USERNAME` with your Docker Hub username.

```groovy
pipeline {
    agent any

    environment {
        DOCKERHUB_USERNAME = 'YOUR_DOCKERHUB_USERNAME'
        UI_IMAGE = "${DOCKERHUB_USERNAME}/taskmanager-ui"
        API_IMAGE = "${DOCKERHUB_USERNAME}/taskmanager-api"
        IMAGE_TAG = "${BUILD_NUMBER}"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Test API') {
            steps {
                dir('api') {
                    sh '''
                        docker run --rm \
                          -v "$PWD:/app" \
                          -w /app \
                          python:3.12-slim \
                          sh -c "pip install -r requirements.txt && python -m pytest"
                    '''
                }
            }
        }

        stage('Build Images') {
            steps {
                sh '''
                    docker build -t ${UI_IMAGE}:${IMAGE_TAG} ./ui
                    docker build -t ${API_IMAGE}:${IMAGE_TAG} ./api
                '''
            }
        }

        stage('Push Images') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'dockerhub-credentials',
                        usernameVariable: 'DOCKER_USER',
                        passwordVariable: 'DOCKER_TOKEN'
                    )
                ]) {
                    sh '''
                        echo "$DOCKER_TOKEN" | docker login \
                          --username "$DOCKER_USER" \
                          --password-stdin

                        docker push ${UI_IMAGE}:${IMAGE_TAG}
                        docker push ${API_IMAGE}:${IMAGE_TAG}

                        docker logout
                    '''
                }
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                sh '''
                    kubectl -n taskmanager set image \
                      deployment/ui ui=${UI_IMAGE}:${IMAGE_TAG}

                    kubectl -n taskmanager set image \
                      deployment/api api=${API_IMAGE}:${IMAGE_TAG}

                    kubectl -n taskmanager rollout status deployment/ui \
                      --timeout=180s

                    kubectl -n taskmanager rollout status deployment/api \
                      --timeout=180s
                '''
            }
        }
    }

    post {
        success {
            echo 'Build, image publishing and Kubernetes deployment completed.'
        }

        failure {
            echo 'Pipeline failed. Review the stage logs before retrying.'
        }

        always {
            sh 'docker image prune -f || true'
        }
    }
}
```

### Important Windows and Jenkins note

The `sh` steps execute inside the Jenkins Linux environment, not in Windows PowerShell. That is why the commands use Linux shell syntax.

This sample assumes the Jenkins container has access to the Docker socket and the mounted kubeconfig, and that the Jenkins container can reach the kind API server at `host.docker.internal:6443`.

The sample also assumes the Jenkins agent has the `docker`, `kubectl`, `python` container image access and required network access. If Jenkins reports that a command is missing, check the Jenkins image and agent configuration.

For a more secure and scalable setup, run builds on dedicated Jenkins agents and give deployment agents only limited Kubernetes permissions.

## 22.4 Understand each pipeline stage

| Stage | What happens |
|---|---|
| Checkout | Downloads the latest source code |
| Test API | Runs the automated API test |
| Build Images | Creates new UI and API Docker images |
| Push Images | Uploads the images to Docker Hub |
| Deploy to Kubernetes | Updates the Kubernetes Deployments |
| Post | Displays the final pipeline result and performs cleanup |

---

# 23. Create a Jenkins Pipeline Job

## 23.1 Create the job

Open Jenkins:

```text
http://localhost:8081
```

Perform these steps:

1. Select **New Item**.
2. Enter `TaskManager-CI-CD`.
3. Select **Pipeline**.
4. Select **OK**.
5. Scroll to the Pipeline section.
6. Select **Pipeline script from SCM**.
7. Select **Git**.
8. Enter the GitHub repository URL.
9. Select the branch `*/main`.
10. Set Script Path to `Jenkinsfile`.
11. Save.

## 23.2 Run the first pipeline

Click **Build Now**.

Open the build and select **Console Output**.

Observe the stages:

```text
Checkout
Test API
Build Images
Push Images
Deploy to Kubernetes
```

A successful pipeline should finish with a successful status.

## 23.3 Verify the deployment

In PowerShell:

```powershell
kubectl get pods -n taskmanager
kubectl get deployments -n taskmanager
kubectl get services -n taskmanager
```

Open:

```text
http://localhost:8080
```

Confirm that the application still works.

**Checkpoint:** Jenkins successfully built, published and deployed the UI and API images.

---

# 24. Automate the Pipeline When Code Changes

So far, we manually clicked **Build Now**. We now want Jenkins to start when code is pushed to GitHub.

## 24.1 Understand a webhook

A webhook is a message sent by one application to another when an event happens.

For example:

1. A developer pushes code to GitHub.
2. GitHub sends a notification to Jenkins.
3. Jenkins receives the notification.
4. Jenkins starts the pipeline.

## 24.2 Configure GitHub webhook

A GitHub webhook needs a Jenkins URL that GitHub can reach.

A Jenkins service running only on `localhost` is not reachable from GitHub's servers. For a classroom exercise, use a secure, approved tunnel or a reachable training server. Do not expose an unsecured Jenkins instance directly to the public internet.

In GitHub:

1. Open the repository.
2. Select **Settings**.
3. Select **Webhooks**.
4. Select **Add webhook**.
5. Enter the externally reachable Jenkins webhook URL appropriate to the installed GitHub integration.
6. Select the push event.
7. Save.

In Jenkins, configure the GitHub webhook trigger if the installed integration supports it.

For a local laptop-only lab without a public endpoint, use Jenkins polling instead. This is easier to demonstrate and does not require exposing Jenkins.

## 24.3 Enable polling as an alternative

In the Jenkins job configuration, enable **Poll SCM** and use this example schedule:

```text
H/2 * * * *
```

This asks Jenkins to check for source changes approximately every two minutes. It does not mean that Jenkins will necessarily build every two minutes; it builds when it detects a change.

## 24.4 Perform the end-to-end exercise

1. Open the project in Visual Studio Code.
2. Create a new Git branch.
3. Change a small UI message or API response.
4. Run the test locally.
5. Commit the change.
6. Push the branch.
7. Open a Pull Request.
8. Review and merge it into `main`.
9. Observe Jenkins starting the pipeline.
10. Confirm the new image tags in Docker Hub.
11. Confirm the Kubernetes rollout.
12. Open the application and verify the change.

Example commands:

```powershell
git switch -c feature/update-task-message

git add .
git commit -m "Update task message"

git push -u origin feature/update-task-message
```

After the Pull Request is reviewed and merged:

```powershell
git switch main
git pull origin main
```

**Checkpoint:** A code change in GitHub results in an updated application in Kubernetes without manually building or deploying the images.

---

# 25. Troubleshooting Guide

Use the following process whenever something fails:

1. Identify which component is failing.
2. Check its status.
3. Read its logs.
4. Describe the Kubernetes resource.
5. Check configuration and networking.
6. Correct the problem.
7. Apply the change.
8. Verify again.

## 25.1 Pod is in `ImagePullBackOff`

**Meaning:** Kubernetes cannot download the image.

Check:

```powershell
kubectl describe pod POD_NAME -n taskmanager
```

Possible causes:

- Incorrect Docker Hub username.
- Incorrect repository name.
- Image tag does not exist.
- Repository is private and Kubernetes has no image-pull credentials.

For a private Docker Hub repository, create a registry Secret:

```powershell
kubectl create secret docker-registry dockerhub-secret `
  --docker-server=https://index.docker.io/v1/ `
  --docker-username=YOUR_DOCKERHUB_USERNAME `
  --docker-password=YOUR_DOCKERHUB_ACCESS_TOKEN `
  -n taskmanager
```

Add this under the Pod specification:

```yaml
      imagePullSecrets:
        - name: dockerhub-secret
```

Do not store the access token in Git.

## 25.2 Pod is in `CrashLoopBackOff`

**Meaning:** The container starts but repeatedly exits or is restarted.

Check:

```powershell
kubectl logs POD_NAME -n taskmanager
kubectl describe pod POD_NAME -n taskmanager
```

Common causes:

- Python exception.
- Missing environment variable.
- Database connection failure.
- Incorrect Gunicorn startup command.
- Probe configured with the wrong endpoint.

## 25.3 API cannot connect to MySQL

Check:

```powershell
kubectl get pods -n taskmanager
kubectl get services -n taskmanager
kubectl logs deployment/mysql -n taskmanager
kubectl logs deployment/api -n taskmanager
```

Confirm:

```text
DB_HOST=mysql-service
DB_PORT=3306
DB_NAME=taskmanager
```

Also check the database credentials and confirm that the initialization script created the required tables.

## 25.4 UI opens but API calls fail

Check:

- Is the API Pod Ready?
- Is the API Service selecting the API Pods?
- Is the browser using the correct API URL?
- Is the API NodePort mapped through kind?
- Is the browser reporting a cross-origin request error?
- Does Nginx proxy the API requests correctly, if using the proxy design?

Remember: `api-service` is an internal Kubernetes DNS name. A browser on Windows cannot resolve that name directly.

## 25.5 Persistent Volume Claim is Pending

Check:

```powershell
kubectl get pv
kubectl get pvc -n taskmanager
kubectl describe pvc mysql-pvc -n taskmanager
```

Check that:

- The Persistent Volume exists.
- The storage class names match.
- The capacity is sufficient.
- The access modes match.
- The volume claim reference is correct.
- The kind node has the host directory mounted.

## 25.6 Jenkins cannot connect to Docker

Check:

```powershell
docker exec taskmanager-jenkins docker version
```

If the command cannot connect to the Docker engine, verify that the Docker socket is mounted and Docker Desktop is running.

## 25.7 Jenkins cannot connect to Kubernetes

Inside Jenkins, check:

```powershell
docker exec taskmanager-jenkins kubectl get nodes
```

If this fails, verify:

- The kubeconfig file exists inside Jenkins.
- The API server address uses `host.docker.internal`.
- The kind API server is published on host port `6443`.
- The certificate information in kubeconfig was preserved.
- The Jenkins container can reach the host API server.

## 25.8 Jenkins says `docker: command not found`

The Docker command-line client was not installed in the Jenkins image or the job is running on a different agent.

Rebuild the custom Jenkins image and confirm the job uses that environment:

```powershell
docker compose -f .\jenkins\compose.yaml build --no-cache
docker compose -f .\jenkins\compose.yaml up -d
```

## 25.9 Port 8080 is already in use

Check:

```powershell
docker ps
```

Stop the application currently using the port, or change the host port mapping in the kind configuration and recreate the cluster.

## 25.10 MySQL schema was not initialized

MySQL initialization scripts run only when its data directory is empty.

Check the MySQL logs:

```powershell
kubectl logs deployment/mysql -n taskmanager
```

If this is a disposable training database, a student can recreate the database storage after understanding that all data in it will be deleted. Never remove a real database volume as a casual troubleshooting step.

---

# 26. Practical Student Exercises

Students should perform these exercises independently after completing the guided labs.

## Exercise 1: Increase API capacity

Change the API replica count from two to four.

```powershell
kubectl scale deployment api --replicas=4 -n taskmanager
```

Questions:

1. How many API Pods are running?
2. Does the Service need to be recreated?
3. What happens if one API Pod is deleted?

## Exercise 2: Simulate an application failure

Delete one API Pod.

Observe how Kubernetes replaces it.

Explain why the Deployment is important.

## Exercise 3: Deploy a new version

Change a message in the Flask application.

Build and push a new image with a new tag.

Update the Kubernetes Deployment.

Verify that the new version is running.

## Exercise 4: Perform a rollback

Deploy a deliberately incorrect application image tag in a controlled exercise.

Observe the rollout failure.

Restore the last known good version.

## Exercise 5: Test persistent storage

1. Create a task.
2. Confirm that it exists in MySQL.
3. Delete the MySQL Pod.
4. Wait for the replacement Pod.
5. Check whether the task still exists.

Explain the role of the Persistent Volume.

## Exercise 6: Change a ConfigMap value

Change a non-sensitive configuration value.

Apply the updated ConfigMap.

Investigate whether an existing Pod automatically receives an environment-variable change. If not, explain why the Pod must be restarted to consume the updated environment value.

## Exercise 7: Trigger Jenkins automatically

Make a small UI change.

Push it to GitHub.

Observe the Jenkins pipeline and verify the application update.

---

# 27. Knowledge Check

1. What is the difference between a Docker image and a Docker container?
2. Why do we use Kubernetes when Docker Compose already works?
3. What is a Pod?
4. Why should we use a Deployment instead of creating Pods manually?
5. What is the purpose of a Service?
6. Why does the Flask API use `mysql-service` instead of a MySQL Pod IP?
7. What is the difference between ConfigMap and Secret?
8. Why does MySQL need persistent storage?
9. What is the difference between readiness and liveness probes?
10. What happens when a Pod is deleted?
11. What is a rolling update?
12. How can we roll back an application deployment?
13. What is the purpose of Docker Hub?
14. What is Jenkins?
15. What is a Jenkinsfile?
16. What is Continuous Integration?
17. What is Continuous Delivery?
18. What is a webhook?
19. Why should passwords not be written directly into a Jenkinsfile?
20. What happens when a developer pushes a code change to GitHub in our final pipeline?


# 29. Clean Up the Training Environment

Do not perform cleanup until students have completed the exercises and saved any work they need.

## 29.1 Stop Jenkins

```powershell
docker compose -f .\jenkins\compose.yaml down
```

The named Jenkins volume remains unless explicitly removed.

## 29.2 Remove the Kubernetes cluster

```powershell
kind delete cluster --name taskmanager
```

This removes the local kind cluster. The MySQL host directory remains in the project folder, but it should be treated as training data and backed up if required.

## 29.3 Remove the Jenkins volume only when no longer required

```powershell
docker volume ls
```

If the Jenkins volume is disposable, identify its exact name and remove it deliberately. Do not run a broad volume-prune command on a machine that contains other important Docker data.

