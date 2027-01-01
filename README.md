#DevOps training
## Topics covered:
1. Git/Github
2. Containers(Docker)
3. Intro to Kubernetes
4. CI/CD with Jenkins.
5. Cloud Computing. 
6. AWS vs Azure. 

## Git and GitHub:
### Outcome:
At the end of the module, we learn:
- What is VCS and use Git to manage Source code. 
- Create Github Repos, branches, commits and pull requests.
- Use CLI to perform Git operations. 
- How to merge the branches. 

### Tools for this program:
- Git -> Distributed version control.
- GitHub -> Remore Repository hosting and collaboration. 
- VS CODE -> Code Editor.

### Prerequisites:
Basic Programming language knowledge, understand the Commands for the terminal and basic idea of Web apps. Basic knowledge of Python Programming is recommended. 


### What is Version Control System (VCS)?
- A VCS records changes made to the files over a time. It helps the developers understand what has changed, who has changed, when it was changed and the reason behind it. It also helps in reverting the changes if anything goes wrong while building the app with the new version. 

#### Why it matters?
- Change Tracking: The VCS records all modifications so that the developers can inspect the history of the file. It helps in identifying when the defect was introduced and understand the reason behind the change. So that they can revert the changes to restore the working application. 
- Collaboration: Multiple developers can work on the same project and combine the changes. The System helps dedect the overlapping changes rather than silently replace the existing code.  
- Rollback and recovery: Developers can return to the earlier stage or create a new change that reverses the problematic change. Very valuable for the production environment. 
- Branching: If a Developer has to work on a new feature which should not hamper the original application while developing it, the work has to be independent, this feature after the completion should be able to be reviewed and then integrated to the main app after the reviews and testing is done.  
- Tracability : Commit history provides a record of the source-code changes. Teams can associate commits with tasks, defects and releases.


#### Types of VCS
- Local VCS : Stores the version history on one computer. RCS(Revision Control System).
- Centralized VCS : Uses a central Server as the main repository. TFS(Team Foundation Server) from Microsoft, SVN (Apache Sub Version).
- Distributed VCS : Each clone contains the repo history and can support on multiple commits. Git, Mercurial are few of the examples.

In centralized systems, developers generally depend on Central sercer for all their operations. In distrubuted like Git, developers commit locally and keep in sync with the remote repo later. 

### Intro to Git
Git is a distributed VCS, popular in the industry, It stores the history as commits and provides branching and merging capabilities. 

#### Terminologies:
- Repository : Project files and their version history. 
- Working Directory: Files currently checked out (taken from the Central Repo) for editing. 
- Staging Area: Selected changes prepared for the commit. 
- Commit : A Recorded Snapshot of staged changes. 
- Stage : The point from which the commit happens. 
- Branch : A movable set of development code. 
- Remote : The reference of the repository available on Cloud. 
- Clone : Creating a local copy of the repo. 
- Fetch : Downloading remote updates without integrating into the branch. 
- Pull : Downloading remote updates and integrating them into the branch.
- Merge : Updating the changes of the branch into the main line(Repo).

#### The 3 Main Git areas:
1. Working Directory : Edit the Development files.
2. Staging area : Allowing the developer to select the files that he wants to commit.
3. Local Repository : Replica of the Cloud Repo which contains the staged changes in the Repo History. 

- Sequential flow of the user working environment:
	- Edit Files -> Working Directory -> git add -> Staging area -> git commit -> Git push -> Remote Repository.

#### Basic Git Configuration. 
##### Install Git
1. Install the Git from https://git-scm.com/install/windows
2. Run the installer and use the recommended settings. 
3. Close and reopen the Powershell if required. 

##### Create Github account
1. Open the github.com
2. Select Sign up. Fill the details with strong password
3. Sign in using the created account. 

#### Install VS Code
1. Install VS code
2. Configure the VS Code with Git hub account. 
3. Click on Accounts, Choose the github sign in option and complete the authentication. 
4. Add the following extensions to the VS code by clicking the Extesions Icon(Ctrl+Shift+X)
	- Python from MS
	- Pylance from MS
	- Github Pull Requests from Github. 

