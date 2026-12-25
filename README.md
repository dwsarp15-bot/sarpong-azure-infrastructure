# Sarpong Ltd - Azure Cloud Infrastructure and Sales Management System


## 1. Project Overview

### Situation

Sarpong Ltd is a small business that previously managed its customers, products and sales using Excel spreadsheets and paper records. This approach made centralised record management, accessibility and business operations more difficult.

### Task

I set out to design and build a cost effective, cloud hosted Sales Management System that would centralise business records, provide browser based access and establish a reliable Azure infrastructure to support the application.

### Action

I developed the application and provisioned its Azure hosting infrastructure using Terraform. I implemented Microsoft Entra ID authentication to manage secure access and introduced Docker containerisation, local Kubernetes deployment, Ansible automation and GitHub Actions for automated container publishing and deployment.

I also focused on infrastructure security, troubleshooting, operational monitoring and cost control throughout the project.

### Result

The Azure hosted application is deployed and operational, providing a centralised system for managing customers, products and sales. I also completed practical demonstrations of Docker, Kubernetes and Ansible, alongside automated deployment workflows using GitHub Actions.

The project gave me hands on experience in designing, implementing and managing cloud infrastructure, identity and access management, containerisation, automation and deployment, while keeping infrastructure costs low.

**Project status:** Azure application deployed and operational. Docker, GitHub Actions, local Kubernetes and Ansible demonstrations completed.
The project was built in stages, keeping infrastructure costs low while developing practical skills.

## 2. Business Problem

Sarpong Ltd needed a better way to manage its daily sales activities.

The previous approach relied on spreadsheets and paper records, which created several challenges:

1. Customer and sales information was stored in different places.
2. Employees had to update records manually.
3. Producing sales reports took time.
4. Managing employee access was difficult.
5. Finding and maintaining accurate business records was becoming increasingly difficult.

The objective was to create one central system that employees could access through a web browser.

## 3. Proposed Solution

I developed a Sales Management System using Python and Streamlit.

The application has two main user roles.

**Administrator**

1. Manage employee accounts.
2. Control user administration.
3. Manage access through Microsoft Entra ID.

**Sales Employee**

1. Manage customer records.
2. Add and manage products.
3. Record sales transactions.
4. View sales information.

The application uses SQLite for its initial database and Microsoft Entra ID for employee authentication.

Azure App Service provides the hosting environment.

## 4. Azure Architecture and Design

The initial infrastructure was designed around a small Azure environment that could support the application without unnecessary hosting costs.

![Sarpong Ltd Azure Cloud and DevOps Network Architecture](docs/images/sarpong-network-coordination.png)


### Azure Architecture and Design

The Sarpong Ltd project brings together Azure infrastructure, application hosting, identity management and DevOps tools to demonstrate how a business application can be deployed, managed and maintained in a modern cloud environment.

The architecture combines three main areas: Microsoft Azure, GitHub and CI/CD, and a local DevOps environment running on Windows with WSL2 Ubuntu. Each has a different purpose, but together they demonstrate the main stages involved in managing an application and its supporting infrastructure, from provisioning and development through to deployment, monitoring and maintenance.

### Microsoft Azure Infrastructure

The production application is hosted in Microsoft Azure within the resource group `rg-sarpong-learning`. Terraform was used to provision the resource group, App Service Plan and Linux Web App.

The application is built with Python and Streamlit and runs on Azure App Service using the Free F1 service plan in Central India. Users access the sales management system through a web browser over HTTPS.

Microsoft Entra ID handles authentication and provides separate Admin and Sales roles. The App Service managed identity is used for authorised Microsoft Graph operations, including employee account management.

The application stores customer, product and sales records in an SQLite database. Azure App Service metrics and application logs provide visibility into resource usage and application activity. I also configured a monthly Azure budget of £5, with alerts at 50%, 80% and 100%, to keep cloud spending under control.

### GitHub and CI/CD

GitHub is used to manage the project source code, Terraform files, Docker configuration, Kubernetes manifests, Ansible playbooks and documentation. It also provides a history of changes through Git version control.

GitHub Actions introduces automation into the development and deployment process. The workflow connects changes in the repository with application build and delivery activities. Docker images can be published to GitHub Container Registry (GHCR), providing a central location for storing container images.

The project also incorporates Azure OpenID Connect (OIDC) authentication, allowing GitHub Actions to authenticate with Azure without relying on long lived client secrets. This provides the foundation for a more secure automated deployment process.

### Terraform and Ansible

Terraform and Ansible are used for two different but related infrastructure tasks.

Terraform manages the Azure infrastructure through code, making it possible to define, provision and maintain resources consistently rather than creating everything manually through the Azure Portal.

Ansible is used in the local Ubuntu environment to demonstrate configuration management. The playbooks automate tasks such as managing packages, configuring services and checking system configuration.

