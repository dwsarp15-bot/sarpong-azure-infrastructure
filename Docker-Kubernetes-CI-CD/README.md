# Docker, Kubernetes and CI/CD Demonstrations

This section presents the containerisation, orchestration and automated deployment work completed for the Sarpong Ltd Azure infrastructure project.

## Docker
Implementation: ../deployment/

- Dockerfile
- Docker image builds
- Container configuration
- Docker Compose

## Kubernetes
Implementation: ../deployment/kubernetes/

- Namespace management
- Application deployments
- Services
- Persistent Volume Claims
- Three replica deployment
- Pod self-healing
- Rolling updates
- Deployment rollback
- Zero unavailable replicas strategy

## CI/CD
Implementation: ../.github/workflows/

- GitHub Actions
- Automated container publishing
- Azure deployment using OpenID Connect

## Ansible
Implementation: ../Ansible/local-linux-demo/

- Linux inventory
- Ansible playbook
- Configuration management

All implementation files remain in their original working directories to preserve existing deployment paths.