#### Create the Project workspace. 



















### Github
- A cloud based environment used for version control system on a Server. Owned by Microsoft, allows the users to store multiple versions and collaborations over the internet.
- It allows users to have Project folders both private and public.
- Has Snapshots of branches that can isolate work from actual Repo. 
- Can be integrated with CI/CD pipeline along with Security, Codespaces and many more. 
- Github is a tool for providing cloud based support to Git activities.
- Git is an open source VCS. 
- U should create an account in Github for storing the files categorised as Repositories. 




------------------------------------------------------------------------------------
# Containers and Dockers.

DevOps unites the development(Writing code and training the ML Models) and operations(deploying, scaling and monitoring systems) thru' automation.
Continuous integration and Infrastructure as Code(IaC) shall be used to perform the operations without much human intervention. 
Without Devops, teams have issues like "Works in my machine" problem. A Project or an ML model trained in Python 3.11 and Pytorch 2.3 crashes when Python 3.9 is in production. 

Containers solve the environment drift by bundling an app with its exact runtime, Sys libraries, SDKs and other dependencies into a single portable package. Unlike VMs which virtualize the hardware and boot a full OS, containers share the host linux kernel and isolate the processes using 2 kernels:
Linux namespace: Provides isolated views of Process Ids, NETs, Hostnames etc. 
Control groups: Restrict the quotas of RAMs, CPU Cores, Disk IO and so on.

### Difference b/w VMs and Containers(DOCKER):
| Dimension| Virtual Machines(VMs) | Containers(DOCKER) |
| Isolation Layer | Hardware level via Hypervisor(VMWare) | OS-level via linux Namespaces | 
| Startup Time | Minutes(Full OS has to bootup) | Milliseconds to seconds(Starts one process) |
| DISK and RAM | Gigabytes per VM (Fixed RAM allocation) | MBs per container(Share images) |


The most popular Containerization tools is DOCKER. 

### What is a Docker?
- Docker is an open source Containerization platform that simplies App deployment by packaging software and its dependencies into a standardized unit called Containers. Dockers share the host OS kernel, making them more efficient and lightweight without a need to boot up everytime it starts. 
- Containers ensure that an app runs in the same way in development, testing and production.
They reduce the compatibility issues and enhances the portability across various platforms. 
Due to which, Docker has become the most crucial tool in the Modern develops and cloud native development environments. 

### Install Docker in Windows
1. Install Windows SubSystem for Linux if not available(WSL). U can do it either by adding as optional features in Programs Window or run the following command:
```
wsl --install
wsl --update
```
2. Download the Docker Destop for Windows from https://docs.docker.com/desktop/setup/install/windows-install/. 
3. Run the installer and the set up. Select WSL2 backend when the Installer offers the choice. 
4. Start the Docker Desktop and accept the required Terms. 
5. Wait for the docker to start and reports Engine is running. 


### Image vs Container
- An Image is a readonly blueprint of an application. More like a Class
- A Container is the live instance of the image that makes your app execute. More like Instances of the class. So with 1 image, can have multiple containers created. 
- Images contain the static template of code, dependencies and settings. it will be readonly. - U can get images from Docker hub, U can upload and download the images. 
- Every image can have multiple containers, one container comes from 1 image only. 
- You create images using a Text file called DockerFile. Every app that needs to be containerized shall have one file called DockerFile that contains the instructions on what is required to build the app, dependencies and settings. 
- With the Run command, Docker selects the image and builds it and executes it. Docker takes the static image and brings it to life as an isolated container. 

### Concepts:
- Dockerfile: Is a Text file without any file extension that contains the instructions to build the application. This includes what libraries, sdks and external components are required for building the application. It should specify the versions and the chain of dependencies of the application. 
- Volume: Storage location of UR application. This is the persistant layer of the app. U can retain the volume and delete the container. So that next time, when the container is launched, it shall use the existing volume. However, if the image is deleted, the volume will also be deleted. 
- Network: Bridge b/w the containers. Every container shall have a port no thru' which the other containers reach it. 
- Compose: Helps in building and running multiple containers like a chain. 
- YAML : A sp language based on XML to compose the build. 

