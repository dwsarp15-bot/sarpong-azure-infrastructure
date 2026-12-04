# Sarpong Ltd â€“ Azure Cloud Infrastructure and Sales Management System

## 1. Project Overview

This project demonstrates the design, deployment and documentation of a cloud-hosted Sales Management System for Sarpong Ltd, a small business selling products to customers.

The project addresses the limitations of managing customer information and sales records using spreadsheets and paper-based processes.

The solution uses Python, Streamlit, SQLite, Microsoft Entra ID, Microsoft Azure and Terraform.

The infrastructure was deliberately designed with cost control in mind. Rather than deploying a large enterprise architecture immediately, the project starts with a functional, low-cost Azure environment and identifies the additional services required as the business grows.

**Project status:** Initial cloud deployment completed. Future networking and security enhancements are documented separately and have not yet been deployed.

---

## 2. Business Problem

Sarpong Ltd previously relied on Excel spreadsheets and paper records to manage customer information, products and sales transactions.

This approach created several operational challenges:

- Customer and sales information was stored in different places.
- Employees had to manage records manually.
- Producing sales reports was time-consuming.
- Access to business information was difficult to manage centrally.
- Records could become inconsistent or difficult to retrieve.

The business required a simple centralised system accessible through a web browser.

### Business Objectives

The main objectives were to:

1. Centralise customer, product and sales information.
2. Allow employees to record and manage sales.
3. Provide administrators with user-management capabilities.
4. Introduce controlled employee authentication.
5. Make the application accessible through the internet.
6. Reduce manual administration.
7. Keep cloud infrastructure costs as low as possible.

---

## 3. Proposed Solution

A cloud-based Sales Management System was developed using Python and Streamlit.

The application provides two main user roles:

**Administrator**
- Manage employee accounts.
- Control user administration.

**Sales Employee**
- Manage customer records.
- Manage products.
- Record sales.
- View sales information.

Microsoft Entra ID was implemented for employee authentication, allowing users to access the application through Microsoft sign-in.

SQLite was selected as the initial database because it is lightweight and avoids the additional hosting costs of a separate managed database service.

The application is hosted on Azure App Service and deployed using a ZIP deployment process.

---

## 4. Azure Architecture and Design

### Initial Architecture

The initial architecture contains the following components:

| Component | Purpose | Implementation status |
|---|---|---|
| Azure Resource Group | Organises project resources | Deployed |
| Azure App Service Plan | Provides application hosting | Deployed â€“ F1 Free |
| Azure Linux Web App | Hosts the Streamlit application | Deployed |
| Python | Application programming language | Implemented |
| Streamlit | Web application framework | Implemented |
| SQLite | Stores application records | Implemented |
| Microsoft Entra ID | Employee authentication | Implemented |
| System-assigned Managed Identity | Provides an Azure identity for the Web App | Enabled |
| Terraform | Infrastructure as Code | Implemented |
| Azure Cost Management Budget | Helps monitor project spending | Configured |

### Architecture Flow

```text
              Employees / Administrator
                         |
                         |
                    Web Browser
                         |
                         |
                 HTTPS (Port 443)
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
                Python / Streamlit
                         |
                         |
                  SQLite Database
                         |
                         |
                  Customer Data
                  Product Data
                    Sales Data
```

The application is accessed through its Azure-hosted HTTPS endpoint.
### Azure Infrastructure Network Architecture

The following diagram illustrates the network architecture and Azure services supporting the Sarpong Ltd Sales Management System.

![Sarpong Azure Network Architecture](docs/images/azure-network-architecture.png)

**Definition**

The Azure Infrastructure Network Architecture illustrates how Sarpong Ltd's cloud-based Sales Management System is structured on Microsoft Azure. It shows how employees and administrators securely access the application through the internet, how Azure services support the application, and how security, monitoring and data management are incorporated.
**Architecture Summary**