Together, these tools demonstrate how infrastructure can be provisioned and systems configured in a repeatable way.

### Docker and Kubernetes

Docker is used to package the Python and Streamlit application into a container, including its required dependencies. Docker Compose provides a consistent way to run the application locally and manage its configuration, port mapping and persistent data.

Kubernetes takes this further by demonstrating how containerised applications can be managed within a cluster. I used Minikube on my local Windows and WSL2 Ubuntu environment to deploy the application and practise managing pods, replicas, services and persistent storage.

I also tested Kubernetes self healing by deleting a running application pod and observing Kubernetes automatically create a replacement to maintain the desired number of replicas.

This provides practical experience with container orchestration without the additional cost of deploying Azure Kubernetes Service (AKS).

### How the Architecture Works Together

The different technologies form part of one infrastructure and application management process. Terraform provisions the Azure environment, while Azure App Service hosts the application. Microsoft Entra ID manages user authentication, and Azure monitoring provides visibility into application performance and resource consumption.

GitHub maintains the project code and configuration, while GitHub Actions provides the automation for building and delivering application changes. Docker packages the application, and GHCR stores its container images. Kubernetes demonstrates how those containers can be managed, while Ansible automates system configuration.

This combination has allowed me to gain practical experience across cloud infrastructure, identity and access management, automation, containerisation, orchestration and application deployment.

### Future Improvements

The project is designed to grow as I develop my Azure infrastructure and DevOps skills. Future improvements include Azure Virtual Network integration, Network Security Groups, Key Vault, Azure SQL Database and Azure Kubernetes Service.

These components are planned enhancements and have not yet been deployed. My current focus has been to build a working Azure hosted application, demonstrate the supporting infrastructure and gain practical experience with the tools used to manage modern cloud environments.








### Architecture Diagram



The diagram illustrates the overall architecture and proposed supporting services.

Some services shown in the conceptual design, including Azure SQL Database, Key Vault, Application Insights and Log Analytics, remain future improvements. They have not been deployed.

### Application Architecture

The application follows this general flow:

```text
Employees and Administrators
             |
             |
         Web Browser
             |
             |
       HTTPS Connection
             |
             |
      Microsoft Entra ID
        Authentication
             |
             |
       Azure App Service
          Linux Web App
             |
             |
       Python and Streamlit
             |
             |
        SQLite Database
             |
             |
     Customers, Products
          and Sales
```

### Deployed Azure Resources

**Resource Group**

`rg-sarpong-learning`

Provides a central location for managing the project's Azure resources.

**App Service Plan**

`asp-sarpong-learning`

Configuration:

1. Operating system: Linux
2. Pricing tier: F1 Free
3. Worker instances: 1

**Azure Web App**

Application name: `sarpong-sales-app-ghana-2026`

Application URL:

