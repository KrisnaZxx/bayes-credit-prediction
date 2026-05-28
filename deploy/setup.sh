#!/bin/bash
# Deployment script untuk Bayes Flask app
set -e

APP_DIR="/home/ubuntu/bayes-app"
APP_USER="ubuntu"
PORT="5000"
DOMAIN="bayes.krisnazx.dev"

echo "===== 1. Verify Python deps ====="
cd "$APP_DIR"
./venv/bin/python -c "import flask; print('Flask version:', flask.__version__)"
./venv/bin/gunicorn --version

echo "===== 2. Create systemd service ====="
sudo tee /etc/systemd/system/bayes-app.service > /dev/null <<EOF
[Unit]
Description=Bayes Flask App (Naive Bayes Credit Approval)
After=network.target

[Service]
User=$APP_USER
Group=$APP_USER
WorkingDirectory=$APP_DIR
Environment="PATH=$APP_DIR/venv/bin"
ExecStart=$APP_DIR/venv/bin/gunicorn --workers 2 --bind 127.0.0.1:$PORT --access-logfile - --error-logfile - app:app
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

echo "===== 3. Reload systemd & start service ====="
sudo systemctl daemon-reload
sudo systemctl enable bayes-app.service
sudo systemctl restart bayes-app.service
sleep 2
sudo systemctl status bayes-app.service --no-pager | head -15

echo "===== 4. Test local Flask response ====="
curl -s -o /dev/null -w "HTTP %{http_code}\n" http://127.0.0.1:$PORT/

echo "===== 5. Create nginx site ====="
sudo tee /etc/nginx/sites-available/bayes-app > /dev/null <<EOF
server {
    listen 80;
    listen [::]:80;
    server_name $DOMAIN;

    access_log /var/log/nginx/bayes-app.access.log;
    error_log  /var/log/nginx/bayes-app.error.log;

    location / {
        proxy_pass http://127.0.0.1:$PORT;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_redirect off;
        proxy_buffering off;
    }

    # Cache static assets
    location /static/ {
        proxy_pass http://127.0.0.1:$PORT/static/;
        expires 7d;
        add_header Cache-Control "public, immutable";
    }
}
EOF

echo "===== 6. Enable nginx site ====="
sudo ln -sf /etc/nginx/sites-available/bayes-app /etc/nginx/sites-enabled/bayes-app
sudo nginx -t
sudo systemctl reload nginx

echo
echo "===== DONE ====="
echo "Service status:"
sudo systemctl is-active bayes-app.service
echo "Listening ports:"
sudo ss -tlnp | grep -E ':(80|$PORT)' | head -5