1. **Users:** Sales employees manage customers and record sales. Administrators manage user accounts.
2. **Internet Access:** Connects users to the Azure-hosted application.
3. **Azure App Service:** Hosts the Python Streamlit application.
4. **Security:** HTTPS, DDoS protection, Managed Identity and Microsoft Entra ID support secure access.
5. **Data Management:** Azure SQL Database and Key Vault are illustrated as supporting data and secrets management.
6. **Monitoring:** Application Insights and Log Analytics support monitoring and troubleshooting.
7. **Business Benefits:** Centralised sales management, accessibility, security and cost efficiency.

**Architecture Objective**

To provide Sarpong Ltd with a secure, reliable and cost-conscious cloud-based sales management solution, reducing dependence on Excel spreadsheets and paper records.

*Note: This diagram illustrates the proposed architecture. Azure SQL, Key Vault, Application Insights, Log Analytics and advanced network isolation are not currently deployed in the initial Azure environment.*

### Azure Infrastructure Network Architecture

The following diagram illustrates the network architecture and Azure services supporting the Sarpong Ltd Sales Management System.

![Sarpong Azure Network Architecture](docs/images/azure-network-architecture.png)

**Definition**

The Azure Infrastructure Network Architecture illustrates how employees and administrators access the cloud-based sales application through the internet and how Azure services support security, data management and monitoring.

**Architecture Summary**

1. **Users:** Sales employees manage customers and record sales. Administrators manage user accounts.
2. **Internet Access:** Connects users to the Azure-hosted application.
3. **Azure App Service:** Hosts the Python Streamlit application.
4. **Security:** HTTPS, DDoS protection, Managed Identity and Microsoft Entra ID support secure access.
5. **Data Management:** Azure SQL Database and Key Vault are illustrated as supporting data and secrets management.
6. **Monitoring:** Application Insights and Log Analytics support monitoring and troubleshooting.
7. **Business Benefits:** Centralised sales management, accessibility, security and cost efficiency.

**Architecture Objective**

To provide Sarpong Ltd with a secure, reliable and cost-conscious cloud-based sales management solution, reducing dependence on Excel spreadsheets and paper records.

*Note: This diagram illustrates the proposed architecture. Azure SQL, Key Vault, Application Insights, Log Analytics and advanced network isolation are not currently deployed in the initial Azure environment.*


The application uses role-based navigation to separate administrative activities from sales activities.

---

## 5. Azure Infrastructure Deployment

### Azure Resource Group

Resource group: `rg-sarpong-learning`

The resource group provides a logical container for the Sarpong infrastructure.

It allows the project's Azure resources to be managed together.

### Azure App Service Plan

Name: `asp-sarpong-learning`

Configuration:
- Operating system: Linux
- Pricing tier: F1 Free
- Worker instances: 1

The F1 tier was selected to support the learning project without introducing the recurring hosting cost of a paid App Service Plan.

### Azure Linux Web App

Application name: `sarpong-sales-app-ghana-2026`

Application URL:

https://sarpong-sales-app-ghana-2026.azurewebsites.net

Configuration:
- Runtime: Python 3.14
- Application framework: Streamlit
- HTTPS only: Enabled
- FTPS: Disabled
- Minimum TLS version: 1.2
- Managed Identity: Enabled

The application was deployed successfully and its availability was verified through HTTP testing.

### Deployment Process

The application was packaged and deployed using Azure CLI ZIP deployment.

The deployment package contains the Python application and its dependency requirements.

The deployment process separates application deployment from infrastructure provisioning.

---

## 6. Infrastructure as Code â€“ Terraform

Terraform was used to provision and manage the Azure infrastructure.

This demonstrates Infrastructure as Code (IaC), allowing infrastructure configuration to be maintained as version-controlled files instead of relying entirely on manual portal configuration.

The Terraform configuration manages the initial Azure hosting environment.

Key activities included:

- Defining the Azure provider.
- Configuring the Azure subscription connection.
- Creating the Resource Group.
- Creating the Linux App Service Plan.
- Creating the Linux Web App.
- Configuring application settings.
- Enabling the system-assigned Managed Identity.
- Reviewing Terraform plans before applying changes.
- Verifying deployed resources through Terraform state.