### WorkFlow:
- Write: U create a Dockerfile in your project folder where U list the commands to setup the environment-Pick the proper OS, Load the SDKs, Compilers, Interpretors, Dependency libraries, copying your code and build process. Consider that U R creating a Hand written notes on how to create a food. 
- Build: The final printed Reciepe that can be shared to all. U run the command Docker build which interally reads the DockerFile and executes step by step into a static image. 
- Run: The actual food that U prepare from the receipe. Run the command called Docker run using the image that has been created, and once its completed, it shall launch the live container. 


```
docker run -d --name taskmanager-mysql-lab -e MYSQL_ROOT_PASSWORD=LabRoot_ChangeMe123 -e MYSQL_DATABASE=taskmanager -e MYSQL_USER=appuser -e MYSQL_PASSWORD=LabApp_ChangeMe123 -p 3307:3306 -v taskmanager_mysql_data:/var/lib/mysql mysql:8.4

```



----------------------------------------------------------------------------------------
# Kubernetes or K8s

- Kubernetes often shortened as K8s is an open source platform for running and managing containerized applications. It helps in keeping the applications running, creates additional copies when asked, connects multiple components and manages updates. This is called as Orchrastrasation. 
- When containers start, there should be a mechanism to handle the failures. Starting the container is just one part. Real Apps need recovery mechanism when something fails, unstable network, safe updates, security vernerabilities are some of the reasons. When the no of containers grow, managing them will be ineffective. So we need an orchastrazation tool that handles these scenarios. 
- An user describes the desired state in kubernetes config. The user might request 2 API Pods (Containers). Internally, there is something called Controllers that keep constant comparison with actual state and desired state and take action to reduce the difference. 
- Kubernetes gives development and operations team a common repeatable way to describe how apps should run and managed. That is why its an important part of the DevOps. 


## What is Container Orchestration?
- Orchestration is coordinating several activities and components so that they work together in the correct order. 
- A typical business app may contain many containers. They need to start in an orderly manner with appropriate resources. Controllers and schedulers inside the K8s work together to make the declared system operate with little tolerence. 
- K8s internally uses resources like Deployments, Services, ConfigMaps, Secrets and Storage resources. 
- Orchestration is more like Orchestra of a musical night. Each player plays different instrument, but conductor shall help to perform together. K8s coordinates application components to work together and ensure that the app runs properly with minimalistic failures. 

## How is it different from Docker?
- Docker is used to build and run the containers. K8s coordinates containers into clusters. Its coordination of multiple containers to work like a single unit. 
- Development teams need image building process(Dockers) and a system that manages the running workloads(K8s).  Developer uses Docker to build an image, push it to registry and Configure K8s to run that image. A k8s Node will help to do this work. 

### Features of K8s
1. Reliability and self healing: K8s notices that the running system does not match the requested state and will take correct action. K8s observes the resources, takes appropriate actions to ensure things are set to the desired state. 
2. Scalability: Horizontal Scaling and Vertical Scaling are required when more people use the application and one instance might not handle all. When the demand falls, the resources are shrinked. 
3. Portability and consistency:
4. Efficient Resource usage: K8s can place pods on nodes based on resource requests, available capacities and scheduling rules. Resources are planned to handle the scenarios and K8s ensures that the desired results are met. 
5. Faster and safe releases: K8s ensures updates happen to the application without breaking the existing system. 


### architecture. 
K8s architecture is made of Control Plane and one or more worker nodes. The control plane makes cluster level decisions. Worker nodes run the pods. 

- Control Plane: Its a group of K8s Components that manage the cluster. It recieves requests, store the cluster states and make scheduled decisions and runs the controllers. 

