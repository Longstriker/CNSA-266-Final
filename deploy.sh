#! /usr/bin/env bash
DEPLOY_DIR=/opt/strikerbot
LOG_DIR=/var/log/strikerbot

function install_prereqs {
    sudo apt install -y git python3.13-venv
}

function clone_repo {
    sudo git clone https://nhines:glpat-sKnnzdDrNnpUSDT9DbQs@gitlab.cnsalab.net/nhines/cnsa-266-final.git $DEPLOY_DIR
    sudo python3 -m venv $DEPLOY_DIR/venv
    sudo chown -R cicd:users $DEPLOY_DIR
}

function configure_logs {
    sudo mkdir -p $LOG_DIR
    sudo chown -R cicd:users $LOG_DIR
}

function configure_system_service {
    cat > /lib/systemd/system/strikerbot.service <<EOF
[Unit]
Description=strikerbot discord bot
After=syslog.target
After=network.target

[Service]
Type=simple
User=cicd
Group=cicd
ExecStart=/opt/strikerbot/venv/bin/strikerbot
Restart=always
RestartSec=20

ReadWritePaths=/var/log/strikerbot

[Install]
WantedBy=multi-user.target
EOF
    sudo ln -sf /lib/systemd/system/strikerbot /etc/systemd/system/strikerbot
    sudo systemctl daemon-reload
    sudo systemctl restart strikerbot
}

install_prereqs
configure_logs

if [ ! -d $DEPLOY_DIR ]
then
    clone_repo
    cd $DEPLOY_DIR
else 
    cd $DEPLOY_DIR
    sudo rm -rf $DEPLOY_DIR/strikerbot/.env
    git pull origin main
fi

. ./venv/bin/activate
pip install -e .

sudo mv /home/cicd/.env $DEPLOY_DIR/strikerbot/
sudo rm -rf /home/cicd/.env

configure_system_service