[https://sarpong-sales-app-ghana-2026.azurewebsites.net](https://sarpong-sales-app-ghana-2026.azurewebsites.net)

Configuration:

1. Runtime: Python 3.14
2. Framework: Streamlit
3. Hosting: Azure Linux App Service
4. HTTPS only: Enabled
5. Minimum TLS version: 1.2
6. Managed Identity: Enabled

The application was successfully deployed and tested through its public HTTPS endpoint.

## 5. Infrastructure as Code Using Terraform

I used Terraform to provision and manage the Azure hosting environment.

This allowed me to define infrastructure through configuration files rather than depending entirely on manual configuration through the Azure Portal.

The Terraform implementation covers:

1. Azure provider configuration.
2. Resource Group creation.
3. Linux App Service Plan creation.
4. Linux Web App creation.
5. Application configuration.
6. System assigned Managed Identity.
7. Terraform planning and deployment.
8. Verification of deployed resources through Terraform state.

The main Terraform files include:

1. `main.tf`
2. `app_service.tf`
3. `variables.tf`
4. `outputs.tf`

The deployed Terraform state confirms the Resource Group, App Service Plan and Linux Web App.

Terraform configuration is maintained in GitHub to support version control and future infrastructure improvements.

## 6. Microsoft Entra ID and Application Security

I implemented Microsoft Entra ID authentication to control access to the Sales Management System.

Users are redirected to Microsoft sign in before accessing the application.

Two application roles were configured:

1. Admin
2. Sales

The application uses the authenticated identity information provided by Azure App Service to determine the user's role.

Administrators can create and manage employee accounts through the application using Microsoft Graph integration.

A system assigned Managed Identity was enabled on the Web App to provide an Azure managed identity for supported service integrations.

Additional security settings include:

1. HTTPS only access.
2. TLS 1.2 minimum.
3. FTPS disabled.
4. Basic FTP and WebDeploy authentication disabled.
5. Microsoft Entra ID authentication.

Azure Key Vault remains a planned improvement for centralised secrets management.

## 7. Database Implementation and Persistence

SQLite was selected for the initial application because it provides a simple and inexpensive database solution for a small demonstration workload.

The database operations are managed through:

`deployment/sarpong_storage.py`

The deployed database location is:

`/home/data/sarpong.db`

The application manages three main collections:

1. Customers
2. Products
3. Sales

### Persistence Testing

I carried out database checks through Azure SSH.

The tests included:

1. Confirming the database file existed.
2. Connecting to the deployed SQLite database.
3. Checking the database tables and collections.
4. Verifying stored customer, product and sales records.
5. Restarting the Azure Web App.
6. Reconnecting to the application.
7. Confirming that stored records remained available.

The database successfully retained its data after an App Service restart.

SQLite is suitable for this initial implementation. A managed relational database would be worth considering as the business grows and requires greater concurrency and reporting capabilities.

## 8. Docker and Containerisation

I introduced Docker to package the application and its dependencies into a container image.

The Docker implementation includes:

1. A Dockerfile.
2. A Docker ignore configuration.
3. Docker image builds.
4. Container configuration.
5. Docker Compose.

The Docker Compose configuration is maintained in:

`deployment/compose.yaml`

I built and tested several application image versions, including:

1. Version 1.0
2. Version 1.1
3. Version 1.2
4. Version 2.0

Containerisation provides a consistent way to package and run the application across different environments.

It also provides the foundation for automated container publishing and deployment.

## 9. Kubernetes Deployment and Administration

I used Minikube to practise Kubernetes deployment and container orchestration locally.

The objective was to understand how Kubernetes manages application containers before considering a managed cloud Kubernetes service.

The implementation includes:

1. Kubernetes namespace management.
2. Application deployment manifests.
3. Kubernetes services.
4. Persistent Volume Claims.
5. Three application replicas.
6. Pod health monitoring.
7. Automatic pod replacement.
8. Rolling updates.
9. Deployment rollback.

### Scaling and Self Healing

I deployed the Sarpong application with three replicas.

I then deleted a running pod to demonstrate Kubernetes self healing.

Kubernetes automatically created a replacement pod to maintain the desired replica count.

The deployment returned to three healthy replicas.

### Rolling Update Demonstration

I successfully updated the application from Version 1.1 to Version 2.0.

The rolling update strategy was configured with:

1. `maxSurge: 1`
2. `maxUnavailable: 0`

This allows Kubernetes to create an additional pod during an update while setting the desired minimum available replicas to three.

### Rollback Demonstration

I also demonstrated deployment recovery using the native Kubernetes rollback command.

The tests included:

1. Deploying Version 2.0.
2. Checking rollout completion.
3. Reviewing deployment history.
4. Executing `kubectl rollout undo`.
5. Verifying successful recovery.
6. Restoring Version 1.1 as the final deployment image.

The final deployment returned to three healthy replicas.

**Important:** These Kubernetes demonstrations were carried out using local Minikube. An Azure Kubernetes Service cluster has not been deployed.

## 10. Ansible Configuration Management

I introduced Ansible to gain practical experience with Linux administration and configuration management.

The demonstration is maintained in:

`Ansible/local-linux-demo/`

The implementation includes:

1. An Ansible inventory file.
2. A YAML playbook.
3. Linux configuration management exercises.
4. Playbook execution and verification.

The purpose of this exercise was to understand how Ansible can automate administrative tasks and reduce repetitive manual configuration.

This is a local Linux demonstration rather than a deployment to Azure virtual machines.

## 11. GitHub Actions and CI/CD Automation

I implemented a GitHub Actions workflow to automate container publishing and Azure deployment.

The workflow is maintained in:

`.github/workflows/publish-container.yml`

The implementation brings together:

1. GitHub Actions.
2. Docker image building.
3. GitHub Container Registry.
4. Microsoft Entra ID OpenID Connect authentication.
5. Automated Azure container deployment.

OpenID Connect was used to establish authentication between GitHub Actions and Azure without relying on a long lived Azure client secret for the workflow login.

This demonstrates how application delivery can be automated through a version controlled deployment pipeline.

The Terraform infrastructure and application deployment are managed as separate activities.

## 12. Cost Management and Budget Control

Cost control was an important consideration throughout the project.

I deliberately selected services that allowed me to demonstrate practical Azure skills without introducing unnecessary recurring expenditure.

The project uses the F1 Free App Service Plan.

I also configured an Azure Cost Management budget.

**Budget configuration**

1. Monthly budget: £5.
2. Spending alerts: 50%, 80% and 100%.
3. Forecast alert: 100%.

The budget provides spending notifications. It does not automatically stop resources when the budget is reached.

I also avoided deploying Application Insights and Log Analytics because I wanted to maintain a strict zero cost monitoring approach.

The project uses available App Service logs and Azure resource metrics for basic operational checks.

## 13. Future Improvements

The current implementation provides a working application and a practical infrastructure foundation.

Several improvements have been identified for future development.

**Azure Virtual Network and Network Security Groups**

Private networking could be introduced when the application requires private connectivity to other Azure services.

App Service VNet Integration requires a higher hosting tier than the current F1 Free plan.

**Azure Key Vault**

Key Vault could provide centralised management of application secrets and certificates using the existing Managed Identity.

**Azure SQL Database**

A managed relational database could replace SQLite when business requirements justify the additional cost.

**Centralised Monitoring**

Application Insights and Log Analytics could provide more detailed application monitoring and centralised logging.

**Backup and Recovery**

A more comprehensive database backup and recovery solution, including regular restoration testing, would improve business continuity.

**Azure Kubernetes Service**

The local Kubernetes experience could be extended to AKS if the business develops a requirement for managed cloud container orchestration and an appropriate budget is approved.

None of these proposed improvements should be considered part of the currently deployed Azure infrastructure.

## 14. Practical Challenges and Lessons Learned

Working through this project gave me experience beyond simply creating Azure resources.

Some of the most valuable learning areas included:

1. Provisioning Azure infrastructure through Terraform.
2. Deploying and troubleshooting a Linux hosted Python application.
3. Configuring Microsoft Entra ID authentication.
4. Understanding Managed Identity and Microsoft Graph integration.
5. Working with SQLite persistence on Azure App Service.
6. Building and managing Docker images.
7. Understanding Kubernetes deployments, services and persistent storage.
8. Demonstrating pod self healing and application scaling.
9. Performing Kubernetes rolling updates and rollbacks.
10. Automating container publishing and Azure deployment through GitHub Actions.
11. Using Ansible for Linux configuration management.
12. Evaluating Azure services against business requirements and available budgets.

One important lesson was that choosing the right architecture is not simply about deploying as many cloud services as possible.

The infrastructure must solve the business problem, remain manageable and make financial sense.

## 15. Project Evidence and Screenshots

### Azure Deployment Evidence

The following screenshots demonstrate the deployed Azure infrastructure, cost controls, application operation and resource monitoring.

**Azure Resource Group**

![Azure Resource Group](docs/images/azure%20resource%20group.png)

**Azure Cost Management Budget**

![Azure Cost Management Budget](docs/images/cost-budget.png)

**Azure Deployment Location**

![Azure Deployment Location](docs/images/location.png)

**Application Data**

![Application Data](docs/images/data.png)

**Application Logs**

![Application Logs](docs/images/logstream.png)

**Azure CPU Metrics**

![Azure CPU Metrics](docs/images/cpu.png)

**Azure Memory Metrics**

![Azure Memory Metrics](docs/images/memory%20test.png)

## 16. Project Repository and Demonstrations

The complete source code, Terraform configuration, application files, Docker configuration, Kubernetes manifests, Ansible exercises and GitHub Actions workflow are maintained in the public repository.

**GitHub Repository**

[https://github.com/dwsarp15-bot/sarpong-azure-infrastructure](https://github.com/dwsarp15-bot/sarpong-azure-infrastructure)

**Docker, Kubernetes and CI/CD Demonstrations**

Available in the project repository under `Docker-Kubernetes-CI-CD/`.

**Ansible Demonstrations**

Available under `Ansible/local-linux-demo/`.

**Live Azure Application**

`https://sarpong-sales-app-ghana-2026.azurewebsites.net`



## 17. Technical Skills Demonstrated

**Cloud Infrastructure**

1. Microsoft Azure
2. Azure Resource Groups
3. Azure App Service
4. Azure Linux hosting
5. Microsoft Entra ID
6. Managed Identity
7. Azure Cost Management

**Infrastructure Automation**

1. Terraform
2. Infrastructure as Code
3. Ansible
4. PowerShell
5. Azure CLI

**Containers and DevOps**

1. Docker
2. Docker Compose
3. Kubernetes
4. Minikube
5. GitHub Actions
6. GitHub Container Registry
7. OpenID Connect
8. Container deployment automation

**Application and Data**

1. Python
2. Streamlit
3. SQLite
4. Microsoft Graph
5. Database persistence and backup

## 18. Conclusion

The Sarpong Ltd project has given me the opportunity to bring together several areas of IT infrastructure and cloud engineering in one practical project.

I started with a business problem involving manual sales records and developed a working application hosted on Microsoft Azure.

I then expanded the project through Terraform, Microsoft Entra ID, Docker, Kubernetes, Ansible and GitHub Actions.

The experience has helped me understand how infrastructure, applications, security and automation work together.

I have also learned the importance of testing deployments, planning recovery procedures and making technical decisions that respect business requirements and costs.

The project represents my practical development towards an Infrastructure Engineer role, with a particular focus on Microsoft Azure and systems administration.