The Terraform state was used to confirm the resources managed by the project.

Terraform configuration and deployment documentation are maintained in this repository.

**Security consideration:** Terraform state files, credentials, secrets and local database files must not be committed to a public GitHub repository.

---

## 7. Authentication and Security

Security was considered during the design and deployment process.

### Microsoft Entra ID

Microsoft Entra ID was implemented to provide employee authentication.

Users are redirected to Microsoft sign-in when accessing the application.

This improves on the original demonstration login approach by using an established identity platform.

### Managed Identity

A system-assigned Managed Identity was enabled on the Azure Web App.

Managed Identity provides an Azure-managed identity that can be granted permissions to supported Azure services without storing service credentials in application code.

It provides the foundation for future secure integration with Azure Key Vault.

Enabling the identity does not automatically grant access to other Azure resources. Appropriate role assignments must be configured when additional services are introduced.

### Web Application Security

The following settings were configured:

- HTTPS-only access.
- TLS 1.2 minimum.
- FTPS disabled.
- FTP and WebDeploy basic authentication disabled.
- Microsoft Entra ID authentication.

### Future Security Improvements

Further improvements will include:

- Azure Key Vault for application secrets and certificates.
- More granular Azure RBAC permissions.
- Network isolation where supported by the hosting tier.
- Improved application logging and monitoring.
- A formal database backup and recovery strategy.

---

## 8. Database Implementation and Persistence Testing

SQLite was selected for the initial implementation.

The database operations are managed through the Python module:

`deployment/sarpong_storage.py`

The database location on Azure is:

`/home/data/sarpong.db`

The database contains three main application collections:

- Customers
- Products
- Sales

The storage module provides database initialisation, loading and saving functionality.

### Persistence Verification

The following tests were successfully completed:

1. Confirmed the configured database location.
2. Connected to the deployed application using Azure SSH.
3. Verified that the SQLite database file existed.
4. Verified the `app_data` table.
5. Confirmed that customer, product and sales collections existed.
6. Restarted the Azure Web App.
7. Reconnected to the application.
8. Confirmed that the database file and stored collections remained available after restart.

**Result:** The SQLite database successfully retained its stored data across an Azure App Service restart.

### Database Limitations

SQLite is suitable for this small demonstration workload but is not the preferred long-term database architecture for a growing business with multiple concurrent users, higher availability requirements or advanced reporting needs.

A managed database such as Azure SQL Database should be evaluated when business requirements and the available budget justify the additional cost.

A separate backup and recovery solution is also required before treating this as a production business database.

---

## 9. Cost Management and Budget Control

Cost control was one of the main architectural requirements.

The project was designed to minimise unnecessary Azure spending while still demonstrating real cloud deployment skills.

### Cost Management Approach

The initial infrastructure uses the Azure App Service F1 Free tier.

This avoids paying for a dedicated paid App Service Plan during the learning and demonstration phase.

A monthly Azure Cost Management budget was also configured with a GBP spending threshold and notification alerts.

The budget alerts are intended to notify the project owner when spending reaches configured thresholds.

**Important:** Azure budget alerts are monitoring and notification mechanisms. They do not automatically stop Azure resources or guarantee that spending cannot exceed the budget.

### Why Some Services Were Not Deployed

The decision not to deploy every proposed Azure service immediately was deliberate.

The objective was to demonstrate appropriate infrastructure decisions while respecting the business's limited budget.

Adding services without a clear business requirement would increase complexity and potentially introduce unnecessary charges.

---

## 10. Future Infrastructure Enhancements

The initial deployment provides a working application-hosting environment.

As Sarpong Ltd grows, the architecture can be expanded to introduce additional security, networking, storage and automation capabilities.

The following enhancements are planned but are **not part of the currently deployed infrastructure**.

### Phase 2 â€“ Virtual Network and Network Security Groups

**Proposed services:**
- Azure Virtual Network (VNet)
- Subnets
- Network Security Groups (NSGs)
- Azure App Service VNet Integration

**Business justification:**

