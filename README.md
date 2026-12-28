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















