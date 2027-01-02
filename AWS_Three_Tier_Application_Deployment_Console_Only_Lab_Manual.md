# AWS Three-Tier Application Deployment – Console-Only Lab Manual

**Training level:** Beginner (suitable for a 15-year-old learner with trainer guidance)  
**Application:** HTML + jQuery frontend, Flask REST API, MySQL database  
**Deployment method:** AWS Management Console + Windows File Explorer + MySQL Workbench GUI  
**Example AWS Region:** Asia Pacific (Mumbai), `ap-south-1`  
**CLI requirement:** None. This lab does not use AWS CLI, EB CLI, Docker CLI, or shell commands.

> **Important:** You already have an AWS account and an application. This manual starts at the AWS deployment stage. It does not explain AWS account creation or application development from scratch.

---

## 1. What you will deploy

You will deploy the three parts of your existing application independently:

| Application tier | AWS service | What you do |
|---|---|---|
| Frontend – HTML, CSS and jQuery | Amazon S3 | Upload your website files through the S3 console. |
| Website delivery and API routing | Amazon CloudFront | Configure the website and API paths through the CloudFront console. |
| Backend – Flask REST API | AWS Elastic Beanstalk | Upload a ZIP file containing your Flask application. |
| Database – MySQL | Amazon RDS for MySQL | Create and configure the database through the RDS console. |
| Database schema import | MySQL Workbench | Connect with a graphical database tool and import your existing `.sql` file. |
| Logs and monitoring | Amazon CloudWatch | View application logs and health information in the AWS console. |

### Why use Elastic Beanstalk instead of ECS for this exercise?

Elastic Beanstalk can deploy a Python application directly from a ZIP source bundle. You do not need to build a Docker image, push it to ECR, or create an ECS task definition. You upload your application through the browser and Elastic Beanstalk provisions the hosting environment.