- API Server: Communication b/w the Customers/Clients with the k8s happen thru this APIs. Authenication and Authorizations to access the K8s will be done here. It is more like Reception desk. 

- ETCD: Data Storage in the form of key-value data store used by K8s to store the important cluster information. It works like primary database that stores all info about your cluster. Every object that U create - Pods, deployments, services will be saved inside Etcd. Communication happens thru APIs.

- Controllers: Controllers are more like loops that watch a resource and works more to move the real system towards the desired state. The Controller manager runs several builtin controllers. If any PODs fail, nodes disappear or use settings has changed, Controllers will come into action and ensures that the resource works properly. It uses even handlers where it constantly watches the resources. 


### Nodes, Kubelets and Container Runtimes. 
- Worker Node:
	- A Node is a machine, VM or an environment that runs the application pods. 
	- Apps need computing resources. The Control plane makes the decisions, and worker nodes provides the CPU, Memory, Storage and networking required. 
	- It internally runs a Kubelet and a Container runtime. The networking components allow Pods and services to communicate
- Kubelets : Agents that run on each node ensures that the Pods assigned to that node is running properly. It provides the status information of each Pod and Control Plane will use this as reference to handle the issues. It connects to a Centralized cluster management to the machines running that applications. 
- Container Runtime: This is the software used for running the applications in the node. This will help in download the required contents, images, creates the containers and manage their execution. 

### Pods
- The smallest deployment unit of K8s. It contains one ormore closely related containers that share the network identity and can storage volumes. Pods can schedule, monitor and manage as one unit. Containers that work closely could be placed together into one POD. It is usually creaeted using a Controller. Containers within the same POD can share POD resources like storage, networks and other resources. 
Our API will run on 2 PODs for better availability and capacity. 
- Usually one Main Application is contained in one POD and helper containers in it.

### ReplicaSets and Deployments:
- A Replicaset ensures that specified no of Matching pods are running. If an app needs multiple copies, creating each POD is time consuming, so we create replicas of the PODs based on the desired replica count. It helps in maintaining app capacity and availability. 
- Deployment is a K8s Resource used to manage the stateless application pods. It provides updates, replica managements and rollout history of the PODs.  When apps change over time, Teams need to change the images, settings and replica counts which is done by the Deployement.  It also handles Rollbacks and Rollouts. 

### Namespace
- In K8s, a namespace is a conceptional grouping of k8s resources inside a cluster. Many teams and apps can share the same cluster and without grouping them it will be difficult to organize the resources and apply the rules for it. Namespaces can be used to define roles, access controls and apply permissions to the same cluster with different grouping. 
- Namespaces are set at cluster level and Pods and nodes are cluster scoped. Kubectl will create a namespace called Taskmanager. 

----------------------------------------------------------------------------
# Jenkins
- Jenkins is an automation server that runs sequence of tasks when source code changes or a pipeline is started manually.
- Jenkins is a Java based web application that allows users to set the automation tools for CI/CD pipelines. 

### Software requirments
- Git and Github Account
- Docker Desktop
- Kubernetes
- Java JDK 8.0 or later.

### Installation of Jenkins
1. Install the Java Environment. Java 21 is recommended for Current Jenkins LTS
2. Install the supported JDK. 



--------------------------------------------------------------------------------------
# Cloud Computing 

## What is Cloud Computing?
- Cloud Computing is a way of obtaining computing Capbilities - servers, storages, databases, networks, Software platforms and analytics -> over the internet.
- Instead of purchasing and maintaining every physical server, an Org obtains these resources from a Cloud Provider and manage them thru' Web Console. Alternatively U could use CLI and APIs for refering them using customized programs. 
- Providers operate large data centers and will give the services to its customers. Customers need not know the physical location of those centers. Customers need not pay for the resources upfront and will pay to the provider on a use basis. 
- Customers can scale them as demand changes and pay according to the provider's pricing model. 