A VNet provides a private network boundary for Azure resources.

Subnets allow resources to be separated into different network segments.

NSGs control permitted inbound and outbound network traffic using security rules.

These capabilities would become more useful when the application connects to private databases, private storage services or other internal business systems.

**Why they were deferred:**

The initial application is a publicly accessible PaaS web application and does not currently depend on private network resources.

The project uses the F1 Free App Service tier.

Azure App Service VNet Integration requires Basic or higher pricing tiers. Consequently, the selected F1 tier cannot provide the required integration.

Upgrading the hosting plan would introduce additional recurring costs.

It would therefore be inappropriate to describe VNet integration as implemented in the current architecture.

It is also important to understand that VNets and NSGs themselves generally do not carry a direct hourly resource charge. The main cost consideration in this project is the App Service tier required for integration and any additional networking services introduced.

**Future implementation:**

When the business requires private connectivity and has an approved hosting budget, the project can:

1. Create an Azure VNet.
2. Define suitable subnets.
3. Configure an NSG with appropriate traffic rules.
4. Upgrade the App Service Plan to a supported tier.
5. Integrate the Web App with the VNet.
6. Test the required network access.
7. Document the resulting traffic controls.

### Phase 3 â€“ Azure Key Vault

**Proposed service:** Azure Key Vault Standard.

**Business justification:**

Key Vault provides a central location for storing and managing sensitive information such as:

- Application secrets.
- Database credentials.
- API keys.
- Certificates.

The current deployment already has a system-assigned Managed Identity.

This identity could be granted the appropriate permissions to retrieve secrets from Key Vault without embedding credentials in the application code.

**Why it was deferred:**

The initial application does not yet require a separate Key Vault integration to fulfil its current demonstration requirements.

Key Vault operations are billed according to usage. Although a small workload may incur relatively modest transaction charges, the project was designed to avoid introducing services without a current business requirement.

The service was therefore deferred to maintain a simpler initial deployment and minimise unnecessary expenditure.

**Future implementation:**

1. Create an Azure Key Vault.
2. Configure the appropriate access-control model.
3. Grant the Web App Managed Identity the minimum required permissions.
4. Store application secrets securely.
5. Configure the application to retrieve approved secrets.
6. Test access and document the security implementation.

### Phase 4 â€“ Managed Database

**Proposed service:** Azure SQL Database.

**Business justification:**

As customer and sales records increase, a managed relational database would provide a more scalable foundation.

Potential benefits include:

- Improved concurrent database access.
- Managed database administration.
- Automated backup capabilities.
- Better support for structured business reporting.
- Easier integration with other business systems.

**Why it was deferred:**

The initial project prioritised a working application at minimal cost.

SQLite provides sufficient functionality for the demonstration workload.

A separate managed database would introduce additional recurring costs, which would need to be justified by business growth and operational requirements.

### Phase 5 â€“ Monitoring and Operational Management

**Proposed services:**
- Azure Application Insights.
- Azure Monitor.
- Log Analytics.

**Business justification:**

As the application becomes more important to business operations, monitoring will help identify application errors, performance issues and service availability problems.

These services would support:

- Application performance monitoring.
- Error investigation.
- Operational alerting.
- Resource health monitoring.
- Troubleshooting.

The current project has enabled application logging, but a complete centralised monitoring solution remains a future enhancement.

### Phase 6 â€“ Backup, Recovery and Availability

Future improvements will include:

- Scheduled database backups.
- Database restoration testing.
- Documented recovery procedures.
- Evaluation of a higher App Service tier.
- Availability and business continuity planning.

The business's desired 24/7 availability objective will require an appropriate service tier and resilience design. The current F1 deployment should be regarded as a learning and demonstration environment, not a guaranteed 24/7 production service.

### Future Enhancement Summary