Official AWS guide: [Deploying Python applications with Elastic Beanstalk](https://docs.aws.amazon.com/elasticbeanstalk/latest/dg/create-deploy-python-apps.html).

### What you will not need

- AWS CLI or EB CLI.
- Docker Desktop or Docker commands.
- Amazon ECR.
- AWS Session Manager Plugin.
- Terminal or PowerShell commands.

You will use Windows File Explorer to create the ZIP file, the AWS Console to deploy it, and MySQL Workbench to import the database script.

---

## 2. Understand the architecture

### 2.1 Request flow

```mermaid
flowchart TD
    B[Participant Browser<br/>HTML + jQuery]
    CF[Amazon CloudFront<br/>HTTPS entry point]
    S3[Amazon S3<br/>Private frontend bucket]
    EB[AWS Elastic Beanstalk<br/>Managed Python environment]
    FL[Flask REST API]
    RDS[(Amazon RDS for MySQL<br/>Private database)]
    CW[Amazon CloudWatch<br/>Logs and monitoring]

    B -->|Load website| CF
    CF -->|Default path /| S3
    B -->|AJAX calls to /api/*| CF
    CF -->|API path behavior| EB
    EB --> FL
    FL -->|SQL over TCP 3306| RDS
    EB --> CW
```

### 2.2 Network design

```mermaid
flowchart TB
    Internet((Internet)) --> CF[CloudFront HTTPS]
    CF --> S3[(Private S3 bucket<br/>Origin Access Control)]
    CF --> EB[Elastic Beanstalk environment<br/>HTTP origin for this demo]
    subgraph VPC[Default VPC or one VPC selected for the lab]
        EB --> API[Flask application on EC2]
        API -->|TCP 3306 allowed from API security group only| DB[(RDS MySQL<br/>Not publicly accessible after setup)]
    end
    WB[Trainer laptop<br/>MySQL Workbench] -.->|Temporary access from trainer public IP| DB
```

**Security rule:** The browser must never connect directly to MySQL. Only the Flask API is allowed to access the database. The temporary Workbench access is removed after the SQL script is imported.

### 2.3 How CloudFront routes requests

CloudFront will have two origins:

1. **S3 origin:** serves `index.html`, JavaScript, CSS and images.
2. **Elastic Beanstalk origin:** receives requests beginning with `/api/` and forwards them to Flask.

The frontend should call the API using a relative URL, for example:

```javascript
const API_BASE_URL = "/api";

// Example jQuery request
$.ajax({
    url: API_BASE_URL + "/tasks",
    method: "GET",
    success: function (result) {
        console.log(result);
    },
    error: function (xhr) {
        console.error("API error", xhr.responseText);
    }
});
```

Change `/tasks` to match the route in your own Flask application. Your API routes should begin with `/api/` for this CloudFront routing arrangement. If your API routes do not use `/api`, either add that prefix to the application or change the CloudFront path pattern to match your actual API routes.

---

## 3. Prepare your application files on Windows

Do this before opening the AWS Console.

### 3.1 Check your Flask project folder

Your Flask project should contain the Python files, dependency file, and any required templates or static resources. A simple example is:

```text
TaskManagerAPI/
    application.py
    app.py                  (your existing Flask code, if named app.py)
    requirements.txt
    Procfile
    other_modules/
```

Your actual folder may contain more files. Include every Python module, configuration file, template or resource that the API needs at runtime. Do not include your local Python virtual environment, `.venv`, `venv`, `.git`, cache folders, or local password files.

### 3.2 Make the Flask entry point discoverable

Elastic Beanstalk's Python platform looks for a WSGI callable named `application` by default. See [AWS Python platform documentation](https://docs.aws.amazon.com/elasticbeanstalk/latest/dg/create-deploy-python-container.html).

If your existing Flask file is `app.py` and it contains:

```python
app = Flask(__name__)
```

Create a new file named `application.py` in the same folder:

```python
# Elastic Beanstalk entry point.
# Change the import if your Flask module has a different name.
from app import app as application
```

If your existing code already defines `application = Flask(__name__)` in `application.py`, do not create this wrapper.

### 3.3 Check requirements.txt

Keep the dependencies already required by your application. For example, a Flask API using the raw MySQL Connector may need entries similar to:

```text
Flask
mysql-connector-python
gunicorn
```

Use the package names and versions that match your tested application. If your project uses other libraries, include them too. Elastic Beanstalk installs packages listed in `requirements.txt` during deployment.

### 3.4 Create a Procfile

Create a text file named exactly `Procfile` (no `.txt` extension) in the project root. Its contents should be:

```text
web: gunicorn --bind :8000 application:application
```

This tells Elastic Beanstalk to start Gunicorn and load the WSGI callable named `application` from `application.py`. Make sure `gunicorn` is listed in `requirements.txt`.

AWS reference: [Configuring the WSGI server with a Procfile](https://docs.aws.amazon.com/elasticbeanstalk/latest/dg/python-configuration-procfile.html).

### 3.5 Configure the Flask app to read database settings from environment variables

Do not hard-code the RDS endpoint or database password in the Python source code. Configure your database connection to read values from environment variables.

For a project using `mysql.connector`, the connection pattern is:

```python
import os
import mysql.connector


def get_db_connection():
    return mysql.connector.connect(
        host=os.environ["DB_HOST"],
        port=int(os.environ.get("DB_PORT", "3306")),
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"]
    )
```

Adapt this pattern to your existing connection helper. Do not replace your complete application with this small example; it only shows where the connection values come from.

### 3.6 Check that API endpoints use the /api prefix

Examples:

```python
@app.route("/api/health", methods=["GET"])
def health():
    return {"status": "ok"}

@app.route("/api/tasks", methods=["GET"])
def get_tasks():
    # Call your existing database/repository function here.
    ...
```

Use your real API routes and methods. The `/api/health` route is a useful simple health-check route if your application does not already have one.

### 3.7 Create the ZIP file using Windows File Explorer

1. Open the `TaskManagerAPI` project folder.
2. Select the application files and folders that belong at the root of the deployment package.
3. Do **not** select the parent `TaskManagerAPI` folder itself.
4. Right-click the selected files.
5. Select **Send to → Compressed (zipped) folder** (the exact wording can vary by Windows version).
6. Name the ZIP file `TaskManagerAPI.zip`.
7. Open the ZIP file and verify that `application.py`, `requirements.txt` and `Procfile` appear immediately at the top level.

Correct ZIP structure:

```text
TaskManagerAPI.zip
    application.py
    requirements.txt
    Procfile
    app.py
    other_modules/
```

Incorrect ZIP structure:

```text
TaskManagerAPI.zip
    TaskManagerAPI/
        application.py
        requirements.txt
        Procfile
```

Elastic Beanstalk source bundles must be ZIP files, must not contain an extra parent directory at the top level, and must be no larger than 500 MB. See [AWS source bundle requirements](https://docs.aws.amazon.com/elasticbeanstalk/latest/dg/applications-sourcebundle.html).

### 3.8 Prepare your frontend files

Your frontend may look like:

```text
TaskManagerUI/
    index.html
    css/
        styles.css
    js/
        app.js
    images/
```

Before uploading, update the jQuery API calls to use relative URLs such as `/api/tasks`, `/api/tasks/123`, and `/api/health`. Do not place MySQL credentials in JavaScript or HTML.

---

## 4. Create the MySQL database using the RDS Console

### 4.1 Open the RDS console

1. Sign in to the AWS Management Console.
2. Set the Region selector to **Asia Pacific (Mumbai) – ap-south-1** (or use the same Region for all services).
3. Open [Amazon RDS Console](https://console.aws.amazon.com/rds/home).
4. Select **Databases** from the navigation pane.
5. Select **Create database**.

### 4.2 Choose the database engine

1. Choose **Standard create**.
2. Under Engine options, select **MySQL**.
3. Select a MySQL engine version compatible with your existing application and MySQL script. Use the version you tested locally where practical.
4. Choose a development/test template for this training environment.

### 4.3 Configure the DB instance

Use settings similar to these. Options shown in the console may vary by Region and account:

| Setting | Demo value |
|---|---|
| DB instance identifier | `taskmanager-mysql-demo` |
| Master username | `dbadmin` or another non-default name |
| Credentials | Strong unique password; save it securely |
| DB instance class | A small burstable class suitable for a demo, such as `db.t3.micro` if offered |
| Storage | General Purpose SSD; a small allocation such as 20 GiB |
| Multi-AZ | Disabled for this low-cost demonstration |
| Initial database name | `taskmanager` if the create form offers this field |

Do not reuse your AWS account password as the database password. Do not include real customer or sensitive data in a training environment.

### 4.4 Configure connectivity for the temporary SQL import

For the initial import, MySQL Workbench on your laptop must be able to connect to the database. The simplest console-only method is to temporarily permit access from your current public IP address.

1. In Connectivity, select the VPC you will also use for Elastic Beanstalk. For a basic lab, the default VPC is acceptable if it is available and configured in your Region.
2. Choose a DB subnet group that spans the required Availability Zones.
3. For the first import only, set **Public access** to **Yes**.
4. Create or select a security group named `taskmanager-rds-sg`.
5. Finish creating the DB instance.

**Security warning:** Public accessibility does not by itself make a database reachable; the security group must also permit traffic. Nevertheless, this is a temporary training convenience. We will remove the trainer's public-IP rule and turn off public accessibility after importing the SQL script.

AWS reference: [Creating an RDS DB instance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_CreateDBInstance.html).

### 4.5 Add a temporary MySQL security-group rule

1. Open the [EC2 Console – Security Groups](https://console.aws.amazon.com/ec2/home#SecurityGroups).
2. Find and select `taskmanager-rds-sg`.
3. Open **Inbound rules** and choose **Edit inbound rules**.
4. Add a rule:
   - Type: **MySQL/Aurora**
   - Protocol: TCP
   - Port: `3306`
   - Source: **My IP** (or your current public IPv4 address with `/32`).
5. Save the rule.

Never use `0.0.0.0/0` as the MySQL source. That would allow connections from anywhere on the Internet.

### 4.6 Record the database endpoint

1. Return to the RDS console.
2. Select `taskmanager-mysql-demo`.
3. Under **Connectivity & security**, copy the **Endpoint** and note the port (normally `3306`).
4. Keep the endpoint for the Elastic Beanstalk configuration later.

The endpoint is a DNS hostname, not a URL. Do not add `https://` or `http://` to it.

---

## 5. Import your existing SQL file using MySQL Workbench (GUI only)

This section does not use a command prompt or database command-line client.

### 5.1 Install or open MySQL Workbench

If it is not installed, obtain it from the [official MySQL Workbench download page](https://dev.mysql.com/downloads/workbench/). Open MySQL Workbench on your Windows laptop.

### 5.2 Create a connection to RDS

1. On the MySQL Workbench home screen, select the **+** beside MySQL Connections.
2. Connection Name: `AWS TaskManager RDS`.
3. Connection Method: Standard TCP/IP.
4. Hostname: paste the RDS endpoint recorded in Step 4.6.
5. Port: `3306`.
6. Username: enter the RDS master username you configured.
7. Select **Store in Vault** (or the password storage option available in your version) and enter the database password.
8. Select **Test Connection**.
9. If successful, save and open the connection.

If the test fails, check that the RDS instance is Available, Public access is temporarily enabled, the security-group rule uses your current public IP, and the endpoint and password are correct.

### 5.3 Create the application database if needed

If you did not specify an initial database name during RDS creation and your SQL file does not create it, use the Workbench SQL editor to create it:

```sql
CREATE DATABASE IF NOT EXISTS taskmanager;
```

Select the database from the Schemas panel after it appears.

### 5.4 Import the SQL script

Use the method that matches your file:

**Option A – SQL script file**

1. In MySQL Workbench, choose **File → Open SQL Script**.
2. Browse to your existing `.sql` file and open it.
3. Review the script to confirm it targets the intended schema (`taskmanager`).
4. If the script does not select the schema, select `taskmanager` in the Schemas panel or add the appropriate `USE taskmanager;` statement at the start of the script.
5. Select the lightning-bolt **Execute** button to run the script.
6. Review the Action Output panel for errors.
7. Refresh the Schemas panel and confirm that your tables appear.

**Option B – Workbench dump import**

1. Choose **Server → Data Import**.
2. Select **Import from Self-Contained File**.
3. Browse to the `.sql` dump file.
4. Choose `taskmanager` as the Default Target Schema if appropriate.
5. Select **Start Import**.
6. Review the import log and confirm that the tables appear under the Schemas panel.

Menu names can vary slightly by Workbench version. If the script contains multiple schemas or destructive statements such as `DROP DATABASE`, inspect it before execution.

### 5.5 Create a separate application database user

The Flask application should not connect using the RDS master account. In the Workbench SQL editor, create a separate user for the application. Replace the sample password with a strong unique password:

```sql
CREATE USER 'taskapp'@'%' IDENTIFIED BY 'Replace-With-A-Strong-Unique-Password';

GRANT SELECT, INSERT, UPDATE, DELETE
ON taskmanager.* TO 'taskapp'@'%';

FLUSH PRIVILEGES;
```

If your application must create or alter tables at runtime, additional permissions may be required. Prefer to perform schema changes during controlled administration rather than giving the runtime application unnecessary privileges.

Keep the `taskapp` username and password for the Elastic Beanstalk environment settings. Do not paste them into frontend JavaScript.

### 5.6 Remove temporary public database access

After the schema and sample data have been imported:

1. Open EC2 → Security Groups.
2. Select `taskmanager-rds-sg`.
3. Edit inbound rules.
4. Remove the temporary MySQL/Aurora rule whose source is your public IP.
5. Save the rules.
6. Leave the database inaccessible from the public Internet until the Elastic Beanstalk security-group rule is added in Step 7.

After the API has been connected and tested, return to RDS → Databases → select your DB → **Modify** and set **Public access** to **No**. Apply the change as appropriate for the demo window. A modification can cause a brief connectivity interruption.

---

## 6. Deploy the Flask API using the Elastic Beanstalk Console

### 6.1 Open Elastic Beanstalk

1. Open [AWS Elastic Beanstalk Console](https://console.aws.amazon.com/elasticbeanstalk/home).
2. Confirm you are in the same Region as RDS (for example, `ap-south-1`).
3. Select **Create application**.

### 6.2 Configure the application

1. Application name: `TaskManagerAPI`.
2. Environment tier: **Web server environment**.
3. Platform: **Python**.
4. Platform branch: choose a currently supported Python branch compatible with the Python version and dependencies used by your application. Prefer a branch that matches the version you tested locally.
5. Platform version: choose the recommended version offered by the console.
6. Application code: choose **Upload your code**.
7. Select **Local file**, then **Choose file**.
8. Select `TaskManagerAPI.zip` created in Step 3.7.
9. Version label: `taskmanager-api-v1`.

### 6.3 Select an environment preset

For the first instructor-led demonstration, select a **Single instance** preset if available. It is easier and generally less expensive than a load-balanced environment. It is suitable for a small class demo, not a high-availability production service.

For a larger audience or a production-like workshop, choose a load-balanced environment and configure scaling. The underlying AWS resources cost more.

### 6.4 Configure service access and networking

1. In the service access section, select an existing Elastic Beanstalk service role if one is already configured for your account, or allow the console workflow to create/select the required service role.
2. Select an EC2 instance profile with the permissions Elastic Beanstalk requires to manage the application and send logs.
3. Under Networking, select the same VPC used by RDS.
4. For a single-instance demonstration, select a public subnet for the Elastic Beanstalk EC2 instance so that CloudFront can reach the environment origin.
5. Do not select the RDS database security group as the application's security group.
6. Review the remaining settings and choose **Create environment**.

Wait until the environment health is **Green** and the environment status is **Ready/Ok**. This can take several minutes. The console displays events while resources are being created.

AWS reference: [Create an Elastic Beanstalk environment](https://docs.aws.amazon.com/elasticbeanstalk/latest/dg/environments-create-wizard.html).

### 6.5 Record the Elastic Beanstalk URL and security group

1. Open the new environment overview page.
2. Copy the environment URL shown near the top. It will look similar to `http://your-environment.region.elasticbeanstalk.com`.
3. Record the hostname without `http://`; you will use it as the CloudFront custom origin.
4. Open the environment's **Configuration** page and locate the EC2 instance/security-group information. Alternatively, open EC2 → Instances, select the environment instance, and inspect its Security tab.
5. Record the security group attached to the Elastic Beanstalk EC2 instance. Call it the **API security group** in the remaining steps.

### 6.6 Allow the Flask API to connect to RDS

1. Open EC2 → Security Groups.
2. Select `taskmanager-rds-sg`.
3. Choose **Inbound rules → Edit inbound rules**.
4. Add a rule:
   - Type: MySQL/Aurora
   - Protocol: TCP
   - Port: `3306`
   - Source: select the **API security group** recorded in Step 6.5 (do not enter a public IP address).
5. Save the rule.

This rule permits the Flask environment to connect to MySQL. It does not expose MySQL to the general Internet. AWS explains this security-group pattern in [Using Elastic Beanstalk with Amazon RDS](https://docs.aws.amazon.com/elasticbeanstalk/latest/dg/AWSHowTo.RDS.html).

### 6.7 Configure the database connection settings in Elastic Beanstalk

1. Open Elastic Beanstalk → Environments → `TaskManagerAPI` environment.
2. Choose **Configuration**.
3. Find **Updates, monitoring, and logging** or the software/environment properties section shown for your platform version.
4. Choose **Edit**.
5. Under Environment properties, add the following keys and values:

| Key | Value |
|---|---|
| `DB_HOST` | RDS endpoint copied in Step 4.6, without a protocol prefix |
| `DB_PORT` | `3306` |
| `DB_NAME` | `taskmanager` |
| `DB_USER` | `taskapp` |
| `DB_PASSWORD` | Password created for `taskapp` in Step 5.5 |
| `FLASK_DEBUG` | `0` |

6. Save the changes. Elastic Beanstalk may update or restart the environment.
7. Wait until the environment returns to Green/Ready.

**Demo credential note:** Environment properties are convenient for this beginner lab, but anyone with sufficient Elastic Beanstalk configuration permissions may be able to view them. For production, store credentials in AWS Secrets Manager or Systems Manager Parameter Store and grant the EC2 instance role permission to retrieve them. Never commit credentials to Git or include them in the ZIP file.

AWS reference: [Environment properties and software settings](https://docs.aws.amazon.com/elasticbeanstalk/latest/dg/environments-cfg-softwaresettings.html).

### 6.8 Test the API before configuring the frontend

Open a new browser tab and test an existing API endpoint using the Elastic Beanstalk environment URL. For example:

```text
http://your-environment.region.elasticbeanstalk.com/api/health
```

Use the actual environment hostname. Expected example response:

```json
{
  "status": "ok"
}
```

If your application does not provide a health route, test a safe GET endpoint that already exists. Do not use a destructive POST, PUT or DELETE endpoint just to test connectivity.

---

## 7. Upload the frontend to Amazon S3

### 7.1 Create the frontend bucket

1. Open [Amazon S3 Console](https://console.aws.amazon.com/s3/home).
2. Choose **Create bucket**.
3. Bucket name: use a globally unique lowercase name, for example `taskmanager-ui-demo-<unique-suffix>`.
4. Region: use the same Region as the other resources.
5. Keep **Block all public access** enabled.
6. Keep the default encryption setting enabled.
7. Choose **Create bucket**.

This lab uses CloudFront Origin Access Control (OAC), so the frontend bucket can remain private. Do not enable public read access and do not disable Block Public Access for this design.

### 7.2 Upload frontend files

1. Open the bucket.
2. Select **Upload**.
3. Choose **Add files** and **Add folder** as needed.
4. Select `index.html`, JavaScript, CSS, images and other frontend assets from your local `TaskManagerUI` folder.
5. Choose **Upload**.
6. Confirm that `index.html` appears at the bucket root.

AWS reference: [Upload objects using the S3 console](https://docs.aws.amazon.com/AmazonS3/latest/userguide/GetStartedWithS3.html).

Do not enable the S3 static website endpoint for this OAC design. CloudFront will read the private S3 bucket through its S3 origin.

---

## 8. Create CloudFront and route API requests to Flask

### 8.1 Create a CloudFront distribution for S3

1. Open [Amazon CloudFront Console](https://console.aws.amazon.com/cloudfront/v4/home).
2. Choose **Create distribution**.
3. Give the distribution a name such as `TaskManagerDemo` if prompted.
4. Select **Amazon S3** as the origin type.
5. Browse and select the private S3 bucket created in Step 7.1.
6. For Origin access, select **Origin access control settings (recommended)**.
7. Create a new Origin Access Control if required and use the recommended signing settings.
8. Select the option that allows CloudFront to access the private S3 bucket. If the console offers to update the bucket policy, accept it.
9. Set Default root object to `index.html`.
10. Set Viewer protocol policy to **Redirect HTTP to HTTPS**.
11. Create the distribution.

AWS reference: [Create a CloudFront distribution with an S3 origin and OAC](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/GettingStarted.SimpleDistribution.html).

### 8.2 Add the Elastic Beanstalk backend as a second origin

Wait for the distribution to finish deploying. Then:

1. Open the CloudFront distribution.
2. Select the **Origins** tab.
3. Choose **Create origin**.
4. For Origin domain, enter the Elastic Beanstalk environment hostname recorded in Step 6.5. Do not include `http://`.
5. Choose a custom HTTP origin if CloudFront asks for an origin type.
6. Set the origin protocol policy to **HTTP only**, port `80`, for this demo configuration.
7. Give the origin a clear name such as `TaskManager-API-Origin`.
8. Create the origin.

**Security limitation of this demo:** Browser-to-CloudFront traffic uses HTTPS, but CloudFront-to-Elastic-Beanstalk traffic uses HTTP in this beginner configuration. Do not send sensitive credentials or confidential data through this HTTP origin. For production, configure a trusted TLS certificate on the backend load balancer and set the CloudFront origin protocol policy to HTTPS only.

### 8.3 Create a behavior for `/api/*`

1. In the distribution, open the **Behaviors** tab.
2. Choose **Create behavior**.
3. Path pattern: `/api/*`.
4. Origin: select `TaskManager-API-Origin`.
5. Viewer protocol policy: **Redirect HTTP to HTTPS**.
6. Allowed HTTP methods: select all methods required by the API. For a CRUD API, choose GET, HEAD, OPTIONS, PUT, POST, PATCH and DELETE.
7. Cache policy: select **CachingDisabled** for API calls. API responses should not be cached by default in this lab.
8. Origin request policy: select **AllViewerExceptHostHeader** so the necessary query strings, cookies and viewer headers are forwarded without forwarding the CloudFront viewer Host header to the Elastic Beanstalk origin.
9. Save the behavior.
10. Ensure the default behavior still uses the S3 origin.

The path pattern must match the API route prefix used by your Flask application. If your app uses `/tasks` rather than `/api/tasks`, update either the Flask routes or the CloudFront behavior pattern so that they match.

### 8.4 Record the CloudFront domain name

1. Open the CloudFront distribution's General tab.
2. Copy the **Distribution domain name**. It will look like `dxxxxxxxxxxxxx.cloudfront.net`.
3. Open the website using:

```text
https://dxxxxxxxxxxxxx.cloudfront.net
```

CloudFront may take several minutes to deploy configuration changes. Wait until the distribution status shows **Deployed**.

### 8.5 Verify API routing through CloudFront

Open this URL in a browser, replacing the sample domain with your distribution domain:

```text
https://dxxxxxxxxxxxxx.cloudfront.net/api/health
```

Expected example response:

```json
{
  "status": "ok"
}
```

This confirms the browser can reach the Flask API through CloudFront. The browser does not need to know the Elastic Beanstalk hostname.

---

## 9. Run the complete application demonstration

### 9.1 Open the frontend

Open the CloudFront HTTPS domain in the browser:

```text
https://dxxxxxxxxxxxxx.cloudfront.net
```

The browser should download `index.html`, JavaScript, CSS and images from the S3 origin through CloudFront.

### 9.2 Test the frontend-to-API call

1. Open the website.
2. Open browser Developer Tools (press F12 in most browsers).
3. Select the Network tab.
4. Perform an action in the application that retrieves data.
5. Find the request to `/api/...`.
6. Confirm that the request uses the CloudFront domain and returns the expected HTTP status, usually `200` for a successful GET.

Because the frontend calls a relative `/api/...` URL on the same CloudFront domain, the browser sees a same-origin request. This avoids the normal cross-origin browser restriction for this architecture. Do not use `Access-Control-Allow-Origin: *` as a substitute for correct routing.

### 9.3 Test CRUD operations

Use your application screens to test the operations your API supports:

| Test | Action | Expected result |
|---|---|---|
| Read | Open the task/employee list | Existing database rows are displayed. |
| Create | Add a sample record | The API returns success and the new row appears. |
| Update | Edit the sample record | The updated values appear after refresh. |
| Delete | Delete the sample record | The record disappears from the list. |

Use only demonstration data. Confirm each operation in the browser Network tab and, if needed, in MySQL Workbench.

---

## 10. View application logs and troubleshoot

### 10.1 Elastic Beanstalk health

1. Open Elastic Beanstalk → Environments.
2. Select the `TaskManagerAPI` environment.
3. Check the environment health and recent Events.
4. If health is Yellow or Red, read the newest event first.

### 10.2 Download logs through the console

1. Open the Elastic Beanstalk environment.
2. Choose **Logs**.
3. Request **Last 100 lines** or **Full logs**, depending on what is available.
4. Download and inspect the log bundle in Windows File Explorer.

You can also enable CloudWatch Logs streaming from the environment's configuration page if you want ongoing log retention and monitoring.

### 10.3 Common problems

| Symptom | Likely cause | What to check |
|---|---|---|
| Environment fails to become Green | ZIP structure or Python startup problem | ZIP root, `application.py`, WSGI callable, `Procfile`, requirements and Elastic Beanstalk Events. |
| `ModuleNotFoundError` | A dependency or project module is missing | Add the package to `requirements.txt` or include the missing Python file in the ZIP; upload a new version. |
| API returns 502 or 504 | Flask process did not start or the backend did not respond | Procfile, application logs, database connection timeout and environment health. |
| API returns 500 | Python exception or database error | Elastic Beanstalk logs; check endpoint, schema, SQL, table/column names and connector version. |
| API cannot connect to MySQL | Security group or database configuration | RDS inbound TCP 3306 source must be the API security group; confirm endpoint, DB name and credentials. |
| MySQL Workbench cannot connect | Temporary public access or IP rule is wrong | Confirm public access is temporarily enabled, port is 3306 and your current IP is allowed. |
| Website shows AccessDenied | CloudFront OAC or bucket policy is incorrect | Confirm OAC is attached and the S3 bucket policy permits the distribution. |
| Frontend loads but API returns 403/404 | CloudFront behavior does not match the API route | Check `/api/*`, selected origin, allowed methods and the Flask route prefix. |
| Frontend displays old JavaScript | CloudFront cached older objects | Create a CloudFront invalidation for `/*` after uploading updated files. |
| API works directly but not through CloudFront | Incorrect behavior or origin request policy | Confirm API origin, `/api/*` behavior, CachingDisabled and AllViewerExceptHostHeader. |

### 10.4 Upload a new Flask API version without CLI

1. Make your changes in the local project folder.
2. Recreate the ZIP with the same correct root structure.
3. Open Elastic Beanstalk → Environments → `TaskManagerAPI`.
4. Choose **Upload and deploy**.
5. Select the new ZIP file.
6. Enter a new version label such as `taskmanager-api-v2`.
7. Choose **Deploy**.
8. Wait for the environment to return to Green.

AWS reference: [Deploying a new application version from the console](https://docs.aws.amazon.com/elasticbeanstalk/latest/dg/using-features.deploy-existing-version.html).

### 10.5 Upload updated frontend files without CLI

1. Open the S3 bucket.
2. Choose **Upload** and upload the changed files, replacing the previous objects where appropriate.
3. Open CloudFront → your distribution → **Invalidations**.
4. Choose **Create invalidation**.
5. Enter `/*` as the path and create the invalidation.
6. Wait for invalidation to complete, then refresh the website.

---

## 11. Security checklist before the workshop finishes

- [ ] RDS security group allows TCP 3306 only from the Flask API security group.
- [ ] The temporary trainer public-IP rule has been removed from the RDS security group.
- [ ] RDS Public access is set to **No** after SQL import.
- [ ] The S3 bucket has Block Public Access enabled.
- [ ] CloudFront uses OAC to read the private S3 bucket.
- [ ] The database password is not present in HTML, JavaScript, or the ZIP file.
- [ ] Flask debug mode is disabled.
- [ ] The application uses a separate database account rather than the RDS master account.
- [ ] The demo uses test data rather than real personal or confidential data.
- [ ] The CloudFront-to-Elastic-Beanstalk HTTP origin limitation is understood; do not use this demo arrangement for sensitive production traffic.

---

## 12. Clean up AWS resources after the demonstration

AWS resources can continue to incur charges while they exist. Clean up the demo when it is no longer required. Follow this order so that resources are not blocked by dependencies.

1. **Elastic Beanstalk:** Open the environment, choose Actions → Terminate environment, and confirm. This terminates the environment's underlying EC2 resources.
2. **CloudFront:** Disable the distribution, wait until the status is Deployed, and then delete it. CloudFront may require you to remove or disable associated settings first.
3. **RDS:** Create a final snapshot only if you need to keep the data. Otherwise, delete the DB instance and decide whether to keep or delete automated backups.
4. **S3:** Empty the frontend bucket and delete it if it is no longer required.
5. **Security groups:** After dependent resources are removed, inspect and delete only the demo security groups that are no longer in use.
6. **Secrets:** Remove any temporary copies of passwords from notes or files and rotate credentials if they were shared during the demonstration.

Always verify the deletion in each service console. Do not delete shared VPCs, security groups, roles or other resources that belong to a different application.

---

## 13. Trainer's demonstration sequence

A simple live demonstration can follow this order:

| No. | Demonstration | What participants should observe |
|---:|---|---|
| 1 | Show the three local application folders | Frontend, Flask API and SQL script are independent. |
| 2 | Create the RDS MySQL instance | The managed database is provisioned in AWS. |
| 3 | Connect using MySQL Workbench | A desktop GUI can administer a cloud database without a command-line client. |
| 4 | Import the SQL file and inspect tables | The existing schema is now in RDS. |
| 5 | Remove the temporary public database rule | The database is no longer open to the trainer's laptop. |
| 6 | Upload the API ZIP to Elastic Beanstalk | AWS deploys Flask without Docker or CLI. |
| 7 | Configure the API's DB environment properties | The API knows where MySQL is and how to authenticate. |
| 8 | Add the API security group to the RDS rule | Only the application environment can connect to the database. |
| 9 | Upload HTML/jQuery files to S3 | The static frontend is hosted in AWS. |
| 10 | Create CloudFront origins and `/api/*` behavior | One HTTPS entry point serves the frontend and routes API calls. |
| 11 | Run create, read, update and delete operations | Participants see the complete three-tier application working. |
| 12 | Inspect logs and clean up | Participants learn basic operations and cost awareness. |

### Expected final result

Participants open one URL:

```text
https://dxxxxxxxxxxxxx.cloudfront.net
```

They can use the HTML/jQuery frontend. The frontend sends requests to `/api/...`; CloudFront forwards these requests to the Flask API running in Elastic Beanstalk; Flask accesses MySQL in RDS. The browser never receives database credentials and never connects directly to MySQL.

---

## 14. Official AWS and tool documentation

- [Elastic Beanstalk – Python platform](https://docs.aws.amazon.com/elasticbeanstalk/latest/dg/create-deploy-python-container.html)
- [Elastic Beanstalk – source bundle requirements](https://docs.aws.amazon.com/elasticbeanstalk/latest/dg/applications-sourcebundle.html)
- [Elastic Beanstalk – console upload and deploy](https://docs.aws.amazon.com/elasticbeanstalk/latest/dg/using-features.deploy-existing-version.html)
- [Elastic Beanstalk – environment properties](https://docs.aws.amazon.com/elasticbeanstalk/latest/dg/environments-cfg-softwaresettings.html)
- [Elastic Beanstalk – using RDS with an external database](https://docs.aws.amazon.com/elasticbeanstalk/latest/dg/AWSHowTo.RDS.html)
- [Amazon RDS – create a DB instance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_CreateDBInstance.html)
- [Amazon S3 – upload objects](https://docs.aws.amazon.com/AmazonS3/latest/userguide/GetStartedWithS3.html)
- [CloudFront – create a distribution with S3 and OAC](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/GettingStarted.SimpleDistribution.html)
- [CloudFront – create a distribution](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/distribution-web-creating-console.html)
- [MySQL Workbench – official downloads](https://dev.mysql.com/downloads/workbench/)

---

**End of console-only lab manual.**