## Why Companies use Cloud Computing
- Reducce initial infrastructure investment
- Provision of resources in a fast manner. 
- Scale with demand for the services
- User management capabilities where an authorized user can get the services without any approvals. 
- Improve the geographical reach and resilience. 

## Traditional IT Infra vs. Cloud
| Dimension | Traditional  | Cloud Model |
|-----------| -------------| ------------|
| Hardware | Upfront purchase and owns it | Provider owns the data center equipment|
| Capacity | Planned and purchased in advance | Adjusted on demand. |
| Maintenance | Orgs maintain facilities and hardware | Provides Maintenance, responsibility varies|
| Deployment | Orgs will procure and install | Provisioned thru' Console, APIs and automation |
| Control | Orgs have complete control | Logical control, provider defines the boundaries |
| Cost | Upfront investment | Use based subscription and mixed pricing. |
| Scalability | Need time to purchase hardware.| User with permissions can resize, autoscale and manage service capabilities |

- NOTE: Neither model is automatically cheaper or costly. Its all scenario based and most of the time, a stable predicable work load makes sense with its own infrastructure, while variable workload needs cloud elasticity. Lot of things depend of use case basis. 

## Essential Cloud charecteristics
- On-demand self service.
- Broad network access
- Resource pooling
- Rapid elasticity
- Measused service. 

## Cloud Deployment models
| Model 	| Meaning	   | Typical usage|
|-----------| -------------| -------------|
| Public | Infra and services are provided by a cloud provider over shared provider facilties with customer isolation | Startups, web apps, analytics, dev environments|
| Private | Cloud infra is dedicated to one organization, on primises or hosted | Highly controlled environments with sp governence |
| Hybrid | Workloads or data are integrated across private and public cloud environments | Gradual migration, data locality, legacy integration |
| Community | Infra is shared b/w organizations with common requirements | Gov, education , healthcare or research communities |

## Cloud Terminology
| Term | Explanation |
|---|---|
| Region | A geographic area containing cloud infrastructure locations |
| Availability Zone (AZ) | An isolated location or failure domain within a region; exact provider terminology and design vary |
| Data centre | A physical facility containing computing, storage, power, and network equipment |
| Virtual machine (VM) | A software-defined computer with allocated CPU, memory, storage, and network interfaces |
| Instance | A provider's deployed compute resource, often a virtual machine |
| Object storage | Storage for objects addressed through keys or URLs, commonly used for files, backups, and static assets |
| Block storage | Disk-like storage attached to compute resources |
| Managed service | A service where the provider operates more of the underlying infrastructure |
| API | A defined interface through which software requests or manages a service |
| SLA | A service-level agreement describing provider commitments and measurement conditions |
| IAM | Identity and Access Management: identities, roles, permissions, and policies |
| Tag | A key-value label used to organize, govern, and allocate costs to resources |


## Major Cloud Vendors
### AWS(Amazon Web Services)
- Provides the computing, storage, Networking, databases, identity, Monitoring, App integrations, analytics and AI services. Users use AWS Console, web based UI and AWS CLI for interactions and AWS SDK for automation.

| Term | Explanation |
|------|-------------|
| Region | A geographic area containing cloud infrastructure locations |
| Availability Zone (AZ) | An isolated location or failure domain within a region; exact provider terminology and design vary |
| Data centre | A physical facility containing computing, storage, power, and network equipment |
| Virtual machine (VM) | A software-defined computer with allocated CPU, memory, storage, and network interfaces |
| Instance | A provider's deployed compute resource, often a virtual machine |
| Object storage | Storage for objects addressed through keys or URLs, commonly used for files, backups, and static assets |
| Block storage | Disk-like storage attached to compute resources |
| Managed service | A service where the provider operates more of the underlying infrastructure |
| API | A defined interface through which software requests or manages a service |
| SLA | A service-level agreement describing provider commitments and measurement conditions |
| IAM | Identity and Access Management: identities, roles, permissions, and policies |
| Tag | A key-value label used to organize, govern, and allocate costs to resources |
### Microsft Azure
### GcP (Google Cloud Platform)






















