| Service | Business purpose | Current status |
|---|---|---|
| Azure VNet | Network isolation | Deferred |
| Subnets | Network segmentation | Deferred |
| NSG | Network traffic control | Deferred |
| App Service VNet Integration | Private network connectivity | Deferred â€“ requires higher App Service tier |
| Azure Key Vault | Secrets and certificate management | Deferred |
| Azure SQL Database | Scalable relational data storage | Deferred |
| Application Insights | Application monitoring | Future enhancement |
| Log Analytics | Centralised log analysis | Future enhancement |
| Backup and recovery | Business data protection | Future enhancement |

---

## 11. Challenges and Lessons Learned

The project provided practical experience in deploying and managing Azure infrastructure.

Key learning areas included:

- Understanding Azure Resource Groups and App Service Plans.
- Deploying a Linux-based Python application.
- Using Terraform to manage cloud infrastructure.
- Troubleshooting deployment and application availability issues.
- Configuring Microsoft Entra ID authentication.
- Enabling Managed Identity.
- Working with SQLite on Azure App Service.
- Verifying database persistence after application restart.
- Understanding the difference between Azure resource availability and application availability.
- Evaluating service pricing before deployment.
- Making architectural decisions based on business requirements rather than deploying unnecessary services.

One important lesson was that a technically advanced architecture is not automatically the best architecture.

Infrastructure should meet the business requirements while remaining financially sustainable.

---

## 12. Skills Demonstrated

This project demonstrates practical exposure to:

- Microsoft Azure.
- Azure App Service.
- Azure Resource Groups.
- Azure Linux hosting.
- Microsoft Entra ID.
- Managed Identity.
- Terraform.
- Infrastructure as Code.
- Python.
- Streamlit.
- SQLite.
- Azure CLI.
- PowerShell.
- Git and GitHub.
- Cloud security fundamentals.
- Cost management.
- Application deployment.
- Infrastructure troubleshooting.
- Technical documentation.
- Cloud architecture planning.

---

## 13. Project Conclusion

The Sarpong Ltd project demonstrates how a small business can move from manual spreadsheet-based sales administration to a centralised cloud-hosted application.

The initial solution successfully established an Azure hosting environment, deployed the Streamlit application, implemented Microsoft Entra ID authentication, enabled Managed Identity and verified SQLite database persistence after an App Service restart.

The infrastructure was deliberately kept small to meet the project's low-cost requirement.

Additional services such as Azure Key Vault, VNet, NSGs and Azure SQL Database were identified as future enhancements rather than being represented as completed deployments.

This phased approach demonstrates an understanding of cloud infrastructure design, cost optimisation, security considerations and the importance of matching technical solutions to business requirements.

The project provides a foundation for future infrastructure improvements as the business grows.

---

## 14. Project Repository

The source code, Terraform configuration, deployment files and supporting documentation are maintained in this GitHub repository.

**GitHub:** https://github.com/dwsarp15-bot/sarpong-azure-infrastructure

**Azure application:** https://sarpong-sales-app-ghana-2026.azurewebsites.net

---

## 15. Official Technical References

- [Microsoft Azure App Service documentation](https://learn.microsoft.com/azure/app-service/)
- [Azure App Service VNet Integration](https://learn.microsoft.com/azure/app-service/overview-vnet-integration)
- [Azure Virtual Network documentation](https://learn.microsoft.com/azure/virtual-network/)
- [Azure Network Security Groups](https://learn.microsoft.com/azure/virtual-network/network-security-groups-overview)
- [Azure Key Vault documentation](https://learn.microsoft.com/azure/key-vault/)
- [Azure Key Vault pricing](https://azure.microsoft.com/pricing/details/key-vault/)
- [Microsoft Entra ID documentation](https://learn.microsoft.com/entra/)
- [Terraform AzureRM Provider](https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs)
- [Azure Cost Management](https://learn.microsoft.com/azure/cost-management-billing/)

---

**Project:** Sarpong Ltd â€“ Azure Cloud Infrastructure and Sales Management System

**Infrastructure as Code:** Terraform

**Hosting Platform:** Microsoft Azure

**Application:** Python and Streamlit

**Database:** SQLite

**Authentication:** Microsoft Entra ID

**Documentation status:** Updated to distinguish deployed infrastructure from planned future enhancements.
