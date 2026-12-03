Sarpong – Azure Infrastructure and Sales Management System

A cloud-hosted sales management application developed for Sarpong Gadgets Ltd using 
Python, Streamlit, Terraform and Microsoft Azure.

Live application: https://sarpong-sales-app-ghana-2026.azurewebsites.net

GitHub repository: https://github.com/dwsarp15-bot/sarpong-azure-infrastructure

  1. Project Overview

Sarpong Gadgets Ltd previously relied on spreadsheets and paper records
 to manage customer information and sales transactions.

The aim of this project was to develop a simple, browser-based sales
 management system and deploy it to Microsoft Azure using Infrastructure as Code.

The application provides a central place to manage customers, products
 and sales records, with separate administrator and employee areas.

   2. Business Objectives

- Replace manual sales and customer record management.
- Provide a centralised application accessible through a web browser.
- Allow employees to manage sales activities.
- Allow administrators to manage user accounts.
- Build and deploy the infrastructure using Terraform.
- Keep infrastructure costs as low as possible by using the Azure Free F1 App Service tier.

   3. Technologies Used

 Technology  Purpose 

 Microsoft Azure  Cloud hosting platform 
 Terraform  Infrastructure as Code 
 Azure App Service  Hosting the web application 
 Python  Application development 
 Streamlit  Web application interface 
 SQLite  Application data storage 
 Git and GitHub  Source control and project hosting 
 PowerShell  Running deployment and administration commands 

   4. Azure Infrastructure

The deployed Azure environment contains three main resources:

1. Resource Group: `rg-sarpong-learning`
2. App Service Plan: `asp-sarpong-learning` – Linux F1 Free tier
3. Linux Web App: `sarpong-sales-app-ghana-2026`

  Azure region:  Central India

Terraform was used to define and deploy these resources, making the 
infrastructure easier to manage and reproduce.

   5. Application Features

The application includes:

- Employee login interface.
- Role-based navigation for administrators and employees.
- Customer management.
- Product management.
- Sales recording and management.
- Sales dashboard.
- User administration for administrators.

The application currently uses SQLite for data storage. The database 
file is excluded from the public GitHub repository.

   6. Security and Configuration

Security-related configuration and practices include:

- HTTPS-only access to the web application.
- Minimum TLS version configuration.
- Disabled FTP and WebDeploy basic authentication.
- Azure App Service system-assigned managed identity enabled.
- Terraform state files, database files and environment secrets excluded through `.gitignore`.

Important: Managed identity is enabled, but this does not mean that Microsoft 
Entra authentication and all Microsoft Graph permissions have been fully configured.
 These remain areas for further development.

   7. Networking – Future Development

A separate `Phase2-Networking` directory contains Terraform configuration prepared 
for future networking improvements.

The proposed networking configuration has not been deployed. The initial project 
deliberately focused on getting the application running on the simpler, lower-
cost App Service architecture first.

   8. Deployment Approach

The project followed these main stages:

1. Identify the business requirements.
2. Design the proposed cloud architecture.
3. Develop the Python and Streamlit application.
4. Define Azure infrastructure using Terraform.
5. Initialise and validate the Terraform configuration.
6. Deploy the Azure resources.
7. Deploy the application package to Azure App Service.
8. Test application availability and functionality.
9. Configure and review security and application logging.
10. Publish the project source code to GitHub.

   9. Cost Considerations and Limitations

The application is hosted using the Azure App Service F1 Free tier to minimise hosting costs.

The Free tier has limitations and should not be treated as a production 
grade hosting arrangement.

The current SQLite storage arrangement is suitable for this learning project, 
but a more durable, production-ready database solution would be required 
before relying on the application for important business records.

Azure resources and services outside the Free tier may incur charges.

   10. Future Improvements

Possible improvements include:

- Complete Microsoft Entra ID employee authentication.
- Configure and test managed identity permissions.
- Introduce a suitable persistent database service.
- Deploy the proposed networking architecture where justified.
- Improve backup and recovery arrangements.
- Introduce automated deployment workflows.
- Expand monitoring and operational reporting.

  11. Learning Outcomes

This project provided practical experience in:

- Designing a basic cloud infrastructure solution.
- Deploying Azure resources with Terraform.
- Hosting a Python web application on Linux Azure App Service.
- Managing infrastructure through PowerShell and Azure CLI.
- Using Git and GitHub for version control.
- Applying basic cloud security configuration.
- Troubleshooting deployment and application issues.
- Making infrastructure decisions with cost constraints in mind.


  Project status:** Initial Azure infrastructure and application deployment completed.

  Author: Sarpong Gadgets Ltd  Azure Infrastructure Portfolio Project


             12 Azure Architecture Diagram

The following diagram illustrates the deployed Sarpong cloud infrastructure.

```mermaid
flowchart TB
    U["Sales Employees and Administrator"]
    B["Web Browser - HTTPS"]

    subgraph AZ["Microsoft Azure - Central India"]
        subgraph RG["Resource Group: rg-sarpong-learning"]
            ASP["Linux App Service Plan - F1 Free"]
            WEB["Linux Web App"]
            APP["Python 3.14 - Streamlit Application"]
            MI["System-assigned Managed Identity"]
            LOG["App Service Application Logging"]

            ASP --> WEB
            WEB --> APP
            WEB -.-> MI
            WEB -.-> LOG
        end
    end

    TF["Terraform - Infrastructure as Code"]
    GH["GitHub - Source Code Repository"]

    U --> B
    B --> WEB
    TF --> RG
    GH --> TF
```

  Architecture explanation:

- Employees access the application through a web browser using HTTPS.
- Azure App Service hosts the Python Streamlit application.
- The Linux F1 App Service Plan provides the hosting environment.
- Terraform provisions and manages the Azure infrastructure.
- GitHub stores the project's source code and Terraform configuration.
- Managed Identity provides an application identity for future Azure service integrations.
- Application logging supports troubleshooting and monitoring.
   

        13 Azure Cost Management and Budget Alerts, documenting:
- £5 monthly Azure budget (GBP).
- 50% alert (£2.50).
- 80% alert (£4.00).
- 100% alert (£5.00).
- 100% forecast alert.
- Email notifications to the configured recipients.
![Azure Cost Management Budget and Alerts](docs/images/cost-budget.png)