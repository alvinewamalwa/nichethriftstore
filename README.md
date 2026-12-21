# Niche Thrift Store

A cloud-hosted web application built with Python, Flask, SQLite, HTML and CSS.

I developed this project to gain practical experience with AWS, Linux server administration, cloud networking, application deployment, security and version control.

## Technology Stack

- **Backend:** Python, Flask
- **Database:** SQLite
- **Frontend:** HTML, CSS, Jinja
- **Application server:** Gunicorn
- **Web server / reverse proxy:** Nginx
- **Cloud platform:** AWS
- **Compute:** Amazon Lightsail
- **Object storage:** Amazon S3
- **Version control:** Git and GitHub
- **Domain:** DuckDNS
- **HTTPS:** Let's Encrypt
- **Testing:** pytest

## Cloud Infrastructure and Deployment

### AWS Lightsail
- Provisioned and configured an Ubuntu cloud instance.
- Connected to the server remotely using SSH.
- Installed application dependencies and configured the production environment.
- Deployed application code from GitHub.
- Configured a static public IP address.
- Learned how to administer and maintain a Linux server in the cloud.

### Gunicorn and Nginx
- Configured Gunicorn as the WSGI application server for Flask.
- Used Nginx as a reverse proxy to receive web requests and forward them to Gunicorn.
- Configured the application to run persistently through systemd.
- Understood the difference between a development server and a production deployment.

### Amazon S3
- Used S3 object storage for product images.
- Worked with S3 object keys and public image URLs.
- Connected stored image references to the application's product records.
- Learned the difference between compute resources and object storage.

## Networking and Web Infrastructure

Deploying the application helped me understand how different networking components work together in a real environment.

- **IP addressing:** Worked with a public static IP address assigned to the Lightsail instance.
- **DNS:** Configured DuckDNS to resolve a hostname to the server's public IP address.
- **Ports and firewall rules:** Learned how inbound rules control access to services such as SSH and web traffic.
- **HTTP and HTTPS:** Configured HTTPS and understood how encrypted communication protects traffic between browsers and the server.
- **TLS/SSL certificates:** Used Let's Encrypt certificates and configured automatic renewal.
- **HTTP redirection:** Configured HTTP-to-HTTPS redirection.
- **Reverse proxy:** Understood how Nginx receives client requests and forwards them to Gunicorn.
- **Client-server architecture:** Followed the journey of a browser request through DNS, the server, reverse proxy and Flask application.

## Security Implementation

Security was an important part of developing and deploying the application.

### Application Security
- Implemented administrator authentication.
- Used Werkzeug password hashing and password verification instead of storing plaintext administrator passwords.
- Protected administrative routes using login checks.
- Used session management and configured secure session-cookie attributes, including HttpOnly, SameSite and Secure.
- Integrated CSRF protection for form submissions.
- Used parameterized SQL queries to reduce SQL injection risks.
- Validated product information and uploaded images.
- Restricted accepted image formats and processed uploaded images before storage.
- Enforced a maximum upload size.

### Server and Transport Security
- Used SSH for remote server administration.
- Configured firewall access rules.
- Enabled HTTPS using Let's Encrypt.
- Configured automatic certificate renewal and HTTP-to-HTTPS redirection.
- Used a persistent service configuration to manage the production application.

### Secrets and Repository Security
- Used environment variables for sensitive configuration such as the Flask secret key.
- Kept the `.env` file out of version control.
- Used `.gitignore` to exclude sensitive and machine-specific files, including environment files, SQLite databases, backups and local working directories.
- Avoided committing credentials and private application data to GitHub.

## Git and Deployment Workflow

I used Git and GitHub to manage the application's development and deployment.

- Tracked source-code changes using Git.
- Used GitHub as the remote repository.
- Committed changes in manageable stages.
- Pulled updates onto the Lightsail server.
- Used fast-forward-only pulls to avoid unintended merge commits during deployment.
- Separated local development files from tracked application source code using `.gitignore`.
- Used Git status and diff checks to review changes before committing.

## What I Gained

Through this project, I developed practical experience in:

- Provisioning and managing AWS cloud infrastructure.
- Linux administration and remote SSH access.
- Deploying Python web applications using Gunicorn and Nginx.
- Configuring DNS, public IP addressing, ports and firewall rules.
- Understanding reverse proxies and client-server communication.
- Implementing HTTPS and certificate renewal.
- Using S3 for object storage.
- Applying authentication, password hashing, session security and CSRF protection.
- Protecting secrets and sensitive files using environment variables and `.gitignore`.
- Managing source code and deployment updates with Git and GitHub.

## Project Links

- **Live application:** https://nichethriftstore.duckdns.org
- **GitHub repository:** https://github.com/alvinewamalwa/nichethriftstore